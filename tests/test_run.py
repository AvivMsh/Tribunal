"""G7 (failure handling): FR-14 and FR-15, with a fake client."""

import json
import re
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest import mock

from tests.test_checks import ARGUMENT, RULING
from tribunal import run as run_module
from tribunal import storage
from tribunal.client import RETRY, STOP_AGENT, STOP_RUN, OpenRouterClient, Reply, Usage
from tribunal.inputs import ADVOCATES, JUDGES, InputError
from tribunal.run import COMPLETE, INCOMPLETE, run_agents, start_run

AGENTS = ADVOCATES + JUDGES
IDS = [agent.id for agent in AGENTS]
MODELS = {id: f"maker/{id}" for id in IDS}
CHECKER = "maker/checker"
USAGE = Usage(100, 20, 120, Decimal("0.001"))

BUSY = Reply("rate limited", RETRY, detail="429: busy")
CUT_OFF = Reply("cut off", STOP_AGENT, text="## Verdict\nJUSTIFIED", detail="limit", usage=USAGE)
REJECTED = Reply("rejected", STOP_RUN, detail="402: no credit")


def answered(text):
    return Reply("answered", text=text, usage=USAGE)


def report(text, failing=()):
    """Answer a checker's input: every rule passes, except those named."""
    answer = re.search(r"<answer>\n(.*)\n</answer>", text, re.DOTALL)[1]
    quote = next(line for line in reversed(answer.split("\n")) if len(line.split()) > 2)
    results = []
    for rule, kind in re.findall(r"^- (\S+) \[(show|keep)\]", text, re.MULTILINE):
        failed = rule in failing
        needed = failed == (kind == "keep")
        results.append({"rule": rule, "result": "FAIL" if failed else "PASS",
                        "quote": quote if needed else "",
                        "note": "CHECKER NOTE" if failed else ""})
    return json.dumps({"results": results}, ensure_ascii=False)


class FakeClient:
    """Plays scripted replies per agent, then valid answers that meet every rule.

    `checks` holds, per agent, the rules that each check reports as broken, or a Reply.
    """

    def __init__(self, script=None, checks=None):
        self.script = {id: list(replies) for id, replies in (script or {}).items()}
        self.checks = {id: list(replies) for id, replies in (checks or {}).items()}
        self.inputs = []  # (agent id, model, text)
        self.checked = []  # the same, for calls to the checker

    def call(self, model, text):
        checked = re.search(r"^Check one answer from (.+?) \(", text, re.MULTILINE)
        if checked:
            id = next(a.id for a in AGENTS if a.name == checked[1])
            self.checked.append((id, model, text))
            planned = self.checks[id].pop(0) if self.checks.get(id) else ()
            return planned if isinstance(planned, Reply) else answered(report(text, planned))
        name = re.search(r"^You are ([^,.]*?)(?:,| of the Tribunal)", text, re.MULTILINE)[1]
        agent = next(a for a in AGENTS if a.name == name)
        self.inputs.append((agent.id, model, text))
        if self.script.get(agent.id):
            return self.script[agent.id].pop(0)
        return answered(RULING if agent.is_judge else ARGUMENT)


class RunCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.runs = folder.name
        # Files stay in memory for speed; every save is still checked in full.
        # tests/test_storage.py covers the disk.
        files = {}
        self.enterContext(mock.patch.object(
            storage, "_replace", lambda path, text: files.update({path: text})))
        self.enterContext(mock.patch.object(
            storage, "_read_files",
            lambda folder: (files[folder / "protocol.md"], files[folder / "budget.json"])))

    def play(self, script=None, checks=None):
        self.client = FakeClient(script, checks)
        self.waits = []
        run = start_run(MODELS, CHECKER, "test", self.runs)
        run_agents(run, self.client, sleep=self.waits.append)
        # Holds for every run: each call is recorded once, in order.
        for checking, made in ((False, self.client.inputs), (True, self.client.checked)):
            self.assertEqual(
                [(c.agent.id, c.requested_model) for c in run.calls if c.checking == checking],
                [(id, model) for id, model, _ in made])
        # Every agent has an answer or a stated problem, never both or neither.
        self.assertEqual(sorted([*run.answers, *run.problems]), sorted(IDS))
        self.assertEqual(run.status, INCOMPLETE if run.problems else COMPLETE)
        return run

    def called(self):
        return [id for id, _, _ in self.client.inputs]


