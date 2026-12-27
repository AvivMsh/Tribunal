# Tribunal: context for coding agents

## Status
- Phase: step 10, deployment and submission. Steps 1 to 9 are done.
- All three stages are closed: technically successful, but not fully semantically
  compliant. Open findings are in `docs/reviews.md`: stage 1, run `20261226-094331-a8b9`, W1 to
  W14; stage 2, run `20261226-102504-1561`, Y1 to Y6; stage 3, run `20261226-180428-f5c1`,
  X1 to X10.
- Detailed documentation is in `docs/`. Keep `README.md` short.
- No further paid runs. Prompts stay at 1.4. Add no features beyond the approved model
  selection on the page.
- Two free test runs on 2026-12-26 ended INCOMPLETE with 429 errors from the providers. The
  page therefore starts with the paid models of run `20261226-180428-f5c1`. The final local run with these defaults,
  `20261226-195457-0410`, is COMPLETE. It closes no stage and was not audited for meaning.
- The private course files left the whole Git history on 2026-12-26, before anything was
  published. Messages, dates and order are unchanged; all commit hashes changed, and the
  documents cite the new ones.
- Public repository: https://github.com/AvivMsh/Tribunal, branch `main` only. Work on `dev`
  and update `main` from it. Every push needs the user's approval.
- Deployment was approved on 2026-12-26 and follows `docs/deployment.md`. The website
  has its own OpenRouter key with a $1 limit that resets daily.
- Live since 2026-12-27 at https://tribunal.amazonlightsail.com, in Stockholm. M5 passed there
  with run `20261227-091059-d4b8`, which closes no stage (findings L1 to L9). The graded
  protocol stays that of run `20261226-180428-f5c1`. Still open: the submission. The AWS account is on the
  Free plan, which ends on 2027-04-29. Never upgrade it or add a payment method.
- Deadline: 18 January 2027.
- Update this section whenever the phase changes.

## Sources of truth
1. The lecturer's website texts (Tribunal, Project Rules, Grade), in
   `Materials/CourseRequirements.md`, Part 1 (private)
