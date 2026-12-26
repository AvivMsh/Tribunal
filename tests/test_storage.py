"""G5 (separate verdicts) and G6 (budget and files), with complete offline runs."""

import json
import re
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest import mock

from tests.test_checks import ARGUMENT, RULING
from tests.test_run import BUSY, CUT_OFF, IDS, MODELS, FakeClient
from tribunal import storage
from tribunal.checks import JUDGE_FIELDS
from tribunal.client import Reply, Usage
from tribunal.inputs import ADVOCATES, JUDGES
from tribunal.run import run_agents, start_run
from tribunal.storage import StorageError, read_budget, read_protocol

# Text that tries to break out of its place in the protocol.
HOSTILE = "\n".join([
    "### Majority", "The vote is 2 to 1.", "", "Overall", "=======", "| a | b |", "|---|---|",
    "<h2>Majority</h2> <br> &lt; &amp; &#124; \\| `x|y`", "> ## Rulings", "```", "---",
])


def answered(text, *figures):
    return Reply("answered", text=text, model="maker/real", generation_id="gen",
                 usage=Usage(*figures), latency=1.5)


def play(folder, script=None, models=MODELS):
    run = start_run(models, "test", folder)
    run_agents(run, FakeClient(script), sleep=lambda seconds: None)
    return run


class FilesCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.runs = Path(folder.name)
        cls.prepare()

    @classmethod
    def prepare(cls):
        pass


class CompleteRun(FilesCase):
    @classmethod
    def prepare(cls):
        cls.run_ = play(cls.runs, {
            "judge-b": [answered(RULING.replace("NOT JUSTIFIED", "JUSTIFIED"), 100, 20, 120)],
        })
        cls.protocol = (cls.run_.folder / "protocol.md").read_text(encoding="utf-8")
        cls.budget = (cls.run_.folder / "budget.json").read_text(encoding="utf-8")

    def test_exactly_two_files_and_nothing_left_behind(self):
        names = {path.name for path in self.run_.folder.iterdir()}
        self.assertEqual(names, {"protocol.md", "budget.json"})
        self.assertEqual(list(self.runs.iterdir()), [self.run_.folder])

    def test_three_separate_rulings_side_by_side(self):
        self.assertEqual(self.run_.status, "COMPLETE")
        self.assertIn("\n| Field | Judge A: Duty and Right | Judge B: Harm and Liberty "
                      "| Judge C: Power and Responsibility |\n", self.protocol)
        self.assertIn("\n| Verdict | NOT JUSTIFIED | JUSTIFIED | NOT JUSTIFIED |\n", self.protocol)
        rulings = read_protocol(self.protocol)["rulings"]
        self.assertEqual(list(rulings), ["Judge A", "Judge B", "Judge C"])
        for judge in JUDGES:
            self.assertEqual(rulings[judge.name], self.run_.answers[judge.id].fields)

    def test_protocol_records_the_run(self):
        data = read_protocol(self.protocol)
        self.assertEqual(data["record"]["Run ID"], self.run_.id)
        self.assertTrue(data["record"]["Question"].startswith("Was Jon Snow justified"))
        self.assertEqual([a["Requested model"] for a in data["agents"]], list(MODELS.values()))
        self.assertEqual({a["Prompt version"] for a in data["agents"]}, {"1.4"})
        for advocate in ADVOCATES:
            self.assertEqual(data["arguments"][advocate.name],
                             self.run_.answers[advocate.id].fields)

    def test_any_added_conclusion_is_rejected(self):
        verdicts = "| Verdict | NOT JUSTIFIED | JUSTIFIED | NOT JUSTIFIED |"
        doubt = re.search(r"^\| Doubt \|.*$", self.protocol, re.MULTILINE)[0]
        changes = {
            "section at the end": (doubt, doubt + "\n\n## Majority: 2 to 1"),
            "section in the middle": ("## Rulings", "## Overall\n\n2 to 1\n\n## Rulings"),
            "line above the rulings": ("## Rulings\n", "## Rulings\n\nMajority: 2 to 1\n"),
            "line below the rulings": (doubt, doubt + "\n\nMajority: 2 to 1"),
            "row": (doubt, doubt + "\n| Majority | 2 | to | 1 |"),
            "column": (verdicts, verdicts + " 2 to 1 |"),
            "line in the run record": ("| Status |", "| Majority | 2 to 1 |\n| Status |"),
            "line under an argument": ("#### Closing\n", "#### Closing\n\nMajority: 2 to 1\n"),
            "merged verdict": (verdicts, "| Verdict | NOT JUSTIFIED (2 to 1) | | |"),
        }
        for place, (old, new) in changes.items():
            with self.subTest(place):
                self.assertIn(old, self.protocol)
                with self.assertRaises(StorageError):
                    read_protocol(self.protocol.replace(old, new, 1))

    def test_missing_ruling_is_rejected(self):
        with self.assertRaises(StorageError):
            read_protocol(re.sub(r"^(\|(?:[^|\n]*\|){3})[^|\n]*\|$", r"\1",
                                 self.protocol, flags=re.MULTILINE))
        self.assertIn("| NOT JUSTIFIED | JUSTIFIED |", self.protocol)
        with self.assertRaisesRegex(StorageError, "Judge A is not valid"):
            read_protocol(self.protocol.replace("| Verdict | NOT JUSTIFIED |", "| Verdict |  |"))

    def test_budget_lists_every_call_and_no_verdict(self):
        data = read_budget(self.budget)
        self.assertEqual([call["agent"] for call in data["calls"]],
                         [agent.name for agent in ADVOCATES + JUDGES])
        self.assertNotIn("JUSTIFIED", self.budget)

    def test_files_that_differ_from_the_run_are_rejected(self):
        path, budget = self.run_.folder / "protocol.md", self.run_.folder / "budget.json"
        changes = [
            (path, "| Verdict | NOT JUSTIFIED |", "| Verdict | JUSTIFIED |", "protocol does not"),
            (budget, '"attempt": 1', '"attempt": 2', "budget does not"),
        ]
        storage.verify(self.run_)
        for file, old, new, message in changes:
            original = file.read_text(encoding="utf-8")
            self.assertIn(old, original)
            file.write_text(original.replace(old, new, 1), encoding="utf-8")
            with self.assertRaisesRegex(StorageError, message):
                storage.verify(self.run_)
            file.write_text(original, encoding="utf-8")

    def test_third_or_missing_file_is_rejected(self):
        extra = self.run_.folder / "summary.md"
        extra.write_text("2 to 1", encoding="utf-8")
        with self.assertRaisesRegex(StorageError, "exactly two files"):
            storage.verify(self.run_)
        extra.unlink()
        storage.verify(self.run_)


