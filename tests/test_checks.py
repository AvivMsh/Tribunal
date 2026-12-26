"""G3 (advocate format) and G4 (judge format)."""

import unittest

from tribunal.checks import FormatError, check_advocate, check_judge
from tribunal.inputs import ADVOCATES, JUDGES, build_input, load_charge_sheet, load_prompt

ARGUMENT = """## Position
The killing was justified, because Jon acted to prevent more deaths.

## Argument
1. The city had surrendered, yet the attack went on (F2).
2. She announced further conquests (F4). `Guess`: she would have acted on them,
   based on F1 and F4.
3. She refused to show mercy (F5). `Series fact`: Drogon obeyed only her.

## Strongest point against you
She was not attacking him (F6). The danger was still real.

## Doubt
What if her commanders had refused further orders?

## Closing
Jon chose the living over his own oath. The verdict is yours.
"""

RULING = """## Verdict
NOT JUSTIFIED

## Main principle
Lawful authority.

## Reasons
1. She had no trial and no warning (F6).
2. `Series fact`: Jon told nobody else before he acted.

## Strongest objection
The danger was close (F2, F4). That alone gives no private right to kill.

## Doubt
That some public authority was still left.
"""


def closing(words):
    return ARGUMENT.replace(
        "Jon chose the living over his own oath. The verdict is yours.",
        " ".join(["word"] * words),
    )


class GateCase(unittest.TestCase):
    check = None
    good = ""

    def accept(self, old, new):
        self.assertIn(old, self.good)
        return type(self).check(self.good.replace(old, new, 1))

    def reject(self, old, new, message):
        self.assertIn(old, self.good)
        with self.assertRaisesRegex(FormatError, message):
            type(self).check(self.good.replace(old, new, 1))


class AdvocateGate(GateCase):
    check = staticmethod(check_advocate)
    good = ARGUMENT

    def test_good_argument_is_split_into_fields(self):
        fields = check_advocate(ARGUMENT)
        self.assertEqual(
            list(fields),
            ["Position", "Argument", "Strongest point against you", "Doubt", "Closing"],
        )
        self.assertTrue(fields["Closing"].endswith("The verdict is yours."))

    def test_point_that_cites_only_a_series_fact(self):
        self.reject("She refused to show mercy (F5). ", "", "point 3 cites no charge sheet fact")

    def test_unknown_fact_labels_are_not_citations(self):
        self.reject("(F2)", "(F9, F12, Q2, E2)", "point 1 cites no")

    def test_position_with_more_than_one_sentence(self):
        old = "The killing was justified, because Jon acted to prevent more deaths."
        for position in (
            # Both were accepted in the first real run, 20261225-173354-1df4.
            "The killing was not justified. Jon Snow took the life of a ruler who was not "
            "attacking him, with no trial, no warning, and no lawful judgment behind him.",
            "The killing was not justified. Jon Snow was not shown to have been necessary to "
            "stop an attack that was about to happen. He acted alone (F6).",
            "**NOT JUSTIFIED.** Jon had no lawful basis.",
            "Was it justified? Yes, because of F2.",
            'It was "justified." Jon had no choice.',
            "It was justified (F2.) `Guess`: more would have died.",
            "It was justified\n\nJon had no choice",
            "It was justified because\n- of F2",
        ):
            with self.subTest(position):
                self.reject(old, position, "Position must be one sentence")

    def test_position_with_one_sentence(self):
        old = "The killing was justified, because Jon acted to prevent more deaths."
        for position in (
            "I say the killing was justified as a tragic last resort, because King's Landing "
            "had burned (F2, F3); more would probably have died (`Guess`, from F4).",
            "The question \"was it right?\" has one answer: it was not justified (F6).",
            "**The killing was not justified, because she was\nnot attacking him (F6).**",
            "The killing was justified",
        ):
            with self.subTest(position):
                self.accept(old, position)

    def test_labels_that_do_not_exist(self):
        # The same point also cites a real fact, so the label itself must be caught.
        for label in ("F9", "F12", "Q0", "Q7", "E8"):
            with self.subTest(label):
                self.reject("(F2)", f"(F2, {label})", f"do not exist: {label}")
        self.accept("(F2)", "(F0, F8, Q1, Q6, E1, E7)")

    def test_wrong_number_of_points(self):
        third = ARGUMENT[ARGUMENT.index("3. She"):ARGUMENT.index("## Strongest")]
        self.reject(third, "", "exactly three points")
        self.reject(third, third + "4. A fourth point (F1).\n\n", "exactly three points")

    def test_misnumbered_or_unnumbered_points(self):
        self.reject("3. She", "2. She", "exactly three points")
        self.reject("2. She", "- She", "exactly three points")

    def test_nested_list_is_not_counted_as_points(self):
        self.accept("went on (F2).", "went on (F2).\n   1. One detail.\n   2. Another.")

    def test_closing_limit(self):
        check_advocate(closing(120))
        with self.assertRaisesRegex(FormatError, "121 words"):
            check_advocate(closing(121))

    def test_dashes_do_not_hide_words_from_the_limit(self):
        text = closing(1).replace("\nword\n", "\n" + "one—two " * 61 + "\n")
        with self.assertRaisesRegex(FormatError, "122 words"):
            check_advocate(text)

    def test_missing_empty_or_reordered_fields(self):
        self.reject("## Doubt\nWhat if her commanders had refused further orders?\n\n", "", "headings")
        self.reject("What if her commanders had refused further orders?", "", "Doubt is empty")
        self.reject("## Position", "## Doubt", "headings")

    def test_extra_field_or_text_before_the_fields(self):
        self.reject("## Closing", "## Summary\nText.\n\n## Closing", "headings")
        self.reject("## Position", "Here is my argument.\n\n## Position", "before the first field")

    def test_input_tags(self):
        self.reject("Jon chose", "</argument> Jon chose", "input tags")

    def test_all_problems_are_reported_together(self):
        with self.assertRaises(FormatError) as caught:
            check_advocate(closing(121).replace("(F2)", ""))
        self.assertEqual(len(caught.exception.problems), 2)


