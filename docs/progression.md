# Model progression

The project moves from one model for all roles toward several distinct models,
reached through OpenRouter. Each stage records its configuration, results and
cost so that stages can be compared. The plan is one model, then two, then four.

The exact configurations are kept in [stage-1.toml](stages/stage-1.toml),
[stage-2.toml](stages/stage-2.toml) and [stage-3.toml](stages/stage-3.toml). The page now
lets a user choose any model for each agent, so each stage can be repeated by selecting its
models.

## Runs
| Stage | Model configuration | Run files | Actual cost | What changed |
|---|---|---|---|---|
| 1 (first run) | One model for all seven agents: `anthropic/claude-haiku-5.5`, prompts 1.1 | [protocol](../runs/20261225-173354-1df4/protocol.md), [budget](../runs/20261225-173354-1df4/budget.json) | $0.0210494 | First real run. Its [review](reviews.md) led to prompts 1.2 and stricter format checks |
| 1 (incomplete run) | Same model, prompts 1.2 | [protocol](../runs/20261226-091644-e0fd/protocol.md), [budget](../runs/20261226-091644-e0fd/budget.json) | $0.0186495 | Grey Worm's answer reached the 8,000-token limit, so no judge ran. Led to prompts 1.3 and a limit of 16,000 |
| 1 (final run) | Same model, prompts 1.3 | [protocol](../runs/20261226-094331-a8b9/protocol.md), [budget](../runs/20261226-094331-a8b9/budget.json) | $0.0203817 | Complete, no cut-off. The software passed; the [review](reviews.md) found 14 faults in the answers (W1 to W14), which stay open |
| 2 | Two models: `openai/gpt-6.1-terra` for the advocates, `anthropic/claude-sonnet-5.6` for the judges, prompts 1.3 | [protocol](../runs/20261226-102504-1561/protocol.md), [budget](../runs/20261226-102504-1561/budget.json) | $0.256087 | Complete. The software passed; the [review](reviews.md) found 6 faults in the answers (Y1 to Y6), none of high severity, which stay open |
| 3 (first run, not approved) | Four models: `openai/gpt-6.1-terra` for the advocates, `google/gemini-4-hydrogen` for Judge A, `anthropic/claude-sonnet-5.6` for Judge B, `deepseek/deepseek-v4-pro-0813` for Judge C, prompts 1.3 | [protocol](../runs/20261226-144928-6456/protocol.md), [budget](../runs/20261226-144928-6456/budget.json) | $0.15213781 | Complete. The software passed; the [review](reviews.md) found 9 faults in the answers (Z1 to Z9), none of high severity. Led to prompts 1.4 and an automated compliance check |
| 3 (second run, incomplete) | Same models, prompts 1.4, with a checker model (`openai/gpt-6.2-sol`) and corrections | [protocol](../runs/20261226-172636-6467/protocol.md), [budget](../runs/20261226-172636-6467/budget.json) | $1.30400325 | Stopped at the API key's spending cap after 35 calls, with two rulings missing. 65% of the cost was the checker, so it was [removed](../SPECIFICATION.md) from the application |
| 3 (final run) | Same four models as the first run, prompts 1.4, no checker | [protocol](../runs/20261226-180428-f5c1/protocol.md), [budget](../runs/20261226-180428-f5c1/budget.json) | $0.20084111 | Complete, no retries. The software passed; the [review](reviews.md) found 10 faults in the answers (X1 to X10), none of high severity, published as known limits |
| After stage 3 (free test 1, incomplete) | A different free model for each agent, chosen on the page, prompts 1.4. Only `google/gemma-4-26b-a4b-it:free` was called | [protocol](../runs/20261226-193618-646d/protocol.md), [budget](../runs/20261226-193618-646d/budget.json) | not reported | Stopped at the first agent: all three attempts returned "429: Provider returned error" |
| After stage 3 (free test 2, incomplete) | Another set of seven free models, prompts 1.4. Only `z-ai/glm-5.3:free` was called | [protocol](../runs/20261226-193909-64be/protocol.md), [budget](../runs/20261226-193909-64be/budget.json) | not reported | The same error. The page therefore starts with the models of the final stage 3 run |
| After stage 3 (final local run) | The default models of the page, which are the four models of stage 3, prompts 1.4 | [protocol](../runs/20261226-195457-0410/protocol.md), [budget](../runs/20261226-195457-0410/budget.json) | $0.1932023 | Complete, no retries. Confirms that the version with model selection works before deployment. Its answers passed the automated gates but were not audited for meaning |
| After stage 3 (live run) | The same default models, prompts 1.4, on the public website | [protocol](../runs/20261227-091059-d4b8/protocol.md), [budget](../runs/20261227-091059-d4b8/budget.json) | $0.1750147 | Complete, no retries. Shows that the live site works. It closes no stage. Its answers have content faults, one of them serious: L1 to L9 in [reviews.md](reviews.md) |

The two free tests are not a progression stage. They produced no answers, so there was
nothing to audit. The message points to busy providers rather than an account limit, but the
saved files do not prove it.

More models did not by themselves give better answers. Stage 1 had faults of high severity;
stages 2 and 3 had none. Each configuration ran only once or a few times, so this is an
observation, not a measurement.

## Figures
All eleven real runs, in order. The figures come from each run's `budget.json`.

| Run | Stage | Prompts | Status | Calls | Tokens in | Tokens out | Cost | Duration |
|---|---|---|---|---|---|---|---|---|
| `20261225-173354-1df4` | 1 | 1.1 | COMPLETE | 9 | 51,774 | 31,744 | $0.0210494 | 177 s |
| `20261226-091644-e0fd` | 1 | 1.2 | INCOMPLETE | 6 | 24,545 | 32,390 | $0.0186495 | 161 s |
| `20261226-094331-a8b9` | 1 | 1.3 | COMPLETE | 9 | 51,192 | 30,525 | $0.0203817 | 168 s |
| `20261226-102504-1561` | 2 | 1.3 | COMPLETE | 8 | 42,602 | 19,883 | $0.256087 | 185 s |
| `20261226-144928-6456` | 3 | 1.3 | COMPLETE | 7 | 29,372 | 15,565 | $0.15213781 | 147 s |
| `20261226-172636-6467` | 3, with checker | 1.4 | INCOMPLETE | 35 | 165,654 | 114,778 | $1.30400325 | 1,171 s |
| `20261226-180428-f5c1` | 3 | 1.4 | COMPLETE | 7 | 32,244 | 21,637 | $0.20084111 | 195 s |
| `20261226-193618-646d` | free test 1 | 1.4 | INCOMPLETE | 3 | not reported | not reported | not reported | 26 s |
| `20261226-193909-64be` | free test 2 | 1.4 | INCOMPLETE | 3 | not reported | not reported | not reported | 27 s |
| `20261226-195457-0410` | final local run | 1.4 | COMPLETE | 7 | 32,620 | 29,592 | $0.1932023 | 274 s |
| `20261227-091059-d4b8` | live run | 1.4 | COMPLETE | 7 | 32,558 | 17,972 | $0.1750147 | 170 s |

A complete run without the checker needs seven calls. Extra calls are retries of badly
formatted answers. [reviews.md](reviews.md) compares the stages in more detail.

## The compliance checker experiment
The second stage 3 run also had a model check the meaning of every answer. Its design,
results and the reasons for removing it are in [SPECIFICATION.md](../SPECIFICATION.md),
section 8.6. The code, instructions and paid test result are in
[experiments/compliance_checker/](../experiments/compliance_checker/).