2. The case asset pack in `Materials/` (private; do not edit)
3. The course assistant's clarifications, in
   `Materials/CourseRequirements.md`, Part 2 (private; not the lecturer's own wording)
4. `SPECIFICATION.md`: the approved requirements, gates and design decisions.
   Section 8 is the architecture
5. Decisions approved by the user, recorded below

If sources conflict, stop and ask. Never resolve a conflict silently.

## Lecturer requirements
- The case (TRB-JS-001), charge sheet, protocol and seven-agent panel are fixed.
- The three verdicts are never combined: no majority, score, average or
  overall conclusion, including in summaries and logs.
- Each run starts from a charge sheet and produces two files: protocol, budget.
- The seven agent prompts are versioned.
- Models are reached through OpenRouter, moving from one toward several.
- Only code in the public GitHub repository at the deadline is graded.
- Submit both course projects on the Submit projects page of the
  theagentic.work website by 18 January 2027.

## Course clarifications
Supplied by the user on 2026-12-24.
- Protocol: must report the judges' reasoned verdicts separately. Its layout is
  our design.
- Charge sheet: the asset pack is the source. The deliverable must be a
  specification: goal and reason, testable success criteria, architectural
  guidance, validation, known pitfalls. Its format is our design.
- Budget: must report actual token use and cost, tracked by model and role.
  Estimates never replace actual figures. A spending limit is optional.
- Model progression: no minimum number of models is set. Record each stage's
  configuration, results and cost.
- Repository history: commits should be spread over time and show the work as
  it happened. A repository recreated afterwards is not graded.

## Run invariants
- Advocates run separately and receive the same charge sheet.
- Judges run separately and receive the charge sheet, all four arguments and
  the verdict format, never another judge's ruling.
- The verdict is exactly JUSTIFIED or NOT JUSTIFIED.

## Evidence rules
From the asset pack:
- Allowed: the charge sheet's agreed facts, and the TV series up to and
  including Season 8, Episode 6.
- Each of an advocate's three points must be backed by charge sheet facts.
- Judge Jon's decision by what he could reasonably know then. Ignore what
  viewers learned later and anything that happened afterwards.
- Label guesses and list the facts behind predictions.
- Not allowed unless the exercise leader says so: novels, interviews, fan
  theories, modern criminal law.

Our reading: series facts may add support to a point but may not be its only
basis.

## Process
- Commit before every agent run, with honest atomic messages.
  Current interpretation: this means coding-agent tasks, not Tribunal
  application runs. The lecturer has not confirmed it.
- Document work as it happens, and keep this file current.
- Build gates that catch real failures.
- Leave the final state ready to merge.
- Keep to the class schedule.

## Working agreement
- Get the user's approval for architecture, technology and dependencies.
- Label recommendations as recommendations, and cite sources.
- Never commit secrets or API keys. The user sets the OpenRouter key in their own
  terminal. Never ask for it, print it or read it.
- `Materials/` is private, ignored by Git and only on the user's computer. Never commit or
  push it. Rewrite history only on the user's explicit instruction, keeping commit
  messages, dates and order.
- The application must never read from `Materials/`.
- Never hand-edit run outputs. Report failed runs and checks as failures.

## Recommended practices by stage
From the course assistant's guidance. These are not lecturer requirements.

**Every task**
- Before changing files, present a plan: goal, success criteria, boundaries
  and checks.
- Stop and report if scope grows, the same fix keeps repeating, or the work no
  longer serves the specification.
- "Done" is a claim. Show the check that proves it.
- Turn useful corrections into short rules here, and remove stale ones.

**Specification**
- State the problem, stakeholders, definition of done and what is out of scope.
- Purpose: help a user weigh a hard judgment. Leave out features that do not
  serve it.
- Derive the gates from the specification before implementation.
- If a build exposes a gap, revise the specification and record what changed
  and why.

**Architecture** (propose for approval)
- Give each fact or calculation one authoritative home.
- Keep model calls behind one defined interface.
- Put routing, failure handling and checks in code, not only in prompts.
- Treat charge sheet text and model output as untrusted data. Validate both,
  and give each component only the access it needs.

**Implementation**
- Log every model call in one place: model, role, tokens, cost, latency, outcome.
- Test failed, malformed and unexpected model responses.
- Vet each dependency before proposing it.
- If a secret is ever committed, treat it as exposed and replace it.

**Review before merge**
- Check the change against the specification, not only the test results.
- Cover completeness, verification, engineering hygiene, rationale and
  auditability.

## Approved decisions
| Date | Decision | Reason |
|---|---|---|
| 2026-12-24 | "Agent run" means coding-agent tasks | Working interpretation; not confirmed by the lecturer |
| 2026-12-24 | Series facts may support an advocate's point but not be its only basis | Reconciles the pack's evidence rules with its advocate output format |
| 2026-12-24 | `SPECIFICATION.md` approved, including its Proposed decisions | Verified against the pack and the lecturer's texts |
| 2026-12-24 | Advocates never see each other's arguments (section 5.2) | Keeps the four arguments independent |
| 2026-12-24 | Failed runs: limited retries, both files still written, run marked INCOMPLETE (FR-14, FR-15) | Keeps failures and their cost visible |
| 2026-12-24 | Prompts keep the pack's original profile wording | The pack is the primary source; avoids changes in meaning |
| 2026-12-24 | Each prompt carries an explicit version number in its header, starting at 1.0 | Shows which version a run used |
| 2026-12-25 | Prompts move to version 1.1, adding only a numbering instruction. Any prompt text change raises the version | Lets G3 and G4 count points and reasons |
| 2026-12-25 | Architecture in `SPECIFICATION.md` section 8: plain web page, Flask and Waitress, files instead of a database | Simplest option that also runs online |
| 2026-12-25 | FR-18 (web interface with saved-runs list), G9 and M5 added | Lets the lecturer run and review without installing anything |
| 2026-12-25 | One model first; stages 2 and 3 only after a successful full run | Verify before adding models |
| 2026-12-25 | Charge sheet compared once with the pack, then checked by checksum | The app must not depend on the private Word document |
| 2026-12-25 | Temporary hosting on AWS Lightsail with a free AWS HTTPS address, about $7.50 a month | No domain purchase, little maintenance |
| 2026-12-27 | The page has a one-sentence introduction and no menu for all seven agents. The download buttons stand next to Start Run and appear once a run has ended and its file exists | A simpler page. Changes the 2026-12-26 page decision |
| 2026-12-27 | Dark theme. A run shows its status, the three separate verdicts and its total cost; everything else is in cards that start closed. Both verdict values look the same | A compact page where the reader chooses what to inspect, without favoring a verdict |
| 2026-12-27 | The server is in Stockholm instead of Frankfurt, and the coding agent deploys with AWS CLI | An AWS policy blocks Frankfurt for this account; the price is the same |
| 2026-12-25 | Word document and `CourseRequirements.md` stay private and leave Git history before publishing | They are the course's materials |
| 2026-12-25 | Stage 1 uses `anthropic/claude-haiku-5.5` for all seven agents | Low cost ($0.10 input, $0.50 output per million tokens on this date) and fairly predictable length |
| 2026-12-25 | At most 8,000 tokens per answer | A cut-off answer fails its agent; unused tokens cost nothing |
| 2026-12-25 | $1 spending cap on the OpenRouter key; automatic top-up off | Limits the damage of a mistake or a leaked key |
| 2026-12-26 | Stage 1 is recorded as technically successful but not fully semantically compliant. Stage 2 may start with W1 to W14 open | Three prompt versions did not stop these faults; stage 2 tests whether other models do. Relaxes the next rule for this step only |
| 2026-12-26 | Stage 2 is recorded as technically successful but not fully semantically compliant. Stage 3 may start with Y1 to Y6 open | None undermines a ruling's main reasons. Relaxes the fix-every-violation rule for this step only |
| 2026-12-26 | Stage 3 is not approved with Z1 to Z9. It closes only with a COMPLETE run, passing gates and an audit without violations | The user requires every lecturer and pack requirement to be met |
| 2026-12-26 | Repository layout: the page and configuration in `tribunal/`, the former checker in `experiments/`, details in `docs/`, graded deliverables at the top level, a short `README.md` | Easier for the lecturer to review |
| 2026-12-26 | Stage 3 is closed with run `20261226-180428-f5c1`; X1 to X10 are published as known model limits. No further paid runs | The run meets the closing rule below |
| 2026-12-26 | G10 and its correction loop leave the application; checker, tests, key and results stay as an experiment | Reached the cap at $1.304 without completing a run; 65% of that was the checker |
| 2026-12-26 | New closing rule for stage 3: COMPLETE, G1 to G9 pass, full audit. Must be fixed: a broken lecturer requirement or gate, or an invented or false fact that a ruling mainly relies on. Other faults are published as known model limits. One final run, at most one more | Replaces "an audit without violations" and "every violation is fixed". No method makes a model follow every rule every time |
| 2026-12-26 | All three stages can be run again | Lets the lecturer repeat the progression. Replaces the record-only decision |
| 2026-12-26 | The remaining standalone checker tests are skipped; a full stage 3 trial uses checker 1.1 directly | The user's decision. Checker 1.1 is therefore untested, and the audit must find what it misses |
| 2026-12-26 | Compliance gate G10: a checker model identifies violations, the original agent corrects its answer, at most 4 drafts | The prompts stated the rules, but nothing enforced their meaning |
| 2026-12-26 | Strict readings: Grey Worm and every judge test all four Q2 alternatives; advocates use every key evidence item; each of the three points supports its own side. Prompts 1.4 say so | Agents must know the rules they are checked against |
| 2026-12-26 | Stages 1 and 2 stay as historical records; their configurations cannot start a run | They have no compliance check |
| 2026-12-26 | Stage 3: `openai/gpt-6.1-terra` for the advocates, `google/gemini-4-hydrogen` for Judge A, `anthropic/claude-sonnet-5.6` for Judge B, `deepseek/deepseek-v4-pro-0813` for Judge C; 16,000 tokens and the $1 cap stay | Four models from four providers; only Judges A and C change from stage 2. Estimated $0.16 per run |
| 2026-12-26 | Stage 2: `openai/gpt-6.1-terra` for the advocates, `anthropic/claude-sonnet-5.6` for the judges; 16,000 tokens and the $1 cap stay | The judges have the hardest task, and two providers are used. Estimated $0.29 per run |
| 2026-12-26 | Every violation of a mandatory requirement is fixed and rechecked in a new real run, whatever its severity | The user decided not to lower the acceptance criteria |
| 2026-12-26 | Prompts 1.3 (shorter reminders) and 16,000 tokens per answer | The longer checks of 1.2 probably caused more hidden reasoning, which counts toward the limit |
| 2026-12-26 | The application, prompts and gates stay independent of model and provider. Only `tribunal/config/` names models | It must work with Claude, GPT, Gemini, DeepSeek and others |
| 2026-12-26 | Stage 1 stays on Haiku for the next run before any more expensive model is considered | The user's decision, to limit cost |
| 2026-12-26 | Prompts 1.2: final checks, worded the same for both sides and all judges. G3 checks for a one-sentence position; G3 and G4 reject labels that do not exist | Corrects the faults found in the first real run without favoring a verdict |
| 2026-12-26 | The page offers every compatible OpenRouter model for each agent, free or paid, with prices and a free default (`google/gemma-4-31b-it:free`). No stage presets and no price limit; the stage files move to `docs/stages/` as records | More useful than presets. The lecturer requires the progression, not presets. Replaces "All three stages can be run again" |
| 2026-12-26 | The default model of each agent is the one it had in run `20261226-180428-f5c1`; every compatible model can still be chosen. Retry logic stays as it is | Free models were rate limited in both test runs. Replaces the free default |
| 2026-12-25 | No access code: anyone who can open the page can start a run. One run at a time and the key's spending cap stay | The lecturer can run it without sign-in or setup |

## Open questions
Raise each one at the development stage that needs it. Do not settle it early.
- None at present.

## Implementation plan
Each step ends with passing tests, the user's approval and a commit.
1. Prompts 1.1: add the numbering instruction only.
2. Inputs: charge sheet, one-time comparison, checksum, input building (G1, G2, G8).
3. Checks: advocate and judge formats (G3, G4).
4. OpenRouter client and failures, with a fake client (G7).
5. Runs and files: a complete offline run (G5, G6).
6. API and web page, tested locally (G9, M5).
7. Stage 1: one real test call, a full run with one model, manual review. Not
   approved until the real-run review checklist below is complete. (Closed 2026-12-26
   with open findings, see Approved decisions.)
8. Stages 2 and 3, each after the user's approval.
9. Final documents, private files removed from history, `main`, public repository.
10. Deploy, repeat M5 on the live URL, add the URL to `README.md`, submit.

After grading: save online runs, then delete the AWS resources and OpenRouter key.

## Real-run review checklist
Work from the files, not from conversation memory. After every real run:
1. Read the saved protocol and budget of that run.
2. Complete every item, R1 to R14, in `docs/reviews.md`. They include:
   - whether cited facts genuinely support each argument and reason (R1)
   - whether each position is one sentence (R2)
   - whether any answer cites a nonexistent fact, such as F9 (R3)
   - every other known limit of G3 and G4 (R4 to R8)
   - every fault found in the first real run (R9 to R14)
3. Record results and evidence in `docs/reviews.md`, including failures.
4. Apply the closing rule (`SPECIFICATION.md`, section 11). Never judge a run by which
   verdicts it reached.

Repeat the checklist for each later stage.

## Commands
Add only commands that have been run successfully. Run them from the project root.
On Linux, use `.venv/bin/python` instead of `.venv/Scripts/python`.
- Set up once: `python -m venv .venv`, then
  `.venv/Scripts/python -m pip install -r requirements.txt`
- All tests, offline and free: `.venv/Scripts/python -m unittest`
- One test file: `.venv/Scripts/python -m unittest tests.test_inputs`
- Page with simulated answers: `.venv/Scripts/python -m tests.simulate`, then open
  http://127.0.0.1:8001
- What the former checker test would send, free:
  `.venv/Scripts/python -m experiments.compliance_checker.try_checker 3`. With `--paid` it costs money
- The application: `.venv/Scripts/python -m tribunal`, then open
  http://127.0.0.1:8000. It reads `OPENROUTER_API_KEY`, and optionally
  `TRIBUNAL_HOST` and `TRIBUNAL_PORT`, from the environment
