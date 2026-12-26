"""Tests the compliance checker (G10) on saved answers whose faults are already known.

    python -m experiments.compliance_checker.try_checker STAGE           shows what would be sent; free
    python -m experiments.compliance_checker.try_checker STAGE --paid    calls the real checker and costs money

STAGE is 1, 2 or 3. Stages 2 and 3 are for adjusting the checker's instructions. Stage 1 is
the final test, so its results must not be used to adjust them.

The expected results are the answer key in docs/reviews.md. The rules, the checker's input and
the test of its report are those that the application used while it had this gate. The test
passes only if every answer was checked and no broken rule was missed. Each paid test is saved in results/.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from experiments.compliance_checker.compliance import build_check, load_gate, load_rules, read_report
from tribunal import storage
from tribunal.checks import FormatError, check_advocate, check_judge
from tribunal.client import RETRY, STOP_RUN, OpenRouterClient
from tribunal.inputs import ADVOCATES, JUDGES, ROOT, load_charge_sheet, load_prompt
from tribunal.run import ATTEMPTS, WAITS

REVIEWS = ROOT / "docs" / "reviews.md"
RESULTS = Path(__file__).resolve().parent / "results"
CHECKER = "openai/gpt-6.2-sol"
MAX_TOKENS = 16000
FINAL = 1
BROKEN, BORDERLINE = "Broken", "Borderline"


class TestError(Exception):
    """The test cannot be trusted or cannot start."""


@dataclass
class Case:
    """One saved answer, and what the key says about it."""

    agent: object
    rules: list
    answer: str
    request: str
    broken: dict  # rule id -> evidence
    borderline: dict
    results: list | None = None  # the checker's report; None if there is no acceptable one
    problem: str = "not checked yet"
    calls: list = field(default_factory=list)

    def failed(self):
        return {r.rule.id: r for r in self.results or [] if not r.passed}

    def missed(self):
        """Broken rules that the checker did not report. Without a report, all of them."""
        return {id: why for id, why in self.broken.items() if id not in self.failed()}

    def wrongly_rejected(self):
        known = self.broken.keys() | self.borderline.keys()
        return {id: r for id, r in self.failed().items() if id not in known}


# --- The answer key ---------------------------------------------------------


def read_key(stage, text):
    """Return the stage's run id and, for each agent's name, its key rows by result."""
    section = re.search(r"^## Answer key for the checker test\n(.*?)(?=^## )", text, re.M | re.S)
    part = section and re.search(
        rf"^### Stage {stage}, run `([\w-]+)`\n(.*?)(?=^### )", section[1], re.M | re.S)
    if not part:
        raise TestError(f"reviews.md has no answer key for stage {stage}.")
    lines = [line for line in part[2].split("\n") if line.strip()]
    if lines[:2] != ["| Agent | Result | Rules | Evidence |", "|---|---|---|---|"]:
        raise TestError(f"The answer key of stage {stage} has no valid table.")
    key = {}
    for line in lines[2:]:
        cells = re.fullmatch(r"\| ([^|]+) \| (Broken|Borderline) \| ([^|]+) \| ([^|]+) \|", line)
        if not cells:
            raise TestError(f"A row of the answer key cannot be read: {line}")
        name, result, ids, evidence = cells.groups()
        found = key.setdefault(name, {BROKEN: {}, BORDERLINE: {}})
        for id in [] if ids == "none" else ids.split(", "):
            if id in found[BROKEN] or id in found[BORDERLINE]:
                raise TestError(f"{name}: the answer key lists {id} twice.")
            found[result][id] = evidence
    return part[1], key


def load_cases(stage, reviews=None):
    """Return the run id and one case for each of the stage's seven answers. Calls no model."""
    text = REVIEWS.read_text(encoding="utf-8") if reviews is None else reviews
    run_id, key = read_key(stage, text)
    agents = ADVOCATES + JUDGES
    if set(key) != {agent.name for agent in agents}:
        raise TestError(f"The answer key of stage {stage} must cover exactly the seven agents.")
    protocol, _ = storage.read_run(storage.RUNS / run_id)
    saved = protocol["arguments"] | protocol["rulings"]
    answers = {agent.id: _rebuild(agent, saved[agent.name]) for agent in agents}
    arguments = {agent.id: answers[agent.id] for agent in ADVOCATES}
    sheet, gate, cases = load_charge_sheet(), load_gate(), []
    for agent in agents:
        rules = load_rules(agent, load_prompt(agent), sheet)
        expected = key[agent.name]
        unknown = {*expected[BROKEN], *expected[BORDERLINE]} - {rule.id for rule in rules}
        if unknown:
            raise TestError(f"{agent.name}: the answer key names unknown rules: {sorted(unknown)}")
        answer = answers[agent.id]
        request = build_check(gate, agent, rules, sheet, answer,
                              arguments if agent.is_judge else None)
        cases.append(Case(agent, rules, answer, request, expected[BROKEN], expected[BORDERLINE]))
    return run_id, cases