class NormalRun(RunCase):
    def test_seven_calls_in_order(self):
        run = self.play()
        self.assertEqual(run.status, COMPLETE)
        self.assertEqual(self.called(), IDS)
        self.assertEqual([model for _, model, _ in self.client.inputs], list(MODELS.values()))
        self.assertEqual(set(run.prompt_versions), set(IDS))
        self.assertEqual(self.waits, [])

    def test_no_judge_sees_a_ruling(self):
        rulings = {j.id: RULING.replace("Lawful authority", f"Principle of {j.id}") for j in JUDGES}
        self.play({id: [answered(text)] for id, text in rulings.items()})
        for _, _, text in self.client.inputs:
            self.assertNotIn("Principle of judge", text)

    def test_judge_inputs_exist_before_any_ruling(self):
        events = []
        real = run_module.build_input
        client = FakeClient()

        def build(agent, *rest):
            events.append(("build", agent.id))
            return real(agent, *rest)

        def call(model, text):
            reply = FakeClient.call(client, model, text)
            if "# Required output\n\nReturn only this JSON" not in text:
                events.append(("call", client.inputs[-1][0]))
            return reply

        client.call = call
        with mock.patch.object(run_module, "build_input", build):
            run_agents(start_run(MODELS, CHECKER, "test", self.runs), client)
        judges = [event for event in events if event[1].startswith("judge")]
        self.assertEqual([kind for kind, _ in judges], ["build"] * 3 + ["call"] * 3)


class DifferentProviders(RunCase):
    """The real client with simulated responses in the styles of several providers."""

    MODELS = dict(zip(IDS, (
        "anthropic/claude-haiku-5.5", "openai/gpt-6-luna", "google/gemini-3.8-flash",
        "deepseek/deepseek-v4.1-flash", "anthropic/claude-sonnet-5.6",
        "openai/gpt-6.1-terra", "google/gemini-3.8-flash")))

    def play_providers(self, odd):
        """Run with real model names. `odd` changes the first response of an agent."""
        fake, odd = FakeClient(), dict(odd)

        def post(url, headers, body, timeout):
            request = json.loads(body)
            answers = len(fake.inputs)
            text = fake.call(request["model"], request["messages"][0]["content"]).text
            choice = {"finish_reason": "stop", "message": {"content": text}}
            # The answering model often has a longer name than the requested one.
            response = {"id": "gen-1", "model": request["model"] + "-20261201",
                        "choices": [choice], "usage": {"prompt_tokens": 9, "completion_tokens": 5,
                                                       "total_tokens": 14, "cost": 0.001}}
            asked = len(fake.inputs) > answers  # not a call to the checker
            change = odd.pop(fake.inputs[-1][0], None) if asked else None
            if change:
                change(response, choice)
            return 200, json.dumps(response).encode()

        run = start_run(self.MODELS, "z-ai/glm-5.4", "test", self.runs)
        run_agents(run, OpenRouterClient("test-key-not-real", 1000, post=post), lambda s: None)
        return run

    def test_other_styles_are_rejected_or_accepted_and_the_run_completes(self):
        def fenced(response, choice):
            choice["message"]["content"] = "```markdown\n" + choice["message"]["content"] + "```"

        def thinking_in_the_answer(response, choice):
            choice["message"]["content"] = "<think>Hm.</think>\n" + choice["message"]["content"]

        def separate_reasoning(response, choice):
            choice["message"]["reasoning"] = "The majority is 2 to 1."

        def no_usage(response, choice):
            del response["usage"]

        run = self.play_providers({
            "daenerys-targaryen": fenced, "grey-worm": thinking_in_the_answer,
            "tyrion-lannister": separate_reasoning, "judge-b": no_usage})
        self.assertEqual((run.status, run.problems), (COMPLETE, {}))
        rejected = [c.agent.id for c in run.calls if c.outcome == "invalid format"]
        self.assertEqual(rejected, ["daenerys-targaryen", "grey-worm"])
        self.assertEqual(run.calls[0].reply.model, "anthropic/claude-haiku-5.5-20261201")
        protocol, budget = storage.read_run(run.folder)
        self.assertNotIn("majority", json.dumps(protocol).lower())
        self.assertEqual(set(budget["totals"]["by_model"]), {*self.MODELS.values(), "z-ai/glm-5.4"})
        self.assertEqual(budget["totals"]["run"]["calls_not_reporting"]["cost_usd"], 1)

    def test_all_tokens_spent_on_hidden_reasoning(self):
        def cut_off(response, choice):
            choice.update(finish_reason="length", message={"content": None, "reasoning": "Hm"})

        run = self.play_providers({"judge-c": cut_off})
        self.assertEqual((run.status, list(run.problems)), (INCOMPLETE, ["judge-c"]))
        self.assertEqual(run.calls[-1].reply.usage.completion_tokens, 5)
        self.assertTrue({"judge-a", "judge-b"} <= set(run.answers))


