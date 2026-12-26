"""Runs the seven agents in order, with retries, and saves after every call."""

import re
import secrets
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from tribunal import storage
from tribunal.checks import FormatError, check_advocate, check_judge
from tribunal.client import RETRY, STOP_RUN, Reply
from tribunal.inputs import (
    ADVOCATES,
    JUDGES,
    Agent,
    build_input,
    load_charge_sheet,
    load_prompt,
)
from tribunal.storage import COMPLETE, INCOMPLETE

ATTEMPTS = 3
WAITS = (5, 20)  # seconds before the second and third attempt


@dataclass(frozen=True)
class Call:
    """One attempt, for the budget."""

    agent: Agent
    attempt: int
    requested_model: str
    outcome: str  # "answered", "invalid format" or why the call failed
    detail: str
    reply: Reply


@dataclass(frozen=True)
class Answer:
    """An agent's checked answer."""

    text: str
    fields: dict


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
    status: str = INCOMPLETE  # until every agent has a valid answer
    finished: str | None = None
    answers: dict = field(default_factory=dict)  # agent id -> Answer
    problems: dict = field(default_factory=dict)  # agent id -> why it has no answer
    calls: list = field(default_factory=list)

    @property
    def prompt_versions(self):
        return {id: prompt.version for id, prompt in self.prompts.items()}


class _StopRun(Exception):
    pass


def start_run(models, configuration, runs_folder=storage.RUNS):
    """Check everything a run needs and create its folder and two files.

    `models` maps each agent's id to its model. No model is called yet.
    """
    agents = ADVOCATES + JUDGES
    if set(models) != {agent.id for agent in agents} or not all(models.values()):
        raise ValueError("The configuration must name one model for each of the seven agents.")
    sheet = load_charge_sheet()
    prompts = {agent.id: load_prompt(agent) for agent in agents}
    question = re.search(r"^\| Question \| (.+) \|$", sheet, re.MULTILINE)[1]
    now = datetime.now(timezone.utc)
    id = f"{now:%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"
    folder = Path(runs_folder) / id
    folder.mkdir(parents=True)
    run = Run(id, folder, configuration, question, _utc(now), sheet, prompts, dict(models))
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
            _ask(client, run, agent, inputs[agent.id], check_judge, sleep)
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


def _ask(client, run, agent, text, check, sleep):
    """Ask one agent, with the same input each time, and record every attempt."""
    model = run.models[agent.id]
    for attempt in range(1, ATTEMPTS + 1):
        reply = client.call(model, text)
        outcome, detail, answer = reply.outcome, reply.detail, None
        if reply.failure is None:
            try:
                answer = Answer(reply.text.strip(), check(reply.text))
            except FormatError as error:
                outcome, detail = "invalid format", str(error)
        run.calls.append(Call(agent, attempt, model, outcome, detail, reply))

        if answer:
            run.answers[agent.id] = answer
        storage.save(run)
        if answer:
            return
        if reply.failure not in (None, RETRY):
            break
        # A badly formatted answer needs no pause; a struggling service does.
        if reply.failure == RETRY and attempt < ATTEMPTS:
            sleep(WAITS[attempt - 1])

    run.problems[agent.id] = f"failed after {attempt} of {ATTEMPTS} attempts: {outcome} ({detail})"
    if reply.failure == STOP_RUN:
        raise _StopRun(f"OpenRouter rejected the request ({detail})")
