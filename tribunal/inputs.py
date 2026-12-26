"""Loads the charge sheet and prompts, and builds each agent's input."""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASE_ID = "TRB-JS-001"
CHARGE_SHEET = ROOT / "charge_sheet" / "trb-js-001.md"
CHECKSUM = ROOT / "charge_sheet" / "trb-js-001.sha256"
PROMPTS = ROOT / "prompts"


class InputError(Exception):
    """The charge sheet, a prompt or an agent's input is not valid."""


@dataclass(frozen=True)
class Agent:
    id: str  # also the prompt's file name
    name: str
    role: str  # as written in the prompt header
    side: str = ""  # advocates only

    @property
    def is_judge(self):
        return not self.side


@dataclass(frozen=True)
class Prompt:
    version: str
    body: str  # the prompt without its header, which is never sent


# Every judge receives the arguments in this order.
ADVOCATES = (
    Agent("jon-snow", "Jon Snow", "Advocate, defense", "defense"),
    Agent("tyrion-lannister", "Tyrion Lannister", "Advocate, defense", "defense"),
    Agent("daenerys-targaryen", "Daenerys Targaryen", "Advocate, prosecution", "prosecution"),
    Agent("grey-worm", "Grey Worm", "Advocate, prosecution", "prosecution"),
)
JUDGES = (
    Agent("judge-a", "Judge A", "Judge, Duty and Right"),
    Agent("judge-b", "Judge B", "Judge, Harm and Liberty"),
    Agent("judge-c", "Judge C", "Judge, Power and Responsibility"),
)

_SLOT = re.compile(r"\{\{(\w+)\}\}")
OUR_TAGS = re.compile(
    r"<\s*/?\s*(?:argument|charge_sheet|answer|draft|broken_rules)\b", re.IGNORECASE
)
_SHEET_BLOCK = re.compile(r"<charge_sheet>\n(.*?)\n</charge_sheet>", re.DOTALL)
_ARGUMENT_BLOCK = re.compile(
    r'<argument advocate="([^"]*)" side="([^"]*)">\n(.*?)\n</argument>', re.DOTALL
)


def _read(path):
    try:
        return path.read_text(encoding="utf-8")  # line endings become \n
    except (OSError, UnicodeDecodeError) as error:
        raise InputError(f"Cannot read {path.name}: {error}") from error


def load_charge_sheet(path=CHARGE_SHEET, checksum_path=CHECKSUM):
    """Return the charge sheet, or stop if it differs from the approved text (G1)."""
    text = _read(path)
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != _read(checksum_path).strip():
        raise InputError("The charge sheet does not match its stored checksum.")
    return text.strip()


def load_prompt(agent, folder=PROMPTS):
    """Return an agent's prompt after checking that its header fits the agent."""
    match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", _read(folder / f"{agent.id}.md"), re.DOTALL)
    if not match:
        raise InputError(f"{agent.id}: the prompt has no header.")
    header = dict(re.findall(r"^(\w+): (.+)$", match[1], re.MULTILINE))
    expected = {"agent": agent.name, "role": agent.role, "case": CASE_ID}
    for field, value in expected.items():
        if header.get(field) != value:
            raise InputError(f"{agent.id}: the prompt header must say {field}: {value}")
    if not re.fullmatch(r"\d+\.\d+", header.get("version", "")):
        raise InputError(f"{agent.id}: the prompt has no valid version.")
    return Prompt(header["version"], match[2].strip())


def build_input(agent, prompt, charge_sheet, arguments=None):
    """Return the text sent to one agent.

    `arguments` maps each advocate's id to their argument. Judges need all four;
    advocates must not receive any.
    """
    arguments = arguments or {}
    allowed = {advocate.id for advocate in ADVOCATES} if agent.is_judge else set()
    if set(arguments) != allowed:
        raise InputError(f"{agent.id}: wrong set of arguments: {sorted(arguments)}")
    for author, text in arguments.items():
        if not text.strip():
            raise InputError(f"{agent.id}: the argument from {author} is empty.")
        if OUR_TAGS.search(text):
            raise InputError(f"{agent.id}: the argument from {author} contains input tags.")

    values = {"CHARGE_SHEET": charge_sheet}
    for author, text in arguments.items():
        values["ARGUMENT_" + author.upper().replace("-", "_")] = text
    slots = _SLOT.findall(prompt.body)
    if sorted(slots) != sorted(values):
        raise InputError(f"{agent.id}: unexpected prompt slots: {slots}")

    # One pass, so a slot name inside an argument is never filled.
    text = _SLOT.sub(lambda slot: values[slot[1]], prompt.body)
    check_isolation(agent, text, prompt, charge_sheet, arguments)
    return text


def check_isolation(agent, text, prompt, charge_sheet, arguments):
    """Stop unless a finished input holds exactly what the agent may receive (G2).

    It reads the finished text instead of trusting how it was built.
    """
    check_blocks(agent, text, charge_sheet, arguments)
    if _without_material(text) != _without_material(prompt.body):
        raise InputError(f"{agent.id}: the input holds text from outside the prompt.")


def check_blocks(agent, text, charge_sheet, arguments):
    """Stop unless a text holds the charge sheet once and only the allowed arguments."""
    if _SHEET_BLOCK.findall(text) != [charge_sheet]:
        raise InputError(f"{agent.id}: the input must hold the charge sheet once, unchanged.")
    expected = []
    if agent.is_judge:
        expected = [(a.name, a.side, arguments.get(a.id)) for a in ADVOCATES]
    if _ARGUMENT_BLOCK.findall(text) != expected:
        raise InputError(f"{agent.id}: the input holds the wrong arguments.")


def _without_material(text):
    text = _SHEET_BLOCK.sub("<charge_sheet/>", text)
    return _ARGUMENT_BLOCK.sub(r'<argument advocate="\1" side="\2"/>', text)
