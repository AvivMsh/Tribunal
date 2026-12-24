# Tribunal

Seven AI agents examine one hard decision from a well-known story and return
three separate, reasoned verdicts. The verdicts are never combined.

**Status:** specification approved. Nothing is implemented yet.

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

## How a run works
1. Each advocate runs separately on the same charge sheet.
2. Each judge runs separately on the charge sheet, all four arguments and the
   verdict format. No judge sees another judge's ruling.
3. The run produces two files:
   - **Protocol:** the three reasoned verdicts, side by side and never combined
   - **Budget:** the run's actual token use and cost, by model and role

## Charge sheet specification
The case comes from the asset pack in `Materials/`. The project expresses it as
a specification, [SPECIFICATION.md](SPECIFICATION.md), covering:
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

## Setup and usage
To be written once the technology is approved and a run works.

## Model progression
The project moves from one model for all roles toward several distinct models,
reached through OpenRouter. Each stage records its configuration, results and
cost so that stages can be compared.

| Stage | Model configuration | Run files | Actual cost | What changed |
|---|---|---|---|---|
| Not started | | | | |

## Verification
To be written with the gates: what each one checks and how to run it.

## Limitations
- The verdicts are model outputs in a fictional exercise, not legal or
  philosophical authority.

## Sources
- Case asset pack: `Materials/`
- Course: Agentic Software Engineering, Mikael Gorsky
