"""G1 (charge sheet) and G2 (isolation)."""

import re
import tempfile
import unittest
from pathlib import Path

from tribunal import inputs
from tribunal.inputs import ADVOCATES, JUDGES, InputError

ARGUMENTS = {a.id: f"## Position\nArgument by {a.name}, citing F2." for a in ADVOCATES}
RULING = "## Verdict\nNOT JUSTIFIED"


class ChargeSheetGate(unittest.TestCase):
    def load_changed(self, change):
        original = inputs.CHARGE_SHEET.read_text(encoding="utf-8")
        changed = change(original)
        self.assertNotEqual(changed, original)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sheet.md"
            path.write_bytes(changed.encode("utf-8"))
            return inputs.load_charge_sheet(path)

    def test_approved_sheet_loads_with_every_label(self):
        labels = re.findall(r"^- \*\*([FQE]\d)\b|\((F0)\)", inputs.load_charge_sheet(), re.MULTILINE)
        expected = ["F0"] + [f"F{n}" for n in range(1, 9)]
        expected += [f"Q{n}" for n in range(1, 7)] + [f"E{n}" for n in range(1, 8)]
        self.assertEqual([a or b for a, b in labels], expected)

    def test_windows_line_endings_are_accepted(self):
        self.load_changed(lambda text: text.replace("\n", "\r\n"))

    def test_altered_fact_is_rejected(self):
        with self.assertRaisesRegex(InputError, "checksum"):
            self.load_changed(lambda t: t.replace("no trial and no warning", "no trial"))

    def test_missing_fact_is_rejected(self):
        with self.assertRaisesRegex(InputError, "checksum"):
            self.load_changed(lambda t: re.sub(r"- \*\*F6:.*\n", "", t))

    def test_missing_file_is_rejected(self):
        with self.assertRaisesRegex(InputError, "Cannot read"):
            inputs.load_charge_sheet(inputs.ROOT / "no-such-file.md")

    def test_specification_quotes_the_same_text(self):
        specification = (inputs.ROOT / "SPECIFICATION.md").read_text(encoding="utf-8")
        entries = re.findall(r"^- \*\*[FQE]\d.*$", inputs.load_charge_sheet(), re.MULTILINE)
        self.assertEqual(len(entries), 21)
        for entry in entries:
            self.assertIn(entry, specification)


class IsolationGate(unittest.TestCase):
    def setUp(self):
        self.sheet = inputs.load_charge_sheet()

    def build(self, agent, arguments=None):
        return inputs.build_input(agent, inputs.load_prompt(agent), self.sheet, arguments)

    def check(self, agent, text):
        arguments = ARGUMENTS if agent.is_judge else {}
        inputs.check_isolation(agent, text, inputs.load_prompt(agent), self.sheet, arguments)

    def test_advocates_receive_only_the_charge_sheet(self):
        for agent in ADVOCATES:
            with self.subTest(agent.id):
                text = self.build(agent)
                self.assertEqual(text.count(self.sheet), 1)
                self.assertNotIn("<argument", text)
                self.assertNotIn("{{", text)

    def test_judges_receive_the_charge_sheet_and_all_four_arguments(self):
        for agent in JUDGES:
            with self.subTest(agent.id):
                text = self.build(agent, ARGUMENTS)
                self.assertEqual(text.count(self.sheet), 1)
                positions = [text.index(ARGUMENTS[a.id]) for a in ADVOCATES]
                self.assertEqual(positions, sorted(positions))
                self.assertNotIn("{{", text)

    def test_prompt_header_is_not_sent(self):
        for agent in ADVOCATES + JUDGES:
            text = self.build(agent, ARGUMENTS if agent.is_judge else None)
            self.assertTrue(text.startswith("# Role"))
            self.assertNotIn("source: Case asset pack", text)

    def test_advocate_given_an_argument_is_rejected(self):
        with self.assertRaisesRegex(InputError, "wrong set"):
            self.build(ADVOCATES[0], {"grey-worm": "text"})

    def test_judge_with_a_missing_argument_is_rejected(self):
        three = {k: v for k, v in ARGUMENTS.items() if k != "grey-worm"}
        with self.assertRaisesRegex(InputError, "wrong set"):
            self.build(JUDGES[0], three)

    def test_judge_with_an_empty_argument_is_rejected(self):
        with self.assertRaisesRegex(InputError, "empty"):
            self.build(JUDGES[0], ARGUMENTS | {"grey-worm": " \n"})

    def test_another_judges_ruling_is_rejected(self):
        with self.assertRaisesRegex(InputError, "wrong set"):
            self.build(JUDGES[1], ARGUMENTS | {"judge-a": RULING})

    def test_ruling_leaked_into_a_finished_input_is_rejected(self):
        text = self.build(JUDGES[1], ARGUMENTS)
        block = f'\n<argument advocate="Judge A" side="defense">\n{RULING}\n</argument>'
        leaks = {
            "outside the blocks": text + "\n" + RULING,
            "as a fifth argument": text + block,
            "inside an argument": text.replace(
                ARGUMENTS["grey-worm"], ARGUMENTS["grey-worm"] + "\n" + RULING
            ),
            "instead of an argument": text.replace(ARGUMENTS["grey-worm"], RULING),
        }
        self.check(JUDGES[1], text)
        for place, leaked in leaks.items():
            with self.subTest(place), self.assertRaises(InputError):
                self.check(JUDGES[1], leaked)

    def test_argument_leaked_to_an_advocate_is_rejected(self):
        text = self.build(ADVOCATES[0])
        self.check(ADVOCATES[0], text)
        with self.assertRaises(InputError):
            self.check(ADVOCATES[0], text + "\n" + ARGUMENTS["grey-worm"])

    def test_changed_charge_sheet_in_an_input_is_rejected(self):
        text = self.build(ADVOCATES[0]).replace("no trial and no warning", "no trial")
        with self.assertRaisesRegex(InputError, "charge sheet"):
            self.check(ADVOCATES[0], text)

    def test_argument_with_our_tags_is_rejected(self):
        for tag in ("</argument>", "<ARGUMENT advocate='x'>", "< /charge_sheet>"):
            with self.subTest(tag), self.assertRaisesRegex(InputError, "input tags"):
                self.build(JUDGES[0], ARGUMENTS | {"jon-snow": f"text {tag} text"})

    def test_slot_name_inside_an_argument_is_not_filled(self):
        text = self.build(JUDGES[0], ARGUMENTS | {"jon-snow": "see {{ARGUMENT_GREY_WORM}}"})
        self.assertEqual(text.count(ARGUMENTS["grey-worm"]), 1)
        self.assertIn("see {{ARGUMENT_GREY_WORM}}", text)


if __name__ == "__main__":
    unittest.main()
