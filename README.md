# Tribunal

Seven AI agents examine one hard decision from a well-known story and return
three separate, reasoned verdicts. The verdicts are never combined.

**Status:** the application works, and all three stages, with one, two and four models, have
complete real runs. The software met every requirement in those runs. The models did not
follow every content rule of the case; see [Limitations](#limitations).

## Where to find what
| Course requirement | Where |
|---|---|
| Charge sheet written as a specification | [SPECIFICATION.md](SPECIFICATION.md); the sheet the agents receive is in [charge_sheet/](charge_sheet/trb-js-001.md) |
| Seven versioned agent prompts | [prompts/](#agent-prompts) |
| Protocol with three separate verdicts | [Final protocol](runs/20261226-180428-f5c1/protocol.md) |
| Budget of tokens and cost | [Final budget](runs/20261226-180428-f5c1/budget.json) |
| Progression from one model toward several | [Model progression](#model-progression) |
| Verification gates and their results | [Verification](#verification) and [reviews.md](reviews.md) |
| Context file for coding agents | [CLAUDE.md](CLAUDE.md) |

## The case
TRB-JS-001: was Jon Snow justified in killing Daenerys Targaryen on purpose,
judged by what he knew at that moment and could sensibly expect to happen next?
Based on the HBO series *Game of Thrones*.

## The panel
| Role | Agent | Side or principle |
|---|---|---|
| Advocate | Jon Snow | Defense |
| Advocate | Tyrion Lannister | Defense |
| Advocate | Daenerys Targaryen | Prosecution |
| Advocate | Grey Worm | Prosecution |
| Judge A | Duty and Right | Based on Kant |
| Judge B | Harm and Liberty | Based on Mill |
| Judge C | Power and Responsibility | Based on Arendt |

The judges apply principles drawn from these thinkers' books. They do not claim
to give the thinkers' own verdicts.

## Agent prompts
The seven prompts are in `prompts/`. Each keeps its profile's original wording
from the asset pack and states its version in the header.

| Agent | Prompt |
|---|---|
| Jon Snow | [jon-snow.md](prompts/jon-snow.md) |
| Tyrion Lannister | [tyrion-lannister.md](prompts/tyrion-lannister.md) |
| Daenerys Targaryen | [daenerys-targaryen.md](prompts/daenerys-targaryen.md) |
| Grey Worm | [grey-worm.md](prompts/grey-worm.md) |
| Judge A | [judge-a.md](prompts/judge-a.md) |
| Judge B | [judge-b.md](prompts/judge-b.md) |
| Judge C | [judge-c.md](prompts/judge-c.md) |

Advocate prompts have a slot for the charge sheet. Judge prompts have slots for
the charge sheet and the four arguments, and none for another judge's ruling.

## How a run works
1. Each advocate runs separately on the same charge sheet.
2. Each judge runs separately on the charge sheet, all four arguments and the
   verdict format. No judge sees another judge's ruling.
3. Code checks the format of every answer before it is accepted. A failed call or a badly
   formatted answer is tried again, at most three times in total.
4. The run produces two files:
   - **Protocol:** the three reasoned verdicts, side by side and never combined
   - **Budget:** the run's actual token use and cost, by model and role

## Charge sheet specification
The case comes from an asset pack supplied by the course, which is not published
here. The project expresses it as a specification, [SPECIFICATION.md](SPECIFICATION.md), covering:
- the goal and the reason for it
- testable success criteria
- architectural guidance
- how results are validated
- known pitfalls

It also states what the charge sheet supplies, what the agents must produce
from it, and how the result is checked.

## Evidence rules
- Facts come only from the charge sheet and the TV series, up to and including
  Season 8, Episode 6.
- Each advocate's three main points must be backed by charge sheet facts.
- Jon's decision is judged by what he could reasonably know at the time.
- Guesses are labeled as guesses.

## Architecture
- **Web page:** plain HTML, CSS and JavaScript. It starts runs and shows their
  status, the three rulings side by side, usage and cost, and saved runs.
- **Backend:** Python with Flask and Waitress. It runs the seven agents through
  OpenRouter, checks their answers and handles failures.
- **Storage:** one folder per run with `protocol.md` and `budget.json`. There is
  no database.

Details are in [SPECIFICATION.md](SPECIFICATION.md), section 8. The finished
application will also be available online during grading.

## Setup and usage
Needs Python 3.11 or later. On Linux and macOS, use `.venv/bin/python` instead of
`.venv/Scripts/python`.

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
```

**Try it without a key or any cost.** This runs the real page and server with
made-up answers. Open http://127.0.0.1:8001:

```
.venv/Scripts/python -m tests.simulate
```

**Tests**, offline and free: `.venv/Scripts/python -m unittest`

**Real runs** cost money and need an [OpenRouter](https://openrouter.ai) key with a
low spending cap. In PowerShell 7, set the key for this window only, start the
application, and open http://127.0.0.1:8000:

```
$env:OPENROUTER_API_KEY = Read-Host -MaskInput "OpenRouter key"
.venv/Scripts/python -m tribunal
```

The page needs no sign-in: anyone who can open it can start a run, one at a time.
Never write the key in a file of this project.

**Models.** Each file in `tribunal/config/` names one OpenRouter model for each agent and a length
limit. Any of the three stages can be run. The application is not tied to a provider: any
text model on OpenRouter that accepts a length limit can be used. Weaker models may fail the format checks; the run is
then shown as INCOMPLETE.

## Model progression
The project moves from one model for all roles toward several distinct models,
reached through OpenRouter. Each stage records its configuration, results and
cost so that stages can be compared. The plan is one model, then two, then four.

| Stage | Model configuration | Run files | Actual cost | What changed |
|---|---|---|---|---|
| 1 (first run) | One model for all seven agents: `anthropic/claude-haiku-5.5`, prompts 1.1 | [protocol](runs/20261225-173354-1df4/protocol.md), [budget](runs/20261225-173354-1df4/budget.json) | $0.0210494 | First real run. Its [review](reviews.md) led to prompts 1.2 and stricter format checks |
| 1 (incomplete run) | Same model, prompts 1.2 | [protocol](runs/20261226-091644-e0fd/protocol.md), [budget](runs/20261226-091644-e0fd/budget.json) | $0.0186495 | Grey Worm's answer reached the 8,000-token limit, so no judge ran. Led to prompts 1.3 and a limit of 16,000 |
| 1 (final run) | Same model, prompts 1.3 | [protocol](runs/20261226-094331-a8b9/protocol.md), [budget](runs/20261226-094331-a8b9/budget.json) | $0.0203817 | Complete, no cut-off. The software passed; the [review](reviews.md) found 14 faults in the answers (W1 to W14), which stay open |
| 2 | Two models: `openai/gpt-6.1-terra` for the advocates, `anthropic/claude-sonnet-5.6` for the judges, prompts 1.3 | [protocol](runs/20261226-102504-1561/protocol.md), [budget](runs/20261226-102504-1561/budget.json) | $0.256087 | Complete. The software passed; the [review](reviews.md) found 6 faults in the answers (Y1 to Y6), none of high severity, which stay open |
| 3 (first run, not approved) | Four models: `openai/gpt-6.1-terra` for the advocates, `google/gemini-4-hydrogen` for Judge A, `anthropic/claude-sonnet-5.6` for Judge B, `deepseek/deepseek-v4-pro-0813` for Judge C, prompts 1.3 | [protocol](runs/20261226-144928-6456/protocol.md), [budget](runs/20261226-144928-6456/budget.json) | $0.15213781 | Complete. The software passed; the [review](reviews.md) found 9 faults in the answers (Z1 to Z9), none of high severity. Led to prompts 1.4 and an automated compliance check |
| 3 (second run, incomplete) | Same models, prompts 1.4, with a checker model (`openai/gpt-6.2-sol`) and corrections | [protocol](runs/20261226-172636-6467/protocol.md), [budget](runs/20261226-172636-6467/budget.json) | $1.30400325 | Stopped at the API key's spending cap after 35 calls, with two rulings missing. 65% of the cost was the checker, so it was [removed](SPECIFICATION.md) from the application |
| 3 (final run) | Same four models as the first run, prompts 1.4, no checker | [protocol](runs/20261226-180428-f5c1/protocol.md), [budget](runs/20261226-180428-f5c1/budget.json) | $0.20084111 | Complete, no retries. The software passed; the [review](reviews.md) found 10 faults in the answers (X1 to X10), none of high severity, published as known limits |

More models did not by themselves give better answers. Stage 1 had faults of high severity;
stages 2 and 3 had none. Each configuration ran only once or a few times, so this is an
observation, not a measurement.

## Verification
Nine automated gates, G1 to G9, check the charge sheet, agent isolation, answer formats,
separate verdicts, budget, failure handling, repository and API. Most also run inside
the application on every run. Run all their tests, offline and free, with the command
above.

They check form, not meaning. Five manual gates, M1 to M5, cover evidence, profiles,
wording, model progression and the web page. A tenth, automated gate for meaning was tried
and removed; section 8.6 of the specification reports what it achieved and cost.
[SPECIFICATION.md](SPECIFICATION.md), section 7, defines every gate, and [reviews.md](reviews.md) records the results.

## Limitations
- **Models do not follow every rule.** The prompts state all the case's rules, and code
  enforces the format, but not the meaning. In the final run the audit found, among others:
  - Judge C did not share blame among all the people its profile names, stated some guesses
    as fact and used one remark about events after the killing.
  - Judge A tested a wider rule than the one it stated, and credited an argument to the
    wrong advocates.
  - Judge B's rule asks more than its own test of the alternatives shows.
  - Daenerys claimed that Jon saw something he did not. No judge relied on it.

  The full list, X1 to X10, is in [reviews.md](reviews.md), with those of earlier runs.
- The audits were done by a coding agent and confirmed by the project's author. They can
  miss faults too.
- The same configuration can give different answers, and different verdicts, each time.
- The verdicts are model outputs in a fictional exercise, not legal or
  philosophical authority.

## Sources
- Case asset pack: supplied by the course, not published here
- Course: Agentic Software Engineering, Mikael Gorsky
