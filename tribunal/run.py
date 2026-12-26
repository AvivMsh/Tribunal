"""Runs the seven agents in order, has every answer checked, and saves after every call."""

import re
import secrets
import time
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path

from tribunal import storage
from tribunal.checks import FormatError, check_advocate, check_judge
from tribunal.client import RETRY, STOP_RUN, Reply
from tribunal.compliance import (
    Gate,
    build_check,
    build_correction,
    load_gate,
    load_rules,
    read_report,
)
from tribunal.inputs import (
    ADVOCATES,
    JUDGES,
    Agent,
    build_input,
    load_charge_sheet,
    load_prompt,
)
from tribunal.storage import COMPLETE, INCOMPLETE

ATTEMPTS = 3  # for one draft, or for one compliance check
DRAFTS = 4  # a first answer and at most three corrections
WAITS = (5, 20)  # seconds before the second and third attempt


@dataclass(frozen=True)
class Call:
    """One attempt, for the budget."""

    agent: Agent
    attempt: int
    requested_model: str
    outcome: str  # "answered", or why the call failed or its answer was rejected
    detail: str
    reply: Reply
    checking: bool = False  # a call to the checker, about this agent's answer


@dataclass(frozen=True)
class Answer:
    """An agent's checked answer."""

    text: str
    fields: dict


@dataclass(frozen=True)
class Check:
    """The checker's report on one answer."""

    agent: Agent
    attempt: int  # the attempt that gave the answer
    results: list


@dataclass
class Run:
    id: str
    folder: Path
    configuration: str
    question: str
    started: str
    sheet: str
    prompts: dict  # agent id -> Prompt
    models: dict  # agent id -> requested model
    checker: str  # the model that checks every answer
    gate: Gate
    rules: dict  # agent id -> list of Rule
    status: str = INCOMPLETE  # until every agent has a valid answer
    finished: str | None = None
    answers: dict = field(default_factory=dict)  # agent id -> Answer
    problems: dict = field(default_factory=dict)  # agent id -> why it has no answer
    calls: list = field(default_factory=list)
    checks: list = field(default_factory=list)

    @property
    def prompt_versions(self):
        return {id: prompt.version for id, prompt in self.prompts.items()}


class _StopRun(Exception):
    pass


def start_run(models, checker, configuration, runs_folder=storage.RUNS):
    """Check everything a run needs and create its folder and two files.

    `models` maps each agent's id to its model. `checker` is the model of the compliance
    gate; without one no answer could be accepted. No model is called yet.
    """
    agents = ADVOCATES + JUDGES
    if set(models) != {agent.id for agent in agents} or not all(models.values()):
        raise ValueError("The configuration must name one model for each of the seven agents.")
    if not checker:
        raise ValueError("The configuration must name a model for the compliance check.")
    sheet = load_charge_sheet()
    prompts = {agent.id: load_prompt(agent) for agent in agents}
    gate = load_gate()
    rules = {agent.id: load_rules(agent, prompts[agent.id], sheet) for agent in agents}
    question = re.search(r"^\| Question \| (.+) \|$", sheet, re.MULTILINE)[1]
    now = datetime.now(timezone.utc)
    id = f"{now:%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"
    folder = Path(runs_folder) / id
    folder.mkdir(parents=True)
    run = Run(id, folder, configuration, question, _utc(now), sheet, prompts, dict(models),
              checker, gate, rules)
    storage.save(run)
    return run


def run_agents(run, client, sleep=time.sleep):
    """Run the seven agents. The run is COMPLETE only if all answers are valid."""
    agents, prompts, sheet = ADVOCATES + JUDGES, run.prompts, run.sheet
    try:
        inputs = {a.id: build_input(a, prompts[a.id], sheet) for a in ADVOCATES}
        for agent in ADVOCATES:
            _ask(client, run, agent, inputs[agent.id], check_advocate, sleep)
            if agent.id not in run.answers:
                raise _StopRun(f"{agent.name} gave no valid argument")

        arguments = {a.id: run.answers[a.id].text for a in ADVOCATES}
        # All judge inputs are built before any ruling exists.
        inputs = {j.id: build_input(j, prompts[j.id], sheet, arguments) for j in JUDGES}
        for agent in JUDGES:
            _ask(client, run, agent, inputs[agent.id], check_judge, sleep, arguments)
    except _StopRun as stop:
        for agent in agents:
            if agent.id not in run.answers and agent.id not in run.problems:
                run.problems[agent.id] = f"not run: {stop}"

    if len(run.answers) == len(agents):
        run.status = COMPLETE
    run.finished = _utc(datetime.now(timezone.utc))
    try:
        storage.save(run)
    except storage.StorageError:
        run.status = INCOMPLETE  # files that fail their check are never COMPLETE
        storage.save(run)
        raise


def _utc(moment):
    return f"{moment:%Y-%m-%d %H:%M:%S}"


def _ask(client, run, agent, text, check, sleep, arguments=None):
    """Ask one agent until an answer passes every check, or its drafts run out.

    The checker only reports broken rules. The agent then corrects its own answer.
    """
    rules, original = run.rules[agent.id], text
    for _ in range(DRAFTS):
        answer, reply = _call(client, run, agent, run.models[agent.id], text,
                              lambda t: Answer(t.strip(), check(t)), sleep)
        if answer is None:
            return _give_up(run, reply)
        draft = len(run.calls) - 1

        request = build_check(run.gate, agent, rules, run.sheet, answer.text, arguments)
        results, reply = _call(client, run, agent, run.checker, request,
                               lambda t: read_report(t, rules, answer.text), sleep, checking=True)
        if results is None:
            _reject(run, draft, "not checked", "the compliance check failed")
            return _give_up(run, reply)

        run.checks.append(Check(agent, run.calls[draft].attempt, results))
        failed = [result for result in results if not result.passed]
        if not failed:
            run.answers[agent.id] = answer
            storage.save(run)
            return
        broken = ", ".join(result.rule.id for result in failed)
        _reject(run, draft, "broke rules", broken)
        text = build_correction(run.gate, agent, original, answer.text, failed)

    run.problems[agent.id] = f"{DRAFTS} drafts broke the case pack's rules, the last one: {broken}"


def _call(client, run, agent, model, text, read, sleep, checking=False):
    """Call a model, with the same input each time, until `read` accepts its answer.

    Every attempt is recorded and saved. Returns what `read` made of the answer, or None,
    and the last reply.
    """
    before = sum(c.agent == agent and c.checking == checking for c in run.calls)
    for attempt in range(1, ATTEMPTS + 1):
        reply = client.call(model, text)
        outcome, detail, value = reply.outcome, reply.detail, None
        if reply.failure is None:
            try:
                value = read(reply.text)
            except FormatError as error:
                outcome, detail = "invalid format", str(error)
        run.calls.append(Call(agent, before + attempt, model, outcome, detail, reply, checking))
        storage.save(run)
        if value is not None:
            return value, reply
        if reply.failure not in (None, RETRY):
            break
        # A badly formatted answer needs no pause; a struggling service does.
        if reply.failure == RETRY and attempt < ATTEMPTS:
            sleep(WAITS[attempt - 1])

    who = "the compliance check " if checking else ""
    run.problems[agent.id] = (
        f"{who}failed after {attempt} of {ATTEMPTS} attempts: {outcome} ({detail})"
    )
    return None, reply


def _reject(run, number, outcome, detail):
    run.calls[number] = replace(run.calls[number], outcome=outcome, detail=detail)
    storage.save(run)


def _give_up(run, reply):
    if reply.failure == STOP_RUN:
        raise _StopRun(f"OpenRouter rejected the request ({reply.detail})")
