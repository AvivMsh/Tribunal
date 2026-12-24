# Tribunal: context for coding agents

## Status
- Phase: specification and all seven agent prompts (`prompts/`) approved. No code
  and no approved architecture.
- Deadline: 18 January 2027.
- Update this section whenever the phase changes.

## Sources of truth
1. The lecturer's website texts (Tribunal, Project Rules, Grade), in
   `Materials/CourseRequirements.md`, Part 1
2. The case asset pack in `Materials/` (do not edit)
3. The course assistant's clarifications, in
   `Materials/CourseRequirements.md`, Part 2 (not the lecturer's own wording)
4. `SPECIFICATION.md`: the approved requirements, gates and design decisions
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
- Never commit secrets or API keys.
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

## Open questions
Raise each one at the development stage that needs it. Do not settle it early.
- Technology, file formats and model choices.

## Commands
None yet. Add only commands that have been run successfully.
