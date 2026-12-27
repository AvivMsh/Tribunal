# Known limitations

The application works, and all three stages, with one, two and four models, have complete
real runs. The software met every requirement in those runs. The models did not follow
every content rule of the case.

- **Models do not follow every rule.** The prompts state all the case's rules, and code
  enforces the format, but not the meaning. In the final run the audit found, among others:
  - Judge C did not share blame among all the people its profile names, stated some guesses
    as fact and used one remark about events after the killing.
  - Judge A tested a wider rule than the one it stated, and credited an argument to the
    wrong advocates.
  - Judge B's rule asks more than its own test of the alternatives shows.
  - Daenerys claimed that Jon saw something he did not. No judge relied on it.

  The full list, X1 to X10, is in [reviews.md](reviews.md), with those of earlier runs.
- **The live test run shows the same limits.** In run `20261227-091059-d4b8`, Judge C based one of its main
  reasons on what happened after the killing, which the case forbids. This is a fault of high
  severity. The run tested the website and is not the graded one. All its findings, L1 to L9,
  are in [reviews.md](reviews.md).
- Only the documented stage runs and the live test run were checked for meaning. Runs with other models, including free ones,
  pass the same automated gates or are marked INCOMPLETE, but nobody has checked their meaning.
- The audits were done by a coding agent and confirmed by the project's author. They can
  miss faults too.
- The same configuration can give different answers, and different verdicts, each time.
- The verdicts are model outputs in a fictional exercise, not legal or
  philosophical authority.

## Findings by stage
| Stage | Run | Findings | High | Medium | Low |
|---|---|---|---|---|---|
| 1 | `20261226-094331-a8b9` | W1 to W14 | 3 | 8 | 3 |
| 2 | `20261226-102504-1561` | Y1 to Y6 | 0 | 1 | 5 |
| 3, first run | `20261226-144928-6456` | Z1 to Z9 | 0 | 4 | 5 |
| 3, final run (graded) | `20261226-180428-f5c1` | X1 to X10 | 0 | 5 | 5 |
| None, live site test | `20261227-091059-d4b8` | L1 to L9 | 1 | 5 | 3 |

Stage 3 was closed under a rule set before its final run: no broken lecturer requirement or
automated gate, and no ruling that mainly relies on an invented or false fact. See
[SPECIFICATION.md](../SPECIFICATION.md), section 11.