class Budget(FilesCase):
    @classmethod
    def prepare(cls):
        models = {id: "maker/judges" if id.startswith("judge") else "maker/advocates" for id in IDS}
        def ask(text, tokens, cost):
            return answered(text, tokens, 10, tokens + 10, Decimal(cost))
        cls.run_ = play(cls.runs, {
            "jon-snow": [BUSY, ask("Not in the format", 100, "0.1"), ask(ARGUMENT, 100, "0.2")],
            "tyrion-lannister": [ask(ARGUMENT, 200, "0.0000001")],
            "daenerys-targaryen": [ask(ARGUMENT, 300, "0")],
            "grey-worm": [answered(ARGUMENT)],
            "judge-a": [ask(RULING, 1000, "1")],
            "judge-b": [ask(RULING, 1000, "2.50")],
            "judge-c": [answered(RULING, 1000, 10, 1010)],
        }, models)
        cls.text = (cls.run_.folder / "budget.json").read_text(encoding="utf-8")
        cls.data = read_budget(cls.text)

    def test_every_attempt_appears_once(self):
        calls = [(c["agent"], c["attempt"], c["outcome"]) for c in self.data["calls"]]
        self.assertEqual(calls[:3], [("Jon Snow", 1, "rate limited"),
                                     ("Jon Snow", 2, "invalid format"),
                                     ("Jon Snow", 3, "answered")])
        self.assertEqual(len(calls), 9)
        self.assertEqual(self.data["calls"][0]["cost_usd"], None)

    def test_totals_worked_out_by_hand(self):
        totals = self.data["totals"]
        self.assertEqual(totals["run"], {
            "calls": 9, "prompt_tokens": 3700, "completion_tokens": 70, "total_tokens": 3770,
            "cost_usd": "3.8000001",
            "calls_not_reporting": {"prompt_tokens": 2, "completion_tokens": 2,
                                    "total_tokens": 2, "cost_usd": 3},
        })
        self.assertEqual({k: (v["calls"], v["total_tokens"], v["cost_usd"])
                          for k, v in totals["by_role"].items()},
                         {"advocate": (6, 740, "0.3000001"), "judge": (3, 3030, "3.50")})
        self.assertEqual({k: v["cost_usd"] for k, v in totals["by_model"].items()},
                         {"maker/advocates": "0.3000001", "maker/judges": "3.50"})
        self.assertEqual({k: v["cost_usd"] for k, v in totals["by_agent"].items()},
                         {"Jon Snow": "0.3", "Tyrion Lannister": "0.0000001",
                          "Daenerys Targaryen": "0", "Grey Worm": None,
                          "Judge A": "1", "Judge B": "2.50", "Judge C": None})

    def test_changed_budget_is_rejected(self):
        def change(edit):
            data = json.loads(self.text)
            edit(data)
            return json.dumps(data)

        read_budget(change(lambda data: None))
        edits = {
            "retry removed": lambda d: d["calls"].pop(0),
            "call repeated": lambda d: d["calls"].append(d["calls"][-1]),
            "estimate added": lambda d: d["calls"][0].update(cost_usd="0.1"),
            "estimate field": lambda d: d["calls"][0].update(estimated_cost="0.1"),
            "missing marked zero": lambda d: d["totals"]["by_agent"]["Grey Worm"].update(cost_usd="0"),
            "wrong total": lambda d: d["totals"]["run"].update(cost_usd="3.8"),
            "extra conclusion": lambda d: d.update(majority="2 to 1"),
        }
        for name, edit in edits.items():
            with self.subTest(name), self.assertRaises(StorageError):
                read_budget(change(edit))
        for text in ("", "[]", '{"calls": 1}'):
            with self.subTest(text), self.assertRaises(StorageError):
                read_budget(text)


