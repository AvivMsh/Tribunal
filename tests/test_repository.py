"""G8 (repository): versioned, complete prompts and no secrets."""

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from tribunal import inputs
from tribunal.checks import ADVOCATE_FIELDS, JUDGE_FIELDS
from tribunal.inputs import ADVOCATES, JUDGES, ROOT, InputError

ADVOCATE_PROFILE = [
    "Task", "Background", "Values", "Key evidence to stress", "How to argue",
    "Must admit", "Blind spots", "Tone", "Must not",
]
JUDGE_PROFILE = [
    "Main focus", "The three books behind this judge", "Questions this judge must ask",
    "What matters most", "Limits", "Your ruling",
]
REMINDERS = "Reminders"
NOT_THE_THINKERS = "The judges do not pretend to be Kant, Mill, or Arendt."

SECRETS = re.compile(
    r"sk-[A-Za-z0-9_-]{20,}"  # OpenRouter and similar keys
    r"|\bAKIA[A-Z0-9]{16}\b"  # AWS access key
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)


def prompt_problems(agent, body):
    """Return what a prompt is missing."""
    parts = re.split(r"^# (.+)\n", body, flags=re.MULTILINE)
    sections = dict(zip(parts[1::2], parts[2::2]))

    def filled(section):
        pieces = re.split(r"^## (.+)\n", sections.get(section, ""), flags=re.MULTILINE)
        return [name for name, text in zip(pieces[1::2], pieces[2::2]) if text.strip()]

    problems = []
    if filled("Your profile") != (JUDGE_PROFILE if agent.is_judge else ADVOCATE_PROFILE):
        problems.append("profile")
    if filled("Required output") != list(JUDGE_FIELDS if agent.is_judge else ADVOCATE_FIELDS):
        problems.append("output format")
    rules = re.findall(r"^- \*\*E\d:\*\* (.+)$", inputs.load_charge_sheet(), re.MULTILINE)
    if len(rules) != 7 or any(rule not in sections.get("Evidence rules", "") for rule in rules):
        problems.append("evidence rules")
    if agent.is_judge and NOT_THE_THINKERS not in body:
        problems.append("FR-16")
    if not sections.get(REMINDERS, "").strip():
        problems.append("reminders")
    return problems


def reminders(agent):
    """Return the prompt's own reminders, which must not differ between sides."""
    return inputs.load_prompt(agent).body.split(f"# {REMINDERS}\n")[1].split("\n# ")[0].strip()


class PromptGate(unittest.TestCase):
    def test_exactly_seven_prompts(self):
        files = {path.stem for path in inputs.PROMPTS.iterdir()}
        self.assertEqual(files, {agent.id for agent in ADVOCATES + JUDGES})
        self.assertEqual(len(files), 7)

    def test_every_prompt_is_versioned_and_complete(self):
        for agent in ADVOCATES + JUDGES:
            with self.subTest(agent.id):
                prompt = inputs.load_prompt(agent)
                self.assertEqual(prompt_problems(agent, prompt.body), [])

    def test_reminders_are_the_same_for_both_sides_and_all_judges(self):
        advocates = {reminders(agent) for agent in ADVOCATES}
        judges = {reminders(agent) for agent in JUDGES}
        self.assertEqual((len(advocates), len(judges)), (1, 1))
        # All seven share the same start; only the last items depend on the role.
        shared = [re.split(r"^As an? ", text, flags=re.MULTILINE)[0] for text in advocates | judges]
        self.assertEqual(shared[0], shared[1])

    def test_missing_elements_are_caught(self):
        advocate, judge = ADVOCATES[0], JUDGES[0]
        cases = [
            (advocate, r"^## Must admit\n.*\n", "profile"),
            (advocate, r"(?<=^## Must admit\n).*\n", "profile"),
            (advocate, r"^## Closing\n.*\n", "output format"),
            (advocate, r"^- Leave out events.*\n", "evidence rules"),
            (judge, r"^## Limits\n.*\n", "profile"),
            (judge, r"The judges do not pretend.*\n", "FR-16"),
            (judge, r"^# Reminders\n", "reminders"),
        ]
        for agent, removed, problem in cases:
            with self.subTest(removed):
                body, count = re.subn(
                    removed, "", inputs.load_prompt(agent).body, flags=re.MULTILINE
                )
                self.assertEqual(count, 1)
                self.assertIn(problem, prompt_problems(agent, body))

    def test_bad_headers_are_rejected(self):
        agent = ADVOCATES[0]
        original = (inputs.PROMPTS / "jon-snow.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            for old, new in [
                ("version: 1.4\n", ""),
                ("agent: Jon Snow\n", "agent: Grey Worm\n"),
                ("---\nagent", "agent"),
            ]:
                with self.subTest(old):
                    self.assertIn(old, original)
                    changed = original.replace(old, new, 1)
                    (Path(folder) / "jon-snow.md").write_text(changed, encoding="utf-8")
                    with self.assertRaises(InputError):
                        inputs.load_prompt(agent, Path(folder))


class SecretsGate(unittest.TestCase):
    def test_no_secrets_in_the_repository(self):
        # Tracked files, and new files that Git does not ignore.
        listing = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT, capture_output=True, check=True, timeout=30,
        )
        names = [name for name in listing.stdout.decode("utf-8").split("\0") if name]
        self.assertIn("SPECIFICATION.md", names)
        for name in names:
            path = ROOT / name
            with self.subTest(name):
                self.assertFalse(path.name.startswith(".env"), "environment file")
                if path.is_file():
                    text = path.read_bytes().decode("utf-8", errors="ignore")
                    self.assertIsNone(SECRETS.search(text), "possible secret")

    def test_secrets_are_recognised(self):
        # Built from pieces so that this file does not contain a match itself.
        for secret in ("sk-or-" + "v1-" + "0a" * 32, "AKIA" + "B" * 16,
                       "-----BEGIN RSA " + "PRIVATE KEY-----"):
            self.assertIsNotNone(SECRETS.search(f'KEY = "{secret}"'))


class ModelNeutral(unittest.TestCase):
    def test_only_the_configuration_names_a_model_or_provider(self):
        names = re.compile(r"claude|haiku|sonnet|\bopus|anthropic|openai|\bgpt|gemini|gemma|deepseek", re.I)
        files = [p for folder in ("tribunal", "tribunal/web", "prompts")
                 for p in (ROOT / folder).iterdir() if p.is_file()]
        files += (ROOT / "experiments").rglob("*.md")
        self.assertGreater(len(files), 15)
        for path in files:
            self.assertIsNone(names.search(path.read_text(encoding="utf-8")), path.name)


class PrivateMaterials(unittest.TestCase):
    def test_application_never_mentions_the_private_folder(self):
        files = list((ROOT / "tribunal").rglob("*.py"))
        self.assertTrue(files)
        for path in files:
            self.assertNotIn("materials", path.read_text(encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main()
