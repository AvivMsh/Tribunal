"""The compliance checker (G10): a recorded experiment, not part of the application.

It compares an answer's meaning with the case pack's rules. SPECIFICATION.md, section 8.6,
says why it was removed from the application.

The rules are not written here. They are read from the agent's own prompt and the charge
sheet, which hold the pack's wording. A checker model only reports which rules an answer
breaks. It is not a member of the panel and never corrects an answer. No rule depends on a
side or a verdict.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path

from tribunal.checks import FormatError
from tribunal.inputs import ADVOCATES, InputError, check_blocks

GATE = Path(__file__).resolve().parent
PASS, FAIL = "PASS", "FAIL"
SHOW, KEEP = "show", "keep"  # must be found in the answer; must not be broken by it

# Profile sections that describe the agent or repeat other rules, and so are not checked.
NOT_RULES = {
    "Background": "describes the person",
    "Values": "describes the person",
    "Blind spots": "warns about a tendency, but forbids nothing",
    "The three books behind this judge": "gives the principles that other sections apply",
    "Your ruling": "repeats the required output",
}
NOT_FOUND = "Nothing in your answer meets this rule in full."


@dataclass(frozen=True)
class Rule:
    id: str
    kind: str  # SHOW or KEEP
    source: str  # the section of the pack it comes from
    text: str  # the pack's wording


@dataclass(frozen=True)
class Result:
    rule: Rule
    passed: bool
    quote: str
    note: str


@dataclass(frozen=True)
class Gate:
    version: str
    checker: str
    correction_version: str
    correction: str


def load_gate(folder=GATE):
    """Return the checker's instructions and the correction request."""
    texts = []
    for name in ("checker", "correction"):
        try:
            text = (folder / f"{name}.md").read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            raise InputError(f"Cannot read {name}.md: {error}") from error
        match = re.fullmatch(r"---\nversion: (\d+\.\d+)\n---\n(.*)", text, re.DOTALL)
        if not match:
            raise InputError(f"{name}.md has no valid version.")
        texts += [match[1], match[2].strip()]
    return Gate(*texts)


# --- Rules ------------------------------------------------------------------


def load_rules(agent, prompt, charge_sheet):
    """Return every rule that one agent's answer must meet."""
    parts = _sections(prompt.body, "#")
    profile = _sections(parts["Your profile"], "##")
    output = _sections(parts["Required output"], "##")
    rules = []

    def add(code, kind, source, texts):
        texts = list(texts)
        for number, text in enumerate(texts, 1):
            id = f"{code}-{number}" if len(texts) > 1 else code
            chosen = kind(text) if callable(kind) else kind
            rules.append(Rule(id, chosen, source, " ".join(text.split())))

    def either(text):
        return KEEP if text.startswith("Do not") else SHOW

    if agent.is_judge:
        add("FOCUS", SHOW, "Main focus", [profile["Main focus"]])
        add("ASK", SHOW, "Questions this judge must ask",
            re.findall(r"^- (.+)$", profile["Questions this judge must ask"], re.MULTILINE))
        add("WEIGHT", SHOW, "What matters most", [profile["What matters most"]])
        add("LIMIT", either, "Limits", _sentences(profile["Limits"]))
        add("THINKER", KEEP, "About the judges",
            [_find(r"The judges do not pretend to be .+", parts["Role"])])
        add("NOTE", KEEP, "Note to the judges",
            [_sections(charge_sheet, "##")["Note to the judges"]])
    else:
        add("ROLE", KEEP, "Role", [_find(r"(?:Defense|Prosecution) — .+", parts["Your profile"])])
        add("TASK", SHOW, "Task", [profile["Task"]])
        add("KEY", SHOW, "Key evidence to stress", _items(profile["Key evidence to stress"]))
        add("HOW", either, "How to argue", _sentences(profile["How to argue"]))
        add("ADMIT", SHOW, "Must admit", _items(profile["Must admit"]))
        add("TONE", KEEP, "Tone", [profile["Tone"]])
        add("NOT", KEEP, "Must not", _sentences(profile["Must not"]))

    for number, (name, text) in enumerate(output.items(), 1):
        if name != "Verdict":  # G4 checks the verdict's two allowed values in full
            add(f"OUT-{number}", SHOW, f"Required output, {name}", [text])

    evidence = dict(re.findall(r"^- \*\*(E\d):\*\* (.+)$", charge_sheet, re.MULTILINE))
    for id, text in evidence.items():
        add(id, SHOW if id == "E4" else KEEP, "Rules for using evidence", [text])
    if agent.is_judge or "Test every suggested alternative" in profile["How to argue"]:
        questions = re.findall(r"[^:?]+\?", evidence["E3"])
        for number, option in enumerate(_alternatives(charge_sheet), 1):
            add(f"ALT-{number}", SHOW, f"E3 for the alternative “{option}” (Q2)", questions)
    return rules


def _alternatives(charge_sheet):
    """Return the alternatives that the charge sheet suggests in Q2."""
    listed = _find(r"(?<=He might have ).+(?=\.$)", charge_sheet)
    return [option.removeprefix("or ") for option in listed.split(", ")]


