"""G9 (API), against a fake OpenRouter client."""

import json
import logging
import tempfile
import threading
import time
import unittest
from pathlib import Path

from tests.test_checks import RULING
from tests.test_run import CUT_OFF, IDS, MODELS, FakeClient, answered
from tribunal import storage
from tribunal.inputs import ADVOCATES, JUDGES
from tribunal.server import Config, ConfigError, create_app, load_configs

KEY = "test-key-not-real"
CONFIG = Config("stage-x", "Stage X", 500, MODELS)


class ApiCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.runs = Path(folder.name)
        self.clients = []
        self.script = {}
        self.may_answer = threading.Event()  # holds a run still until it is set
        self.may_answer.set()
        self.api = self.make_app()
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)

    def make_app(self, key=KEY):
        def make_client(api_key, max_tokens):
            client = FakeClient(self.script)
            real_call = client.call

            def call(model, text):
                self.assertTrue(self.may_answer.wait(20))
                return real_call(model, text)

            client.call = call
            self.clients.append((api_key, max_tokens, client))
            return client

        app = create_app({"stage-x": CONFIG}, key, self.runs, make_client, lambda s: None)
        return app.test_client()

    def start(self, api=None, **changes):
        body = {"configuration": "stage-x"} | changes
        return (api or self.api).post("/api/runs", json=body)

    def finish(self, run_id):
        self.may_answer.set()
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            data = self.api.get(f"/api/runs/{run_id}").json
            if not data["running"]:
                return data
            time.sleep(0.05)
        self.fail("the run did not finish")

    def assert_no_run(self):
        self.assertEqual(self.clients, [])
        self.assertEqual(list(self.runs.iterdir()), [])


class Starting(ApiCase):
    def test_only_a_json_request_can_start_a_run(self):
        # Another website can send these through a visitor's browser, but not JSON.
        body = json.dumps({"configuration": "stage-x"})
        for request in ({"data": {"configuration": "stage-x"}}, {"data": body},
                        {"data": body, "content_type": "text/plain"}, {"json": []},
                        {"query_string": {"configuration": "stage-x"}}):
            with self.subTest(request):
                self.assertEqual(self.api.post("/api/runs", **request).status_code, 400)
        self.assertEqual(self.api.get("/api/runs?configuration=stage-x").json, {"runs": []})
        self.assert_no_run()

    def test_no_run_can_start_without_a_key(self):
        for missing in (None, "", "  "):
            api = self.make_app(key=missing)
            self.assertFalse(api.get("/api/configs").json["key_set"])
            self.assertEqual(self.start(api).status_code, 503)
        self.assert_no_run()

    def test_unknown_configuration(self):
        for name in (None, "", "stage-9", "../stage-x", ["stage-x"]):
            with self.subTest(name):
                self.assertEqual(self.start(configuration=name).status_code, 400)
        self.assert_no_run()

    def test_oversized_request(self):
        self.assertIn(self.start(extra="x" * 5000).status_code, (400, 413))
        self.assert_no_run()

    def test_second_run_while_one_is_active(self):
        self.may_answer.clear()
        first = self.start()
        self.assertEqual(first.status_code, 202)
        second = self.start()
        self.assertEqual(second.status_code, 409)
        self.assertEqual(len(list(self.runs.iterdir())), 1)
        self.finish(first.json["id"])
        third = self.start()
        self.assertEqual(third.status_code, 202)
        self.finish(third.json["id"])