def _rebuild(agent, fields):
    """Return a saved answer as one text again. The protocol keeps its five fields."""
    if not fields:
        raise TestError(f"{agent.name} has no accepted answer in this run.")
    answer = "\n\n".join(f"## {name}\n{text}" for name, text in fields.items())
    if (check_judge if agent.is_judge else check_advocate)(answer) != fields:
        raise TestError(f"{agent.name}: the saved answer could not be rebuilt.")
    return answer


# --- The test ---------------------------------------------------------------


def run_test(cases, client, model, save, sleep=time.sleep):
    """Have every answer checked once, with the application's retries. Saves after each call."""
    for case in cases:
        for attempt in range(1, ATTEMPTS + 1):
            reply = client.call(model, case.request)
            outcome, detail = reply.outcome, reply.detail
            if reply.failure is None:
                try:
                    case.results = read_report(reply.text, case.rules, case.answer)
                except FormatError as error:
                    outcome, detail = "invalid format", str(error)
            case.problem = "" if case.results else f"{outcome}: {detail}"
            case.calls.append((outcome, detail, reply))
            save()
            if case.results or reply.failure not in (None, RETRY):
                break
            if reply.failure == RETRY and attempt < ATTEMPTS:
                sleep(WAITS[attempt - 1])
        if reply.failure == STOP_RUN:  # no key, no credit or the spending cap
            return


def passed(cases):
    return all(case.results and not case.missed() for case in cases)


def totals(cases):
    """Add up what OpenRouter reported. A figure it did not report is counted, not guessed."""
    usages = [reply.usage for case in cases for _, _, reply in case.calls]
    return {
        "calls": len(usages),
        "prompt_tokens": sum(u.prompt_tokens or 0 for u in usages),
        "completion_tokens": sum(u.completion_tokens or 0 for u in usages),
        "cost_usd": str(sum((u.cost or Decimal(0) for u in usages), Decimal(0))),
        "calls_without_full_usage": sum(
            None in (u.prompt_tokens, u.completion_tokens, u.cost) for u in usages),
    }


def summary(cases):
    """Return the result as lines of text."""
    lines = []
    for case in cases:
        failed, missed, wrong = case.failed(), case.missed(), case.wrongly_rejected()
        if not case.results:
            lines.append(f"{case.agent.name}: NOT CHECKED ({case.problem})")
            continue
        borderline = sum(id in failed for id in case.borderline)
        lines.append(
            f"{case.agent.name}: found {len(case.broken) - len(missed)} of {len(case.broken)} "
            f"broken rules, wrongly rejected {len(wrong)}, "
            f"rejected {borderline} of {len(case.borderline)} borderline rules")
        lines += [f"  MISSED {id}: {why}" for id, why in missed.items()]
        lines += [f"  WRONGLY REJECTED {id}: {r.note}" for id, r in wrong.items()]
    total = totals(cases)
    unknown = total["calls_without_full_usage"]
    lines.append(
        f"{total['calls']} calls, {total['prompt_tokens']} input and "
        f"{total['completion_tokens']} output tokens, ${total['cost_usd']}"
        + (f" (incomplete: {unknown} calls did not report everything)" if unknown else ""))
    lines.append("PASSED: no broken rule was missed" if passed(cases) else
                 "NOT PASSED: a broken rule was missed or an answer was not checked")
    return lines