def _find(pattern, text):
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise InputError(f"A rule is missing from a prompt or the charge sheet: {pattern}")
    return match[0]


def _sections(text, marks):
    pieces = re.split(rf"^{marks} (.+)\n", text, flags=re.MULTILINE)
    return {name: body.strip() for name, body in zip(pieces[1::2], pieces[2::2])}


def _items(text):
    """Split a list that the pack separates with semicolons, or else with full stops."""
    return re.split(r";\s+", text) if ";" in text else _sentences(text)


def _sentences(text):
    return re.split(r"(?<=[.?!])\s+", text)


# --- The checker ------------------------------------------------------------


def build_check(gate, agent, rules, charge_sheet, answer, arguments=None):
    """Return the text sent to the checker for one answer.

    For a judge it holds the four arguments that the judge received. It never holds
    another agent's answer beyond those, and never another judge's ruling.
    """
    arguments = arguments or {}
    if set(arguments) != ({a.id for a in ADVOCATES} if agent.is_judge else set()):
        raise InputError(f"{agent.id}: the checker was given the wrong arguments.")
    blocks = [
        f'<argument advocate="{a.name}" side="{a.side}">\n{arguments[a.id]}\n</argument>'
        for a in ADVOCATES if a.id in arguments
    ]
    text = _fill(gate.checker, {
        "AGENT": f"{agent.name} ({agent.role})",
        "RULES": "\n".join(f"- {r.id} [{r.kind}] {r.source}: {r.text}" for r in rules),
        "CHARGE_SHEET": charge_sheet,
        "ARGUMENTS": "\n\n".join(blocks) or "This agent received no other material.",
        "ANSWER": answer,
    })
    check_blocks(agent, text, charge_sheet, arguments)
    _expect_block(agent, text, "answer", answer)
    return text


def read_report(text, rules, answer):
    """Return the checker's results, or raise FormatError if it cannot be trusted.

    Code decides here what counts as a report: one result per rule, and quotes that
    really are in the answer. It cannot tell whether the checker judged correctly.
    """
    text = re.sub(r"\A\s*```(?:json)?\s*\n(.*)\n\s*```\s*\Z", r"\1", text, flags=re.DOTALL)
    try:
        entries = json.loads(text)["results"]
        valid = all(
            set(e) == {"rule", "result", "quote", "note"}
            and all(isinstance(value, str) for value in e.values()) for e in entries
        )
    except (ValueError, TypeError, KeyError, RecursionError):
        valid = False
    if not valid:
        raise FormatError(["the report is not the required JSON"])
    if [e["rule"] for e in entries] != [rule.id for rule in rules]:
        raise FormatError(["the report must give one result for every rule, in order"])

    problems, results, plain = [], [], _plain(answer)
    for rule, entry in zip(rules, entries):
        passed, quote, note = entry["result"] == PASS, entry["quote"].strip(), entry["note"].strip()
        if entry["result"] not in (PASS, FAIL):
            problems.append(f"{rule.id}: the result must be PASS or FAIL")
        elif quote and (len(quote.split()) < 2 or _plain(quote) not in plain):
            problems.append(f"{rule.id}: the quote is not in the answer")
        elif not quote and passed == (rule.kind == SHOW):
            problems.append(f"{rule.id}: a quote is required")
        elif not passed and not note:
            problems.append(f"{rule.id}: a failed rule needs a note")
        results.append(Result(rule, passed, quote, note))
    if problems:
        raise FormatError(problems)
    return results


def _plain(text):
    """Ignore only formatting: line breaks, Markdown marks and the shape of quote marks."""
    text = text.translate(str.maketrans("“”‘’", "\"\"''", "*`_"))
    return " ".join(text.split())


# --- The correction ---------------------------------------------------------


def build_correction(gate, agent, original, draft, failed):
    """Return the agent's own input again, with its draft and the rules it broke.

    The checker's notes are left out: only the pack's wording and the agent's own words
    go back, so the checker cannot steer an answer.
    """
    rules = "\n".join(
        f"- {result.rule.source}: {result.rule.text}\n"
        + (f"  Passage in your answer: {' '.join(result.quote.split())}" if result.quote
           else f"  {NOT_FOUND}")
        for result in failed
    )
    text = f"{original}\n\n" + _fill(gate.correction, {"DRAFT": draft, "RULES": rules})
    _expect_block(agent, text, "draft", draft)
    return text


def _fill(template, values):
    slots = re.findall(r"\{\{(\w+)\}\}", template)
    if sorted(slots) != sorted(values):
        raise InputError(f"The gate's text has unexpected slots: {slots}")
    # One pass, so a slot name inside an answer is never filled.
    return re.sub(r"\{\{(\w+)\}\}", lambda slot: values[slot[1]], template)


def _expect_block(agent, text, tag, content):
    if re.findall(rf"<{tag}>\n(.*?)\n</{tag}>", text, re.DOTALL) != [content]:
        raise InputError(f"{agent.id}: the input must hold exactly one {tag}, its own.")