class Results(ApiCase):
    def test_complete_run_through_every_endpoint(self):
        self.may_answer.clear()
        started = self.start()
        run_id = started.json["id"]
        self.assertEqual(self.clients[0][:2], (KEY, 500))

        during = self.api.get(f"/api/runs/{run_id}").json
        self.assertTrue(during["running"])
        self.assertEqual(during["protocol"]["record"]["Status"], "INCOMPLETE")
        self.assertTrue(self.api.get("/api/runs").json["runs"][0]["running"])

        data = self.finish(run_id)
        self.assertEqual(data["protocol"]["record"]["Status"], "COMPLETE")
        self.assertEqual(data["protocol"]["record"]["Configuration"], "stage-x")
        self.assertEqual(list(data["protocol"]["rulings"]), ["Judge A", "Judge B", "Judge C"])
        self.assertEqual(list(data["protocol"]["rulings"]["Judge A"])[0], "Verdict")
        self.assertEqual(data["budget"]["totals"]["run"]["calls"], 7)
        self.assertEqual((data["protocol"], data["budget"]), storage.read_run(self.runs / run_id))

        for name in ("protocol.md", "budget.json"):
            response = self.api.get(f"/api/runs/{run_id}/files/{name}")
            self.assertEqual(response.data, (self.runs / run_id / name).read_bytes())
            self.assertIn("attachment", response.headers["Content-Disposition"])

        # A restarted server still has the run.
        restarted = self.make_app()
        self.assertEqual(restarted.get(f"/api/runs/{run_id}").json, data)

        listing = restarted.get("/api/runs")
        self.assertEqual(len(listing.json["runs"]), 1)
        self.assertEqual(listing.json["runs"][0]["status"], "COMPLETE")
        self.assertNotIn("JUSTIFIED", listing.text)

    def test_failed_judge_and_rejected_ruling(self):
        rejected = RULING.replace(" (F6)", "")
        self.script = {"judge-a": [answered(rejected)], "judge-b": [CUT_OFF]}
        data = self.finish(self.start().json["id"])
        self.assertEqual(data["protocol"]["record"]["Status"], "INCOMPLETE")
        self.assertIsNone(data["protocol"]["rulings"]["Judge B"])
        self.assertIsNotNone(data["protocol"]["rulings"]["Judge C"])
        self.assertEqual([row["Agent"] for row in data["protocol"]["rejected"]],
                         ["Judge A", "Judge B"])

    def test_error_in_the_application_frees_the_server(self):
        self.script = {"jon-snow": ["not a reply"]}
        run_id = self.start().json["id"]
        data = self.finish(run_id)
        self.assertEqual(data["protocol"]["record"]["Status"], "INCOMPLETE")
        self.assertEqual(data["protocol"]["record"]["Finished (UTC)"], "not finished")
        self.script = {}
        again = self.start()
        self.assertEqual(again.status_code, 202)
        self.finish(again.json["id"])

    def test_damaged_run_is_reported_and_the_others_still_listed(self):
        good = self.start().json["id"]
        self.finish(good)
        bad = self.runs / "20200101-000000-abcd"
        bad.mkdir()
        (bad / "protocol.md").write_text("## Majority: 2 to 1", encoding="utf-8")
        (self.runs / "notes").mkdir()
        runs = self.api.get("/api/runs").json["runs"]
        self.assertEqual([(r["id"], r["status"]) for r in runs],
                         [(good, "COMPLETE"), (bad.name, "DAMAGED FILES")])
        self.assertEqual(self.api.get(f"/api/runs/{bad.name}").status_code, 500)

    def test_unknown_runs_and_files(self):
        run_id = self.start().json["id"]
        self.finish(run_id)
        (self.runs / "secret.txt").write_text("secret", encoding="utf-8")
        (self.runs / run_id / "notes.txt").write_text("secret", encoding="utf-8")
        for path in ("20200101-000000-abcd", "x", "..", "%2e%2e", f"{run_id}/files/x.md",
                     f"{run_id}/files/../secret.txt", f"{run_id}/files/%2e%2e%2fsecret.txt",
                     f"{run_id}/files/..%5csecret.txt", f"{run_id}/files/notes.txt", "../files/secret.txt"):
            with self.subTest(path):
                response = self.api.get("/api/runs/" + path)
                self.assertEqual(response.status_code, 404)
                self.assertNotIn(b"secret", response.data)


