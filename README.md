# Tribunal

Seven AI agents examine one hard decision from a well-known story and return
three separate, reasoned verdicts. The verdicts are never combined.

**Status:** the application works locally with simulated answers. No run with real
models has been made yet.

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
3. The run produces two files:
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
made-up answers. Open http://127.0.0.1:8001 and use the access code `simulated`:

```
.venv/Scripts/python -m tests.simulate
```

**Tests**, offline and free: `.venv/Scripts/python -m unittest`

**Real runs** cost money and need an [OpenRouter](https://openrouter.ai) key with a
low spending cap. In PowerShell 7, set the key and an access code of your choice for
this window only, start the application, and open http://127.0.0.1:8000:

```
$env:OPENROUTER_API_KEY = Read-Host -MaskInput "OpenRouter key"
$env:TRIBUNAL_ACCESS_CODE = Read-Host -MaskInput "Access code"
.venv/Scripts/python -m tribunal
```

Never write the key in a file of this project. Model configurations are in `config/`.

## Model progression
The project moves from one model for all roles toward several distinct models,
reached through OpenRouter. Each stage records its configuration, results and
cost so that stages can be compared. The plan is one model, then two, then four.

| Stage | Model configuration | Run files | Actual cost | What changed |
|---|---|---|---|---|
| Not started | | | | |

## Verification
To be written with the gates: what each one checks and how to run it.

## Limitations
- The verdicts are model outputs in a fictional exercise, not legal or
  philosophical authority.

## Sources
- Case asset pack: supplied by the course, not published here
- Course: Agentic Software Engineering, Mikael Gorsky
