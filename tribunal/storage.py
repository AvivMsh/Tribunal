"""Writes and reads the two files of a run: protocol.md and budget.json.

The files are the only record of a run. After every save they are read back and
compared with the run (G5, G6). Model text appears only inside quotes and table
cells, so it can never add a section to the protocol.
"""

import json
import os
import re
import threading
import time
from decimal import Decimal

from tribunal.checks import ADVOCATE_FIELDS, JUDGE_FIELDS, VERDICTS
from tribunal.compliance import FAIL, PASS
from tribunal.inputs import ADVOCATES, CASE_ID, JUDGES, ROOT

RUNS = ROOT / "runs"
FILES = ("budget.json", "protocol.md")
COMPLETE = "COMPLETE"
INCOMPLETE = "INCOMPLETE"

RECORD = ("Run ID", "Case", "Status", "Configuration", "Started (UTC)", "Finished (UTC)",
          "Question")
AGENT_COLUMNS = ("Agent", "Role", "Requested model", "Answering model", "Prompt version",
                 "Result")
REJECTED_COLUMNS = ("Agent", "Attempt", "Why it was rejected", "Rejected text, not used")
CHECKER_FIELDS = ("Requested model", "Answering model", "Instructions version",
                  "Correction request version")
CHECK_COLUMNS = ("Agent", "Attempt", "Rule", "Requirement", "Result", "Passage",
                 "Checker's note")
CHECKS_NOTE = (
    "A checker model compared every answer with the case pack's rules for its author. It is "
    "a gate, not a member of the panel. It reports broken rules only, has no view on the "
    "verdict and can be wrong. Each agent corrected its own answer."
)
RULINGS_NOTE = "Each judge ruled separately. The rulings are never combined."
REJECTED_NOTE = (
    "These answers failed a check or were cut off, and are kept only for review. They are "
    "not arguments or rulings of this Tribunal. Any verdict inside them does not count."
)
NO_ARGUMENT = "No valid argument."
NO_RULING = "No valid ruling."
NOT_FINISHED = "not finished"
VALID = "valid answer"
PENDING = "no result yet"

FIGURES = ("prompt_tokens", "completion_tokens", "total_tokens", "cost_usd")

_lock = threading.Lock()  # a reader never meets a half-written file


class StorageError(Exception):
    """A run's files are not exactly what they must be."""


def save(run):
    """Write both files, then check them against the run."""
    contents = {
        "protocol.md": render_protocol(protocol_data(run)),
        "budget.json": json.dumps(budget_data(run), indent=2, ensure_ascii=False) + "\n",
    }
    with _lock:
        for name, text in contents.items():
            _replace(run.folder / name, text)
    verify(run)


def verify(run):
    """Stop unless the folder holds exactly this run (G5, G6)."""
    protocol, budget = read_run(run.folder)
    if protocol != protocol_data(run):
        raise StorageError("The protocol does not match the run.")
    if budget["calls"] != [_call_entry(n, call) for n, call in enumerate(run.calls, 1)]:
        raise StorageError("The budget does not match the calls that were made.")
    if any(budget[key] != protocol["record"][label] for key, label in _BUDGET_RECORD.items()):
        raise StorageError("The budget and the protocol describe different runs.")


def read_run(folder):
    """Return a run's protocol and budget as data, or raise StorageError."""
    protocol, budget = _read_files(folder)
    return read_protocol(protocol), read_budget(budget)


def _read_files(folder):
    with _lock:
        found = sorted(path.name for path in folder.iterdir())
        if found != sorted(FILES):
            raise StorageError(f"A run must have exactly two files, not {found}.")
        return (
            (folder / "protocol.md").read_text(encoding="utf-8"),
            (folder / "budget.json").read_text(encoding="utf-8"),
        )


def read_file(folder, name):
    """Return one file unchanged, for a download."""
    with _lock:
        return (folder / name).read_bytes()


def _replace(path, text):
    # The temporary file stays outside the run's folder, which holds two files only.
    temporary = path.parent.parent / f".{path.parent.name}-{path.name}.tmp"
    temporary.write_text(text, encoding="utf-8", newline="\n")
    for attempt in range(10):
        try:
            os.replace(temporary, path)
            return
        except PermissionError:  # on Windows, another program may be reading it
            if attempt == 9:
                raise
            time.sleep(0.1)