class PageAndSettings(ApiCase):
    def test_configurations_show_models_but_no_secrets(self):
        response = self.api.get("/api/configs")
        self.assertEqual(list(response.json), ["key_set", "configurations"])
        self.assertTrue(response.json["key_set"])
        config = response.json["configurations"][0]
        self.assertEqual((config["id"], len(config["models"])), ("stage-x", 7))
        self.assertEqual(config["models"]["Jon Snow"], "maker/jon-snow")
        self.assertNotIn(KEY, response.text)

    def test_page_files_are_served_and_nothing_is_cacheable(self):
        for path in ("/", "/app.js", "/style.css", "/api/configs", "/api/runs", "/api/none"):
            with self.subTest(path):
                response = self.api.get(path)
                self.assertEqual(response.status_code, 404 if path == "/api/none" else 200)
                self.assertEqual(response.headers["Cache-Control"], "no-store")
                self.assertIn("script-src 'self'", response.headers["Content-Security-Policy"])
                response.close()

    def test_page_cannot_run_model_text(self):
        script = (storage.ROOT / "tribunal" / "web" / "app.js").read_text(encoding="utf-8")
        for name in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(",
                     "localStorage", "sessionStorage"):
            self.assertNotIn(name, script)


class Configurations(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "stage-1.toml").write_text(text, encoding="utf-8")
            return load_configs(Path(folder))

    @staticmethod
    def toml(models, limit="4000"):
        lines = [f"{json.dumps(id)} = {json.dumps(model)}" for id, model in models.items()]
        return "\n".join(['title = "Stage 1"', f"max_tokens = {limit}", "[models]", *lines])

    def test_valid_file(self):
        config = self.load(self.toml(MODELS))["stage-1"]
        self.assertEqual((config.id, config.title, config.max_tokens), ("stage-1", "Stage 1", 4000))
        self.assertEqual(list(config.models), IDS)

    def test_invalid_files(self):
        cases = {
            "missing agent": self.toml({k: v for k, v in MODELS.items() if k != "judge-c"}),
            "eighth agent": self.toml(MODELS | {"judge-d": "maker/x"}),
            "automatic routing": self.toml(MODELS | {"judge-a": "openrouter/auto"}),
            "no model": self.toml(MODELS | {"judge-a": ""}),
            "no limit": self.toml(MODELS, "0"),
            "not TOML": "title =",
            "empty": "",
        }
        for name, text in cases.items():
            with self.subTest(name), self.assertRaisesRegex(ConfigError, "stage-1.toml"):
                self.load(text)

    def test_stage_1_uses_one_model_for_all_seven_agents(self):
        stage = load_configs()["stage-1"]
        self.assertEqual(len(stage.models), 7)
        self.assertEqual(len(set(stage.models.values())), 1)

    def test_stage_2_uses_one_model_for_advocates_and_another_for_judges(self):
        stages = load_configs()
        models = stages["stage-2"].models
        self.assertEqual(len(models), 7)
        advocates = {models[agent.id] for agent in ADVOCATES}
        judges = {models[agent.id] for agent in JUDGES}
        self.assertEqual((len(advocates), len(judges), len(advocates | judges)), (1, 1, 2))
        self.assertEqual(stages["stage-2"].max_tokens, stages["stage-1"].max_tokens)

    def test_stage_3_uses_one_model_for_advocates_and_a_different_one_for_each_judge(self):
        stages = load_configs()
        models = stages["stage-3"].models
        self.assertEqual(len(models), 7)
        advocates = {models[agent.id] for agent in ADVOCATES}
        judges = {models[agent.id] for agent in JUDGES}
        self.assertEqual((len(advocates), len(judges), len(advocates | judges)), (1, 3, 4))
        self.assertEqual(stages["stage-3"].max_tokens, stages["stage-1"].max_tokens)

    def test_every_stage_can_run_with_seven_calls_to_its_own_models(self):
        configs = load_configs()
        self.assertEqual(sorted(configs), ["stage-1", "stage-2", "stage-3"])
        for id, config in configs.items():
            with self.subTest(id), tempfile.TemporaryDirectory() as folder:
                client = FakeClient()
                api = create_app(configs, KEY, Path(folder), lambda *_: client,
                                 lambda s: None).test_client()
                run_id = api.post("/api/runs", json={"configuration": id}).json["id"]
                deadline = time.monotonic() + 20
                while (run := api.get(f"/api/runs/{run_id}").json)["running"]:
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(0.02)
                self.assertEqual(run["protocol"]["record"]["Status"], "COMPLETE")
                self.assertEqual([model for _, model, _ in client.inputs],
                                 list(config.models.values()))


del ApiCase  # only its subclasses are tests


if __name__ == "__main__":
    unittest.main()