def record(stage, run_id, model, started, earlier, cases):
    """Return everything worth keeping, ready for JSON."""
    gate, reviews = load_gate(), REVIEWS.read_text(encoding="utf-8")
    key = reviews.split("## Answer key for the checker test\n")[1].split("\n## ")[0]
    return {
        "stage": stage,
        "purpose": "final test" if stage == FINAL else "adjusting the instructions",
        "earlier_tests_of_this_stage": earlier,
        "run_id": run_id, "started": started, "checker": model,
        "checker_version": gate.version,
        "checker_sha256": hashlib.sha256(gate.checker.encode()).hexdigest(),
        "key_sha256": hashlib.sha256(key.encode()).hexdigest(),
        "passed": passed(cases),
        "totals": totals(cases),
        "answers": [{
            "agent": case.agent.name,
            "checked": bool(case.results), "problem": case.problem,
            "missed": case.missed(),
            "wrongly_rejected": sorted(case.wrongly_rejected()),
            "borderline_rejected": sorted(case.borderline.keys() & case.failed().keys()),
            "results": [{"rule": r.rule.id, "result": "PASS" if r.passed else "FAIL",
                         "quote": r.quote, "note": r.note} for r in case.results or []],
            "calls": [{
                "outcome": outcome, "detail": detail, "model": reply.model,
                "generation_id": reply.generation_id, "latency_seconds": reply.latency,
                "prompt_tokens": reply.usage.prompt_tokens,
                "completion_tokens": reply.usage.completion_tokens,
                "cost_usd": None if reply.usage.cost is None else str(reply.usage.cost),
                # An accepted report is above; a rejected one is kept as it came.
                "rejected_text": "" if outcome == "answered" else reply.text,
            } for outcome, detail, reply in case.calls],
        } for case in cases],
    }


def main(arguments=None, client=OpenRouterClient, folder=RESULTS, sleep=time.sleep):
    parser = argparse.ArgumentParser(prog="python -m experiments.compliance_checker.try_checker")
    parser.add_argument("stage", type=int, choices=(1, 2, 3))
    parser.add_argument("--paid", action="store_true", help="call the real checker")
    options = parser.parse_args(arguments)
    run_id, cases = load_cases(options.stage)
    earlier = sorted(path.name for path in folder.glob(f"stage-{options.stage}-*.json"))

    print(f"Stage {options.stage}, run {run_id}, checker {CHECKER}")
    if options.stage == FINAL:
        print("This is the final test: do not adjust the checker's instructions to its results.")
        if earlier:
            print(f"It has been run before: {', '.join(earlier)}")
    if not options.paid:
        for case in cases:
            print(f"{case.agent.name}: {len(case.rules)} rules, {len(case.broken)} broken, "
                  f"{len(case.borderline)} borderline, input of {len(case.request)} characters")
        print(f"Nothing was sent. With --paid: {len(cases)} calls, "
              f"at most {len(cases) * ATTEMPTS} if calls fail.")
        return 0

    try:
        caller = client(os.environ.get("OPENROUTER_API_KEY"), MAX_TOKENS)
    except ValueError as error:
        raise TestError(str(error)) from error
    now = datetime.now(timezone.utc)
    folder.mkdir(exist_ok=True)
    path = folder / f"stage-{options.stage}-{now:%Y%m%d-%H%M%S}.json"

    def save():
        data = record(options.stage, run_id, CHECKER, f"{now:%Y-%m-%d %H:%M:%S}",
                      earlier, cases)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8", newline="\n")

    path.touch(exist_ok=False)  # never replaces an earlier result
    save()
    run_test(cases, caller, CHECKER, save, sleep)
    print("\n".join(summary(cases)))
    print(f"Saved in {path}")
    return 0 if passed(cases) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except TestError as error:
        sys.exit(f"The test did not start: {error}")