# --- Protocol ---------------------------------------------------------------


def protocol_data(run):
    """Return everything the protocol shows."""
    agents = []
    for agent in ADVOCATES + JUDGES:
        models = [c.reply.model for c in run.calls if c.agent == agent and not c.checking]
        result = VALID if agent.id in run.answers else run.problems.get(agent.id, PENDING)
        agents.append(dict(zip(AGENT_COLUMNS, (
            agent.name, agent.role, run.models[agent.id],
            (models[-1] if models else None) or "not reported",
            run.prompt_versions[agent.id], result.strip(),
        ))))

    def fields(agent):
        return dict(run.answers[agent.id].fields) if agent.id in run.answers else None

    return {
        "record": dict(zip(RECORD, (
            run.id, CASE_ID, run.status, run.configuration, run.started,
            run.finished or NOT_FINISHED, run.question,
        ))),
        "agents": agents,
        "arguments": {agent.name: fields(agent) for agent in ADVOCATES},
        "rulings": {agent.name: fields(agent) for agent in JUDGES},
        "rejected": [
            dict(zip(REJECTED_COLUMNS, (
                call.agent.name, str(call.attempt), f"{call.outcome}: {call.detail}".strip(),
                call.reply.text.strip(),
            )))
            for call in run.calls
            if call.outcome != "answered" and call.reply.text.strip() and not call.checking
        ],
        "checks": _checks_data(run),
    }


def _checks_data(run):
    models = [call.reply.model for call in run.calls if call.checking]
    return {
        "checker": dict(zip(CHECKER_FIELDS, (
            run.checker, (models[-1] if models else None) or "not reported",
            run.gate.version, run.gate.correction_version,
        ))),
        "results": [
            dict(zip(CHECK_COLUMNS, (
                check.agent.name, str(check.attempt), r.rule.id,
                f"{r.rule.source}: {r.rule.text}", PASS if r.passed else FAIL, r.quote, r.note,
            )))
            for check in run.checks for r in check.results
        ],
    }


def render_protocol(data):
    parts = [
        "# Tribunal protocol",
        "## Run", _table(("Field", "Record"), data["record"].items()),
        "## Agents", _table(AGENT_COLUMNS, (row.values() for row in data["agents"])),
        "## Arguments",
    ]
    for agent in ADVOCATES:
        parts.append(f"### {agent.name}, {agent.side}")
        argument = data["arguments"][agent.name]
        if argument is None:
            parts.append(NO_ARGUMENT)
        else:
            for field in ADVOCATE_FIELDS:
                parts += [f"#### {field}", _quote(argument[field])]

    rulings = [data["rulings"][judge.name] for judge in JUDGES]
    parts += ["## Rulings", RULINGS_NOTE, _table(_RULING_COLUMNS, (
        [field] + [ruling[field] if ruling else NO_RULING for ruling in rulings]
        for field in JUDGE_FIELDS
    ))]
    if data["rejected"]:
        parts += [_REJECTED_HEADING, REJECTED_NOTE,
                  _table(REJECTED_COLUMNS, (row.values() for row in data["rejected"]))]
    checks = data["checks"]
    if checks:  # runs made before this gate existed have none
        parts += [_CHECKS_HEADING, CHECKS_NOTE,
                  _table(("Checker", "Record"), checks["checker"].items()),
                  "### Results", _table(CHECK_COLUMNS, (r.values() for r in checks["results"]))]
    return "\n\n".join(parts) + "\n"


