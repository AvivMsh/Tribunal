"""Checks the format of each agent's answer.

The checks never depend on which verdict a judge reached. Whether the facts are
accurate and the reasoning is sound is for the manual review.
"""

import re

from tribunal.inputs import OUR_TAGS

ADVOCATE_FIELDS = (
    "Position", "Argument", "Strongest point against you", "Doubt", "Closing",
)
JUDGE_FIELDS = (
    "Verdict", "Main principle", "Reasons", "Strongest objection", "Doubt",
)
VERDICTS = ("JUSTIFIED", "NOT JUSTIFIED")
CLOSING_LIMIT = 120

_HEADING = re.compile(r"^ {0,3}#{1,2}(?!#)[ \t]*(.*)$", re.MULTILINE)
# "1. text", "**1.** text" or "### 1. text". Deeper indentation is a nested list.
_NUMBER = re.compile(r"^ {0,2}(?:#{3,6} +)?(?:\*\*)?(\d{1,2})\.(?=[\s*])", re.MULTILINE)
_FACT = re.compile(r"\bF[0-8]\b")
_SERIES_FACT = re.compile(r"\bSeries fact\b")
_LABEL = re.compile(r"\b[FQE]\d+\b")
_REAL_LABEL = re.compile(r"F[0-8]|Q[1-6]|E[1-7]")
# A sentence end followed by a new sentence, or a new paragraph or list item.
_SECOND_SENTENCE = re.compile(
    r"""[.!?…]["'”’*_`)\]]*\s+(?![a-z])\S|\n\s*\n|\n\s*(?:[-*+]|\d+\.)\s"""
)


class FormatError(Exception):
    """An answer does not follow its required format."""

    def __init__(self, problems):
        super().__init__("; ".join(problems))
        self.problems = problems


def check_advocate(answer):
    """Return an advocate's five fields, or raise FormatError (G3)."""
    fields = _split(answer, ADVOCATE_FIELDS)
    problems = _false_labels(answer)
    if _SECOND_SENTENCE.search(fields["Position"]):
        problems.append("Position must be one sentence")
    points = _numbered(fields["Argument"])
    if [number for number, _ in points] != [1, 2, 3]:
        problems.append("Argument must have exactly three points, numbered 1 to 3")
    for number, text in points:
        if not _FACT.search(text):
            problems.append(f"point {number} cites no charge sheet fact (F0 to F8)")
    words = _count_words(fields["Closing"])
    if words > CLOSING_LIMIT:
        problems.append(f"Closing has {words} words; the limit is {CLOSING_LIMIT}")
    if OUR_TAGS.search(answer):
        problems.append("the answer contains our input tags")
    if problems:
        raise FormatError(problems)
    return fields


def check_judge(answer):
    """Return a judge's five fields, or raise FormatError (G4)."""
    fields = _split(answer, JUDGE_FIELDS)
    problems = _false_labels(answer)
    fields["Verdict"] = _without_bold(fields["Verdict"])
    if fields["Verdict"] not in VERDICTS:
        problems.append("Verdict must be exactly JUSTIFIED or NOT JUSTIFIED")
    reasons = _numbered(fields["Reasons"])
    numbers = [number for number, _ in reasons]
    if len(numbers) < 2 or numbers != list(range(1, len(numbers) + 1)):
        problems.append("Reasons must have at least two reasons, numbered from 1")
    for number, text in reasons:
        if not (_FACT.search(text) or _SERIES_FACT.search(text)):
            problems.append(f"reason {number} cites no fact (F0 to F8 or a Series fact)")
    if OUR_TAGS.search(answer):
        problems.append("the answer contains our input tags")
    if problems:
        raise FormatError(problems)
    return fields


def _split(answer, names):
    """Split an answer into its fields. They must be complete and in order."""
    answer = answer.replace("\r\n", "\n").strip()
    before, *parts = _HEADING.split(answer)
    if before.strip():
        raise FormatError(["there is text before the first field"])
    found = [_without_bold(heading).rstrip(":").casefold() for heading in parts[::2]]
    if found != [name.casefold() for name in names]:
        raise FormatError(["the headings must be exactly: " + ", ".join(names)])
    fields = {name: text.strip() for name, text in zip(names, parts[1::2])}
    empty = [name for name, text in fields.items() if not text]
    if empty:
        raise FormatError([f"{name} is empty" for name in empty])
    return fields


def _false_labels(answer):
    """Return a problem if the answer cites a fact, question or rule that does not exist."""
    false = sorted({l for l in _LABEL.findall(answer) if not _REAL_LABEL.fullmatch(l)})
    return ["these labels do not exist: " + ", ".join(false)] if false else []


def _numbered(text):
    """Return the numbered items as (number, text) pairs."""
    _, *parts = _NUMBER.split(text)
    return [(int(number), item) for number, item in zip(parts[::2], parts[1::2])]


def _count_words(text):
    # A dash between two words separates them; a hyphen does not.
    return sum(any(c.isalnum() for c in word) for word in re.split(r"[\s–—]+", text))


def _without_bold(text):
    text = text.strip()
    bold = re.fullmatch(r"\*\*([^*]+)\*\*(:?)", text)
    return (bold[1] + bold[2]).strip() if bold else text
