# Guide

How the Tribunal works and how to use it. The requirements and the full design are in
[SPECIFICATION.md](../SPECIFICATION.md).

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
| Jon Snow | [jon-snow.md](../prompts/jon-snow.md) |
| Tyrion Lannister | [tyrion-lannister.md](../prompts/tyrion-lannister.md) |
| Daenerys Targaryen | [daenerys-targaryen.md](../prompts/daenerys-targaryen.md) |
| Grey Worm | [grey-worm.md](../prompts/grey-worm.md) |
| Judge A | [judge-a.md](../prompts/judge-a.md) |
| Judge B | [judge-b.md](../prompts/judge-b.md) |
| Judge C | [judge-c.md](../prompts/judge-c.md) |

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
here. The project expresses it as a specification, [SPECIFICATION.md](../SPECIFICATION.md), covering:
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

Details are in [SPECIFICATION.md](../SPECIFICATION.md), section 8. The finished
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

**Real runs** need an [OpenRouter](https://openrouter.ai) key with a low spending cap.
Free models cost nothing; paid models are charged to that key. In PowerShell 7, set the
key for this window only, start the application, and open http://127.0.0.1:8000:

```
$env:OPENROUTER_API_KEY = Read-Host -MaskInput "OpenRouter key"
.venv/Scripts/python -m tribunal
```

The page needs no sign-in: anyone who can open it can start a run, one at a time.
Never write the key in a file of this project.

**Models.** The page offers every compatible text model on OpenRouter, free and paid, with
its price. Choose one for each agent, or one for all seven. The list comes from OpenRouter
and is refreshed every hour; `tribunal/config/models.toml` names the models selected
first, which are those of the final stage 3 run, and the length limit of an answer.

- Free models are often busy: two test runs with them stopped at the first agent because the
  providers were rate limited. Such a run is shown as INCOMPLETE.
- Weaker models may fail the format checks; the run is then shown as INCOMPLETE.
- OpenRouter limits free models to
  [50 requests a day](https://openrouter.ai/docs/api_reference/limits) for accounts that
  have bought less than about $10 of credit. A run needs at least seven.
- Some free providers may keep or use the text they receive. Only the case and the agents'
  arguments are sent.
- A few prices change with the time of day or for very long inputs. The page shows the
  standard price; the budget records the actual cost.

The models of the three documented stages are recorded in [stages/](stages/).

## Verification
Nine automated gates, G1 to G9, check the charge sheet, agent isolation, answer formats,
separate verdicts, budget, failure handling, repository and API. Most also run inside
the application on every run. Run all their tests, offline and free, with the command
above.

They check form, not meaning. Five manual gates, M1 to M5, cover evidence, profiles,
wording, model progression and the web page. A tenth, automated gate for meaning was tried
and removed; section 8.6 of the specification reports what it achieved and cost.
[SPECIFICATION.md](../SPECIFICATION.md), section 7, defines every gate, and
[reviews.md](reviews.md) records the results.

## Sources
- Case asset pack: supplied by the course, not published here
- Course: Agentic Software Engineering, Mikael Gorsky
