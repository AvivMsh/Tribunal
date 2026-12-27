"""G9 (API), against a fake OpenRouter client."""

import json
import logging
import re
import tempfile
import threading
import time
import tomllib
import unittest
from pathlib import Path

from tests.test_checks import RULING
from tests.test_run import CUT_OFF, IDS, MODELS, FakeClient, answered
from tribunal import storage
from tribunal.inputs import ADVOCATES, JUDGES
from tribunal.server import ConfigError, Settings, create_app, load_settings

KEY = "test-key-not-real"
SETTINGS = Settings(MODELS | {"judge-c": "maker/gone"}, 500)


def entry(id, price="0.000001", **changes):
    """One entry of OpenRouter's model list that the application can use."""
    return {
        "id": id, "name": id, "context_length": 100000,
        "architecture": {"input_modalities": ["text"], "output_modalities": ["text"]},
        "pricing": {"prompt": price, "completion": price},
        "top_provider": {"max_completion_tokens": 50000},
        "supported_parameters": ["max_tokens"], "endpoints": ["/api/v1/chat/completions"],
    } | changes


LIST = [entry(model) for model in MODELS.values()] + [entry("maker/free", "0"), entry("openrouter/auto")]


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

    def make_app(self, key=KEY, fetch=lambda: LIST):
        def make_client(api_key, max_tokens):
            client = FakeClient(self.script)
            real_call = client.call

            def call(model, text):
                self.assertTrue(self.may_answer.wait(20))
                return real_call(model, text)

            client.call = call
            self.clients.append((api_key, max_tokens, client))
            return client

        app = create_app(SETTINGS, key, self.runs, make_client, lambda s: None, fetch)
        return app.test_client()

    def start(self, api=None, **changes):
        body = {"models": MODELS} | changes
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
        body = json.dumps({"models": MODELS})
        for request in ({"data": {"models": "maker/free"}}, {"data": body},
                        {"data": body, "content_type": "text/plain"}, {"json": []},
                        {"query_string": {"models": body}}):
            with self.subTest(request):
                self.assertEqual(self.api.post("/api/runs", **request).status_code, 400)
        self.assertEqual(self.api.get("/api/runs?models=maker/free").json, {"runs": []})
        self.assert_no_run()

    def test_no_run_can_start_without_a_key(self):
        for missing in (None, "", "  "):
            api = self.make_app(key=missing)
            self.assertFalse(api.get("/api/models").json["key_set"])
            self.assertEqual(self.start(api).status_code, 503)
        self.assert_no_run()

    def test_wrong_choice_of_models(self):
        cases = {
            "none": None, "text": "maker/free", "list": list(MODELS.values()), "empty": {},
            "missing agent": {k: v for k, v in MODELS.items() if k != "judge-c"},
            "eighth agent": MODELS | {"judge-d": "maker/free"},
            "not in the list": MODELS | {"judge-a": "maker/unknown"},
            "router": MODELS | {"judge-a": "openrouter/auto"},
            "no model": MODELS | {"judge-a": ""},
            "not text": MODELS | {"judge-a": ["maker/free"]},
        }
        for name, models in cases.items():
            with self.subTest(name):
                self.assertEqual(self.start(models=models).status_code, 400)
        self.assert_no_run()

    def test_no_run_can_start_without_the_model_list(self):
        def fail():
            raise OSError("no connection")

        api = self.make_app(fetch=fail)
        self.assertEqual(api.get("/api/models").json["models"], [])
        self.assertEqual(self.start(api).status_code, 503)
        self.assert_no_run()

    def test_each_agent_uses_the_model_chosen_for_it(self):
        one = dict.fromkeys(reversed(IDS), "maker/free")
        for models, label in ((MODELS, "7 models, chosen on the page"),
                              (one, "1 model, chosen on the page")):
            with self.subTest(label):
                data = self.finish(self.start(models=models).json["id"])
                self.assertEqual(data["protocol"]["record"]["Status"], "COMPLETE")
                self.assertEqual(data["protocol"]["record"]["Configuration"], label)
                self.assertEqual([(id, model) for id, model, _ in self.clients[-1][2].inputs],
                                 [(id, models[id]) for id in IDS])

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
        self.assertEqual(data["protocol"]["record"]["Configuration"],
                         "7 models, chosen on the page")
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
    def test_models_are_listed_with_prices_but_no_secrets(self):
        response = self.api.get("/api/models")
        data = response.json
        self.assertEqual(sorted(data), ["agents", "key_set", "models"])
        self.assertTrue(data["key_set"])
        # Judge C's default is not in the list, so a free model takes its place.
        self.assertEqual({agent["id"]: agent["default"] for agent in data["agents"]},
                         MODELS | {"judge-c": "maker/free"})
        self.assertEqual([agent["id"] for agent in data["agents"]], IDS)
        self.assertEqual(len(data["models"]), 8)
        self.assertEqual(data["models"][0], {"id": "maker/free", "name": "maker/free", "free": True,
                                             "input_price": "0.00", "output_price": "0.00"})
        self.assertEqual(data["models"][1]["input_price"], "1.00")
        self.assertNotIn(KEY, response.text)

    def test_page_offers_no_presets_and_names_both_downloads(self):
        web = storage.ROOT / "tribunal" / "web"
        text = "".join((web / name).read_text(encoding="utf-8") for name in ("index.html", "app.js"))
        self.assertIsNone(re.search(r"stage[- ][123]", text, re.IGNORECASE))
        self.assertNotIn("all-models", text)  # one menu for each agent, none for all of them
        for words in ('["Download Protocol", "protocol.md"]', '["Download Budget", "budget.json"]'):
            self.assertIn(words, text)

    def test_page_files_are_served_and_nothing_is_cacheable(self):
        for path in ("/", "/app.js", "/style.css", "/api/models", "/api/runs", "/api/none"):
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