def read_protocol(text):
    """Read a protocol back. Anything outside its defined sections is an error."""
    # Our own lines are the only ones that can start with "#".
    before, *pieces = re.split(r"^(#+ .*)$", text, flags=re.MULTILINE)
    sections = [(head, body.strip("\n")) for head, body in zip(pieces[::2], pieces[1::2])]
    if before:
        raise StorageError("The protocol has text before its title.")

    def take(heading, optional=False):
        if sections and sections[0][0] == heading:
            return sections.pop(0)[1]
        if optional:
            return None
        found = sections[0][0] if sections else "the end"
        raise StorageError(f"The protocol must have {heading!r} here, not {found!r}.")

    _expect(take("# Tribunal protocol"), "")
    rows = _read_table(take("## Run"), ("Field", "Record"))
    record = {row["Field"]: row["Record"] for row in rows}
    if tuple(row["Field"] for row in rows) != RECORD or \
            record["Status"] not in (COMPLETE, INCOMPLETE):
        raise StorageError("The protocol's run record is not valid.")
    agents = _read_table(take("## Agents"), AGENT_COLUMNS)
    if [(a["Agent"], a["Role"]) for a in agents] != [(a.name, a.role) for a in ADVOCATES + JUDGES]:
        raise StorageError("The protocol must list exactly the seven agents.")

    _expect(take("## Arguments"), "")
    arguments = {}
    for agent in ADVOCATES:
        body = take(f"### {agent.name}, {agent.side}")
        if body == NO_ARGUMENT:
            arguments[agent.name] = None
        else:
            _expect(body, "")
            arguments[agent.name] = {f: _read_quote(take(f"#### {f}")) for f in ADVOCATE_FIELDS}

    note, _, table = take("## Rulings").partition("\n\n")
    _expect(note, RULINGS_NOTE)
    rulings = _read_rulings(_read_table(table, _RULING_COLUMNS))

    rejected = []
    if (body := take(_REJECTED_HEADING, optional=True)) is not None:
        note, _, table = body.partition("\n\n")
        _expect(note, REJECTED_NOTE)
        rejected = _read_table(table, REJECTED_COLUMNS)
    checks = None
    if (body := take(_CHECKS_HEADING, optional=True)) is not None:
        note, _, table = body.partition("\n\n")
        _expect(note, CHECKS_NOTE)
        rows = _read_table(table, ("Checker", "Record"))
        if tuple(row["Checker"] for row in rows) != CHECKER_FIELDS:
            raise StorageError("The protocol's record of the checker is not valid.")
        checks = {"checker": {row["Checker"]: row["Record"] for row in rows},
                  "results": _read_table(take("### Results"), CHECK_COLUMNS)}
    if sections:
        raise StorageError(f"The protocol has an undefined section: {sections[0][0]!r}.")

    answered = {**arguments, **rulings}
    for row in agents:
        if (row["Result"] == VALID) != (answered[row["Agent"]] is not None):
            raise StorageError(f"The protocol contradicts itself about {row['Agent']}.")
        if checks and answered[row["Agent"]]:
            _expect_passed(row["Agent"], checks["results"])
    if record["Status"] == COMPLETE and not all(answered.values()):
        raise StorageError("The protocol is marked COMPLETE but an answer is missing.")
    return {"record": record, "agents": agents, "arguments": arguments,
            "rulings": rulings, "rejected": rejected, "checks": checks}


def _expect_passed(name, results):
    """Stop unless the last check of an accepted answer found no broken rule (G10)."""
    own = [row for row in results if row["Agent"] == name]
    last = [row["Result"] for row in own if row["Attempt"] == own[-1]["Attempt"]]
    if not last or set(last) != {PASS}:
        raise StorageError(f"The answer of {name} was accepted without passing its check.")


_REJECTED_HEADING = "## Rejected answers (not valid, not used)"
_CHECKS_HEADING = "## Compliance checks"
_RULING_COLUMNS = ("Field",) + tuple(
    f"{judge.name}: {judge.role.removeprefix('Judge, ')}" for judge in JUDGES
)


def _read_rulings(rows):
    if tuple(row["Field"] for row in rows) != JUDGE_FIELDS:
        raise StorageError("The rulings must have exactly the judges' five fields.")
    rulings = {}
    for judge, column in zip(JUDGES, _RULING_COLUMNS[1:]):
        ruling = {row["Field"]: row[column] for row in rows}
        if set(ruling.values()) == {NO_RULING}:
            rulings[judge.name] = None
        elif ruling["Verdict"] in VERDICTS and all(ruling.values()):
            rulings[judge.name] = ruling
        else:
            raise StorageError(f"The ruling of {judge.name} is not valid.")
    return rulings


def _expect(found, expected):
    if found != expected:
        raise StorageError(f"The protocol has unexpected text: {found[:60]!r}")


def _escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;")


def _unescape(text):
    return text.replace("&lt;", "<").replace("&amp;", "&")