class Retries(RunCase):
    def test_failed_calls_are_retried_with_the_same_input_and_model(self):
        run = self.play({"jon-snow": [BUSY, BUSY]})
        self.assertEqual(run.status, COMPLETE)
        first = [entry for entry in self.client.inputs if entry[0] == "jon-snow"]
        self.assertEqual(len(first), 3)
        self.assertEqual(len(set(first)), 1)
        self.assertEqual([(c.attempt, c.outcome) for c in run.calls[:3]],
                         [(1, "rate limited"), (2, "rate limited"), (3, "answered")])
        self.assertEqual(self.waits, [5, 20])

    def test_invalid_format_is_retried_and_its_cost_kept(self):
        run = self.play({"judge-b": [answered("The killing was justified.")]})
        self.assertEqual(run.status, COMPLETE)
        attempts = [c for c in run.calls if c.agent.id == "judge-b" and not c.checking]
        self.assertEqual([c.outcome for c in attempts], ["invalid format", "answered"])
        self.assertEqual(attempts[0].reply.usage, USAGE)
        self.assertEqual(self.waits, [])

    def test_never_more_than_three_attempts(self):
        self.play({"judge-a": [BUSY] * 10})
        self.assertEqual(self.called().count("judge-a"), 3)
        self.assertEqual(self.waits, [5, 20])

    def test_a_valid_ruling_is_never_retried_because_of_its_verdict(self):
        for verdict in ("JUSTIFIED", "NOT JUSTIFIED"):
            ruling = RULING.replace("NOT JUSTIFIED", verdict)
            run = self.play({j.id: [answered(ruling)] for j in JUDGES})
            self.assertEqual(self.called(), IDS)
            for judge in JUDGES:
                self.assertEqual(run.answers[judge.id].fields["Verdict"], verdict)


class FinalFailures(RunCase):
    def test_failed_advocate_means_no_judge_runs(self):
        run = self.play({"tyrion-lannister": [BUSY] * 3})
        self.assertEqual(self.called(), ["jon-snow"] + ["tyrion-lannister"] * 3)
        self.assertEqual(list(run.answers), ["jon-snow"])
        self.assertIn("failed after 3 of 3 attempts", run.problems["tyrion-lannister"])
        for id in IDS[2:]:
            self.assertIn("not run: Tyrion Lannister gave no valid argument", run.problems[id])

    def test_failed_judge_keeps_the_other_rulings(self):
        run = self.play({"judge-a": [answered("PARTLY JUSTIFIED")] * 3})
        self.assertEqual(set(run.problems), {"judge-a"})
        self.assertIn("invalid format", run.problems["judge-a"])
        self.assertEqual({"judge-b", "judge-c"} & set(run.answers), {"judge-b", "judge-c"})

    def test_cut_off_ruling_is_not_retried_or_used(self):
        run = self.play({"judge-b": [CUT_OFF]})
        self.assertEqual(self.called(), IDS)
        self.assertIn("failed after 1 of 3 attempts: cut off", run.problems["judge-b"])

    def test_rejected_request_stops_everything_at_once(self):
        run = self.play({"judge-b": [REJECTED]})
        self.assertEqual(self.called(), IDS[:6])
        self.assertIn("judge-a", run.answers)
        self.assertIn("402: no credit", run.problems["judge-b"])
        self.assertIn("not run: OpenRouter rejected the request", run.problems["judge-c"])


class BeforeAnyCall(RunCase):
    """A run that cannot start calls no model and leaves no files."""

    def tearDown(self):
        self.assertEqual(list(Path(self.runs).iterdir()), [])

    def test_bad_configuration(self):
        for models in ({}, MODELS | {"judge-a": ""}, MODELS | {"judge-d": "maker/x"}):
            with self.assertRaisesRegex(ValueError, "one model for each"):
                start_run(models, CHECKER, "test", self.runs)
        for checker in (None, ""):
            with self.assertRaisesRegex(ValueError, "compliance check"):
                start_run(MODELS, checker, "test", self.runs)

    def test_changed_charge_sheet(self):
        with mock.patch.object(run_module, "load_charge_sheet", side_effect=InputError("changed")):
            with self.assertRaises(InputError):
                start_run(MODELS, CHECKER, "test", self.runs)


if __name__ == "__main__":
    unittest.main()