class SettingsFile(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "models.toml"
            path.write_text(text, encoding="utf-8")
            return load_settings(path)

    @staticmethod
    def toml(models, limit="500"):
        lines = [f"{id} = {json.dumps(model)}" for id, model in models.items()]
        return "\n".join([f"max_tokens = {limit}", "[defaults]", *lines])

    def test_valid_file(self):
        self.assertEqual(self.load(self.toml(SETTINGS.defaults)), SETTINGS)
        self.assertEqual(load_settings().max_tokens, 16000)

    def test_defaults_are_the_models_of_the_final_run(self):
        _, budget = storage.read_run(storage.RUNS / "20261226-180428-f5c1")
        used = {(call["agent"], call["requested_model"]) for call in budget["calls"]}
        defaults = load_settings().defaults
        self.assertEqual({(a.name, defaults[a.id]) for a in ADVOCATES + JUDGES}, used)

    def test_invalid_files(self):
        missing = {id: model for id, model in MODELS.items() if id != "judge-c"}
        for text in ("", "defaults =", "max_tokens = 500", "defaults = 5\nmax_tokens = 500",
                     self.toml(missing), self.toml(MODELS | {"judge-d": "maker/x"}),
                     self.toml(MODELS | {"judge-a": 5}), self.toml(MODELS, "0"),
                     self.toml(MODELS, "true")):
            with self.subTest(text), self.assertRaisesRegex(ConfigError, "models.toml"):
                self.load(text)


class RecordedStages(unittest.TestCase):
    """M4: the stage files are records of the runs that closed each stage."""

    RUNS = {"stage-1": ("20261226-094331-a8b9", 1, 1, 1), "stage-2": ("20261226-102504-1561", 1, 1, 2),
            "stage-3": ("20261226-180428-f5c1", 1, 3, 4)}  # models: advocates, judges, all

    def test_stage_files_match_the_recorded_runs(self):
        for stage, (run_id, *counts) in self.RUNS.items():
            with self.subTest(stage):
                text = (storage.ROOT / "docs" / "stages" / f"{stage}.toml").read_text(encoding="utf-8")
                models = tomllib.loads(text)["models"]
                advocates = {models[agent.id] for agent in ADVOCATES}
                judges = {models[agent.id] for agent in JUDGES}
                self.assertEqual([len(advocates), len(judges), len(advocates | judges)], counts)
                protocol, budget = storage.read_run(storage.RUNS / run_id)
                self.assertEqual(protocol["record"]["Status"], "COMPLETE")
                used = {(call["agent"], call["requested_model"]) for call in budget["calls"]}
                names = {agent.id: agent.name for agent in ADVOCATES + JUDGES}
                self.assertEqual(used, {(names[id], model) for id, model in models.items()})


del ApiCase  # only its subclasses are tests


if __name__ == "__main__":
    unittest.main()
