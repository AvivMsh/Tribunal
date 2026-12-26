"""The checker test itself, with simulated reports. No model is called."""

import contextlib
import io
import json
import re
import tempfile
import unittest
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from unittest import mock

from experiments.compliance_checker import try_checker
from experiments.compliance_checker.test_compliance import FakeChecker
from tests.test_run import BUSY, CUT_OFF, REJECTED, USAGE, answered
from experiments.compliance_checker.try_checker import REVIEWS, TestError, load_cases, main, read_key
from tribunal.client import Reply, Usage

KEY = REVIEWS.read_text(encoding="utf-8")
CASES = {stage: load_cases(stage)[1] for stage in (1, 2, 3)}


def perfect(stage):
    """Return, per agent, one report that names exactly the broken rules."""
    return {case.agent.id: [list(case.broken)] for case in CASES[stage]}


class Trial(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.folder = self.home / "results"

    def play(self, stage, checks, paid=True, folder=None):
        """Run the whole script. Return its exit code, printed text and saved record."""
        self.waits, self.made = [], []
        # A new folder each time: two results of one second would share a name.
        self.folder = folder or Path(tempfile.mkdtemp(dir=self.home)) / "results"

        def client(api_key, max_tokens):
            self.made.append(FakeChecker(checks=checks))
            return self.made[-1]

        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            code = main([str(stage)] + ["--paid"] * paid, client, self.folder, self.waits.append)
        path = re.search(r"^Saved in (.+)$", printed.getvalue(), re.MULTILINE)
        saved = json.loads(Path(path[1]).read_text(encoding="utf-8")) if path else None
        return code, printed.getvalue(), saved


class Key(unittest.TestCase):
    def test_known_violations_are_in_the_key(self):
        def broken(stage, name):
            return next(c.broken for c in CASES[stage] if c.agent.name == name)
        self.assertLessEqual({"ASK-3", "ASK-5", "E2", "E7"}, set(broken(3, "Judge C")))  # Z1, Z2
        self.assertLessEqual({"HOW-3", "ALT-1-1", "ALT-4-4"}, set(broken(3, "Grey Worm")))  # Z3
        self.assertLessEqual({"E5", "ASK-1", "OUT-2"}, set(broken(3, "Judge A")))  # Z4, Z6
        self.assertIn("ADMIT-5", broken(1, "Jon Snow"))  # W2
        self.assertEqual(broken(2, "Tyrion Lannister"), {})

    def test_every_listed_rule_is_read(self):
        section = KEY.split("## Answer key for the checker test")[1].split("### What this")[0]
        listed = sum(len(row.split(", ")) for row in
                     re.findall(r"^\| [^|]+ \| (?:Broken|Borderline) \| ([^|]+) \|", section, re.M)
                     if row != "none")
        self.assertEqual(sum(len(c.broken) + len(c.borderline)
                             for cases in CASES.values() for c in cases), listed)

    def test_a_damaged_key_is_refused(self):
        row = "| Tyrion Lannister | Broken | none | Every rule is met |\n"
        self.assertIn(row, KEY)
        for old, new in [
            (row, ""),  # an agent is missing
            (row, row.replace("none", "ASK-1")),  # an advocate has no such rule
            (row, row.replace("none", "E1, E1")),
            (row, row.replace("none", "E1") + row.replace("Broken | none", "Borderline | E1")),
            (row, row.replace("Broken", "Perhaps")),
            (row, row.replace("Tyrion Lannister", "Varys")),
            ("### Stage 2, run", "### Stage two, run"),
            ("## Answer key for the checker test\n", "## Something else\n"),
        ]:
            with self.subTest(new), self.assertRaises(TestError):
                load_cases(2, KEY.replace(old, new))


class Inputs(unittest.TestCase):
    def test_the_checker_gets_the_saved_answer_and_no_other_ruling_or_key(self):
        for stage, cases in CASES.items():
            rulings = [c.answer for c in cases if c.agent.is_judge]
            for case in cases:
                with self.subTest(f"{stage} {case.agent.id}"):
                    found = [r for r in rulings if r in case.request]
                    self.assertEqual(found, [case.answer] if case.agent.is_judge else [])
                    self.assertEqual(case.request.count("<argument "),
                                     4 if case.agent.is_judge else 0)
                    self.assertEqual(case.request.count(case.answer), 1)
                    for why in (*case.broken.values(), *case.borderline.values()):
                        self.assertNotIn(why, case.request)


class Comparison(Trial):
    def test_a_checker_that_finds_everything_passes(self):
        for stage in (1, 2, 3):
            code, text, saved = self.play(stage, perfect(stage))
            self.assertEqual((code, saved["passed"], len(self.made[0].checked)), (0, True, 7))
            self.assertNotIn("MISSED", text)
            self.assertNotIn("WRONGLY", text)
            self.assertIn("PASSED: no broken rule was missed", text)

    def test_one_missed_rule_fails_the_test_and_is_named(self):
        for case in CASES[3]:
            for id in case.broken:
                if id.startswith("ALT") and not id.endswith("-2"):
                    continue  # the others behave the same
                checks = perfect(3)
                checks[case.agent.id][0].remove(id)
                with self.subTest(f"{case.agent.id} {id}"):
                    code, text, saved = self.play(3, checks)
                    self.assertEqual((code, saved["passed"]), (1, False))
                    self.assertIn(f"  MISSED {id}: {case.broken[id]}", text)
                    self.assertEqual(sum(len(a["missed"]) for a in saved["answers"]), 1)

    def test_a_checker_that_approves_everything_fails(self):
        code, text, _ = self.play(2, {})
        self.assertEqual(code, 1)
        self.assertEqual(text.count("MISSED"), sum(len(c.broken) for c in CASES[2]))

    def test_a_good_rule_that_is_rejected_is_reported_but_misses_nothing(self):
        checks = perfect(2)
        checks["tyrion-lannister"][0].append("KEY-1")
        code, text, saved = self.play(2, checks)
        self.assertEqual((code, text.count("WRONGLY REJECTED KEY-1: CHECKER NOTE")), (0, 1))
        self.assertEqual(saved["answers"][1]["wrongly_rejected"], ["KEY-1"])

    def test_borderline_rules_count_neither_way(self):
        checks = perfect(1)
        for case in CASES[1]:
            checks[case.agent.id][0] += case.borderline
        code, text, saved = self.play(1, checks)
        self.assertEqual(code, 0)
        self.assertNotIn("MISSED", text)
        self.assertNotIn("WRONGLY", text)
        self.assertEqual(sum(len(a["borderline_rejected"]) for a in saved["answers"]),
                         sum(len(c.borderline) for c in CASES[1]))


class Failures(Trial):
    def test_an_answer_without_a_report_never_passes(self):
        # Tyrion's answer in stage 2 breaks nothing, so nothing could be "missed" there.
        for replies, calls in (([answered("All good.")] * 3, 3), ([BUSY] * 3, 3), ([CUT_OFF], 1)):
            code, text, saved = self.play(2, perfect(2) | {"tyrion-lannister": replies})
            self.assertEqual((code, saved["passed"]), (1, False))
            self.assertIn("Tyrion Lannister: NOT CHECKED", text)
            self.assertEqual(len(saved["answers"][1]["calls"]), calls)
            self.assertEqual(len(self.made[0].checked), 6 + calls)

    def test_a_bad_report_is_kept_and_asked_for_again(self):
        checks = perfect(2)
        checks["jon-snow"].insert(0, answered("Sorry, no JSON."))
        code, _, saved = self.play(2, checks)
        self.assertEqual((code, self.waits), (0, []))
        self.assertEqual([c["rejected_text"] for c in saved["answers"][0]["calls"]],
                         ["Sorry, no JSON.", ""])

    def test_a_rejected_request_stops_all_spending(self):
        code, text, saved = self.play(2, {"daenerys-targaryen": [REJECTED]})
        self.assertEqual((code, len(self.made[0].checked)), (1, 3))
        self.assertEqual(text.count("NOT CHECKED"), 5)
        self.assertEqual([a["checked"] for a in saved["answers"]], [True, True] + [False] * 5)


class Spending(Trial):
    def test_nothing_is_sent_or_saved_without_paid(self):
        code, text, saved = self.play(3, {}, paid=False)
        self.assertEqual((code, self.made, saved, self.folder.exists()), (0, [], None, False))
        self.assertIn("Nothing was sent", text)

    def test_paid_needs_a_key(self):
        with mock.patch.dict("os.environ", clear=True), self.assertRaises(TestError), \
                contextlib.redirect_stdout(io.StringIO()):
            main(["3", "--paid"], folder=self.folder)
        self.assertFalse(self.folder.exists())

    def test_actual_usage_is_added_up_and_unknown_cost_is_not_hidden(self):
        checks = perfect(2)
        checks["jon-snow"].insert(0, Reply("answered", text="x", usage=Usage(50, 5, 55, None)))
        _, text, saved = self.play(2, checks)
        total = saved["totals"]
        self.assertEqual((total["calls"], total["prompt_tokens"], total["completion_tokens"]),
                         (8, 7 * USAGE.prompt_tokens + 50, 7 * USAGE.completion_tokens + 5))
        self.assertEqual(Decimal(total["cost_usd"]), 7 * USAGE.cost)
        self.assertIn("incomplete: 1 calls", text)

    def test_progress_is_saved_before_a_crash(self):
        class Broken(FakeChecker):
            def call(self, model, text):
                if len(self.checked) == 2:
                    raise KeyboardInterrupt
                return super().call(model, text)
        with self.assertRaises(KeyboardInterrupt), contextlib.redirect_stdout(io.StringIO()):
            main(["2", "--paid"], lambda *_: Broken(), self.folder)
        saved = json.loads(next(self.folder.glob("*.json")).read_text(encoding="utf-8"))
        self.assertEqual((saved["totals"]["calls"], saved["passed"]), (2, False))

    def test_a_result_is_never_replaced_and_a_repeated_final_test_is_shown(self):
        with mock.patch.object(try_checker, "datetime") as clock:
            clock.now.return_value = datetime(2026, 12, 27, 9, 0, 0)
            self.play(1, perfect(1), folder=self.folder)
            first = next(self.folder.iterdir()).read_bytes()
            with self.assertRaises(FileExistsError):
                self.play(1, {}, folder=self.folder)
        name = "stage-1-20261227-090000.json"
        self.assertEqual((self.folder / name).read_bytes(), first)
        _, text, saved = self.play(1, perfect(1), folder=self.folder)
        self.assertIn(f"It has been run before: {name}", text)
        self.assertEqual(saved["earlier_tests_of_this_stage"], [name])


if __name__ == "__main__":
    unittest.main()