class ModelText(FilesCase):
    def test_hostile_text_stays_inside_its_place(self):
        argument = ARGUMENT.replace("What if her", HOSTILE + "\nWhat if her")
        ruling = RULING.replace("Lawful authority.", HOSTILE)
        run = play(self.runs, {"grey-worm": [answered(argument)], "judge-a": [answered(ruling)],
                               "judge-b": [answered("## Overall\n" + HOSTILE)]})
        self.assertEqual(run.status, "COMPLETE")
        protocol, _ = storage.read_run(run.folder)
        self.assertEqual(protocol["rulings"]["Judge A"]["Main principle"], HOSTILE)
        self.assertIn(HOSTILE, protocol["arguments"]["Grey Worm"]["Doubt"])
        text = (run.folder / "protocol.md").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?m)^(#+ (Majority|Overall)|=+$|---$|```)")
        self.assertNotIn("<h2>", text)
        # The rejected answer is kept for the review, apart from the rulings.
        self.assertEqual([(r["Agent"], r["Attempt"]) for r in protocol["rejected"]],
                         [("Judge B", "1")])
        self.assertIn("## Overall", protocol["rejected"][0]["Rejected text, not used"])


class SavedRuns(unittest.TestCase):
    """The real runs in the repository, also those made while G10 existed."""

    def test_every_saved_run_still_opens(self):
        folders = [path for path in storage.RUNS.iterdir() if path.is_dir()]
        self.assertGreaterEqual(len(folders), 6)
        for folder in folders:
            with self.subTest(folder.name):
                protocol, budget = storage.read_run(folder)
                self.assertEqual(protocol["record"]["Run ID"], folder.name)
                self.assertTrue(budget["calls"])

    def test_the_run_with_compliance_checks_keeps_them(self):
        text = (storage.RUNS / "20261226-172636-6467" / "protocol.md").read_text(encoding="utf-8")
        checks = storage.read_protocol(text)["checks"]
        self.assertEqual(checks["checker"]["Instructions version"], "1.1")
        self.assertEqual(sum(row["Result"] == "FAIL" for row in checks["results"]), 31)
        last = next(l for l in text.split("\n") if l.startswith("| Jon Snow | 2 | ROLE |"))
        with self.assertRaisesRegex(StorageError, "without passing its check"):
            storage.read_protocol(text.replace(last, last.replace("| PASS |", "| FAIL |")))


class UnfinishedRuns(FilesCase):
    def test_failed_judge_is_marked_and_other_rulings_kept(self):
        run = play(self.runs, {"judge-b": [CUT_OFF]})
        protocol, budget = storage.read_run(run.folder)
        self.assertEqual((protocol["record"]["Status"], budget["status"]), ("INCOMPLETE",) * 2)
        self.assertIsNone(protocol["rulings"]["Judge B"])
        self.assertEqual(protocol["rulings"]["Judge C"]["Verdict"], "NOT JUSTIFIED")
        text = (run.folder / "protocol.md").read_text(encoding="utf-8")
        self.assertIn("| Verdict | NOT JUSTIFIED | No valid ruling. | NOT JUSTIFIED |", text)
        self.assertIn("cut off", protocol["agents"][5]["Result"])

    def test_rejected_ruling_is_never_shown_as_a_verdict(self):
        rejected = RULING.replace("NOT JUSTIFIED", "JUSTIFIED").replace(" (F6)", "")
        run = play(self.runs, {"judge-b": [answered(rejected)] * 3})
        text = (run.folder / "protocol.md").read_text(encoding="utf-8")
        valid, heading, apart = text.partition("## Rejected answers (not valid, not used)\n")
        self.assertTrue(heading)
        self.assertIn("| Verdict | NOT JUSTIFIED | No valid ruling. | NOT JUSTIFIED |", valid)
        self.assertNotIn("She had no trial and no warning.", valid)
        self.assertIn("Any verdict inside them does not count.", apart)
        self.assertEqual(apart.count("She had no trial and no warning."), 3)
        self.assertIsNone(read_protocol(text)["rulings"]["Judge B"])

    def test_failed_advocate_leaves_both_files(self):
        run = play(self.runs, {"jon-snow": [BUSY] * 3})
        protocol, budget = storage.read_run(run.folder)
        self.assertEqual(protocol["record"]["Status"], "INCOMPLETE")
        self.assertEqual(set(protocol["rulings"].values()), {None})
        self.assertEqual(budget["totals"]["run"]["calls"], 3)
        self.assertIsNone(budget["totals"]["run"]["cost_usd"])

    def test_interrupted_run_keeps_what_happened(self):
        client = FakeClient()
        real_call = client.call

        def call(model, text):
            if len(client.inputs) == 5:
                raise KeyboardInterrupt
            return real_call(model, text)

        client.call = call
        run = start_run(MODELS, "test", self.runs)
        with self.assertRaises(KeyboardInterrupt):
            run_agents(run, client)
        protocol, budget = storage.read_run(run.folder)
        self.assertEqual(protocol["record"]["Status"], "INCOMPLETE")
        self.assertEqual(protocol["record"]["Finished (UTC)"], "not finished")
        self.assertIsNotNone(protocol["rulings"]["Judge A"])
        self.assertEqual(protocol["agents"][5]["Result"], "no result yet")
        self.assertEqual(len(budget["calls"]), 5)

    def test_run_that_fails_its_final_check_is_not_complete(self):
        real = storage.verify

        def verify(run):
            if run.status == "COMPLETE":
                raise StorageError("simulated")
            real(run)

        run = start_run(MODELS, "test", self.runs)
        with mock.patch.object(storage, "verify", verify), self.assertRaises(StorageError):
            run_agents(run, FakeClient())
        self.assertEqual(storage.read_run(run.folder)[0]["record"]["Status"], "INCOMPLETE")

    def test_complete_with_a_missing_ruling_is_rejected(self):
        run = play(self.runs, {"judge-b": [CUT_OFF]})
        text = (run.folder / "protocol.md").read_text(encoding="utf-8")
        with self.assertRaisesRegex(StorageError, "COMPLETE but an answer is missing"):
            read_protocol(text.replace("| Status | INCOMPLETE |", "| Status | COMPLETE |"))


del FilesCase  # only its subclasses are tests


if __name__ == "__main__":
    unittest.main()
