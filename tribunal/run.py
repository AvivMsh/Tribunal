"""Runs the seven agents in order, with retries, and keeps every attempt."""

import time
from dataclasses import dataclass, field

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

ATTEMPTS = 3
WAITS = (5, 20)  # seconds before the second and third attempt

COMPLETE = "COMPLETE"
INCOMPLETE = "INCOMPLETE"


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
    models: dict  # agent id -> requested model
    prompt_versions: dict  # agent id -> version
    status: str = INCOMPLETE
    answers: dict = field(default_factory=dict)  # agent id -> Answer
    problems: dict = field(default_factory=dict)  # agent id -> why it has no answer
    calls: list = field(default_factory=list)


class _StopRun(Exception):
    pass


def run_tribunal(client, models, sleep=time.sleep):
    """Run all seven agents. `models` maps each agent's id to its model.

    The returned Run is COMPLETE only if every agent gave a valid answer.
    """
    agents = ADVOCATES + JUDGES
    if set(models) != {agent.id for agent in agents} or not all(models.values()):
        raise ValueError("The configuration must name one model for each of the seven agents.")
    # Everything is loaded and checked before the first paid call.
    sheet = load_charge_sheet()
    prompts = {agent.id: load_prompt(agent) for agent in agents}
    run = Run(dict(models), {id: prompt.version for id, prompt in prompts.items()})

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
    return run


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
            return
        if reply.failure not in (None, RETRY):
            break
        # A badly formatted answer needs no pause; a struggling service does.
        if reply.failure == RETRY and attempt < ATTEMPTS:
            sleep(WAITS[attempt - 1])

    run.problems[agent.id] = f"failed after {attempt} of {ATTEMPTS} attempts: {outcome} ({detail})"
    if reply.failure == STOP_RUN:
        raise _StopRun(f"OpenRouter rejected the request ({detail})")