def _quote(text):
    return "\n".join(f"> {line}" if line else ">" for line in _escape(text).split("\n"))


def _read_quote(body):
    lines = body.split("\n")
    if not all(line == ">" or line.startswith("> ") for line in lines):
        raise StorageError("The protocol has unexpected text next to an argument.")
    return _unescape("\n".join(line[2:] for line in lines))


def _table(columns, rows):
    def line(cells):
        cells = (_escape(cell).replace("|", "&#124;").replace("\n", "<br>") for cell in cells)
        return "| " + " | ".join(cells) + " |"

    return "\n".join([line(columns), "|" + "---|" * len(columns), *map(line, rows)])


def _read_table(body, columns):
    lines = body.split("\n")
    if lines[:2] != _table(columns, []).split("\n"):
        raise StorageError(f"The protocol must have a table here with the columns {columns}.")
    rows = []
    for line in lines[2:]:
        cells = line.split("|")
        if len(cells) != len(columns) + 2 or cells[0] or cells[-1]:
            raise StorageError(f"The protocol has an invalid table row: {line[:60]!r}")
        cells = (_unescape(c[1:-1].replace("<br>", "\n").replace("&#124;", "|")) for c in cells[1:-1])
        rows.append(dict(zip(columns, cells)))
    return rows


# --- Budget -----------------------------------------------------------------

_BUDGET_RECORD = {"run_id": "Run ID", "case": "Case", "status": "Status",
                  "configuration": "Configuration"}
_CALL_KEYS = ("number", "agent", "role", "attempt", "requested_model", "answering_model",
              "generation_id", "outcome", "detail", "latency_seconds", *FIGURES)
_GROUPS = {"by_role": "role", "by_agent": "agent", "by_model": "requested_model"}


def budget_data(run):
    """Return the budget: every call once, as reported, and the totals."""
    calls = [_call_entry(number, call) for number, call in enumerate(run.calls, 1)]
    return {
        "run_id": run.id, "case": CASE_ID, "status": run.status,
        "configuration": run.configuration, "calls": calls, "totals": _totals(calls),
    }


def read_budget(text):
    """Read a budget back and check that its totals follow from its calls."""
    try:
        data = json.loads(text)
        valid = set(data) == {*_BUDGET_RECORD, "calls", "totals"} and all(
            set(call) == set(_CALL_KEYS) and call["number"] == number
            for number, call in enumerate(data["calls"], 1)
        ) and data["totals"] == _totals(data["calls"])
    except (ValueError, TypeError, ArithmeticError) as error:
        raise StorageError("The budget cannot be read.") from error
    if not valid:
        raise StorageError("The budget's contents or totals are not valid.")
    return data


def _call_entry(number, call):
    reply, usage = call.reply, call.reply.usage
    name, role = call.agent.name, "judge" if call.agent.is_judge else "advocate"
    if call.checking:  # so that the panel's own use and cost stay separate
        name, role = f"Compliance check of {name}", "compliance check"
    return dict(zip(_CALL_KEYS, (
        number, name, role,
        call.attempt, call.requested_model, reply.model, reply.generation_id,
        call.outcome, call.detail, reply.latency,
        usage.prompt_tokens, usage.completion_tokens, usage.total_tokens,
        # Text keeps the exact amount; a JSON number could be rounded.
        None if usage.cost is None else format(usage.cost, "f"),
    )))


def _totals(calls):
    totals = {"run": _sum(calls)}
    for name, key in _GROUPS.items():
        groups = {}
        for call in calls:
            groups.setdefault(call[key], []).append(call)
        totals[name] = {group: _sum(members) for group, members in groups.items()}
    return totals


def _sum(calls):
    """Add up reported figures only, and count the calls that reported none."""
    result = {"calls": len(calls)}
    missing = {}
    for figure in FIGURES:
        reported = [call[figure] for call in calls if call[figure] is not None]
        missing[figure] = len(calls) - len(reported)
        if calls and not reported:
            result[figure] = None  # unknown, which is not the same as zero
        elif figure == "cost_usd":
            result[figure] = format(sum(map(Decimal, reported), Decimal(0)), "f")
        else:
            result[figure] = sum(reported)
    result["calls_not_reporting"] = missing
    return result