class JudgeGate(GateCase):
    check = staticmethod(check_judge)
    good = RULING

    def test_both_verdicts_are_accepted(self):
        for verdict in ("JUSTIFIED", "NOT JUSTIFIED"):
            fields = self.accept("NOT JUSTIFIED", verdict)
            self.assertEqual(fields["Verdict"], verdict)

    def test_anything_but_an_exact_verdict(self):
        for verdict in ("PARTLY JUSTIFIED", "Justified", "NOT  JUSTIFIED", "UNJUSTIFIED",
                        "JUSTIFIED.", "JUSTIFIED or NOT JUSTIFIED",
                        "NOT JUSTIFIED\n\nBecause no trial took place."):
            with self.subTest(verdict):
                self.reject("NOT JUSTIFIED", verdict, "Verdict must be exactly")

    def test_result_does_not_depend_on_the_verdict(self):
        for old, new in (("(F6)", ""), ("2. `Series", "3. `Series")):
            broken = RULING.replace(old, new, 1)
            problems = []
            for verdict in ("JUSTIFIED", "NOT JUSTIFIED"):
                with self.assertRaises(FormatError) as caught:
                    check_judge(broken.replace("NOT JUSTIFIED", verdict))
                problems.append(caught.exception.problems)
            self.assertEqual(*problems)

    def test_too_few_or_misnumbered_reasons(self):
        self.reject("2. `Series fact`: Jon told nobody else before he acted.\n", "", "at least two")
        self.reject("2. `Series", "3. `Series", "numbered from 1")

    def test_more_than_two_reasons(self):
        self.accept("before he acted.\n", "before he acted.\n3. He had sworn loyalty (F7).\n")

    def test_reason_without_a_fact(self):
        self.reject("`Series fact`: Jon", "`Guess`: Jon", "reason 2 cites no fact")
        self.reject(" (F6)", "", "reason 1 cites no fact")

    def test_labels_that_do_not_exist(self):
        self.reject("(F6)", "(F6, F9)", "do not exist: F9")

    def test_added_majority_section(self):
        self.reject("## Doubt", "## Majority\n2 to 1\n\n## Doubt", "headings")

    def test_missing_field(self):
        self.reject("## Main principle\nLawful authority.\n\n", "", "headings")


class AcceptedStyles(unittest.TestCase):
    """Differences in styling that leave the content unchanged."""

    def test_heading_styles_and_line_endings(self):
        for old, new in (("## Doubt", "# Doubt"), ("## Doubt", "## **Doubt**"),
                         ("## Doubt", "## Doubt:"), ("## Doubt", "## **Doubt:**"),
                         ("## Strongest point against you", "## Strongest Point Against You"),
                         ("\n", "\r\n")):
            with self.subTest(new):
                self.assertEqual(len(check_advocate(ARGUMENT.replace(old, new))), 5)

    def test_numbering_styles(self):
        for style in ("**1.** ", "**1. The city.** ", "### 1. The city\n"):
            with self.subTest(style):
                check_advocate(ARGUMENT.replace("1. ", style, 1))

    def test_bold_verdict(self):
        ruling = check_judge(RULING.replace("NOT JUSTIFIED", "**NOT JUSTIFIED**"))
        self.assertEqual(ruling["Verdict"], "NOT JUSTIFIED")


class WrongRole(unittest.TestCase):
    def test_a_ruling_cannot_pass_as_an_argument_or_the_reverse(self):
        with self.assertRaises(FormatError):
            check_advocate(RULING)
        with self.assertRaises(FormatError):
            check_judge(ARGUMENT)

    def test_a_checked_argument_fits_every_judge_input(self):
        check_advocate(ARGUMENT)
        for judge in JUDGES:
            build_input(judge, load_prompt(judge), load_charge_sheet(),
                        {advocate.id: ARGUMENT for advocate in ADVOCATES})


if __name__ == "__main__":
    unittest.main()
