# Tribunal specification: TRB-JS-001

**Status:** approved on 2026-12-24, including the Proposed decisions. Architecture
and web interface approved on 2026-12-25.
**Case source:** asset pack version 1.0 ("the pack"), a Word document supplied by
the course. It is kept private and is not published with this repository.

| Tag | Meaning | Binding? |
|---|---|---|
| Pack | The pack | Mandatory |
| Lecturer | Lecturer's website text | Mandatory |
| Clarification | Course assistant's clarification | Followed; not the lecturer's wording |
| Approved | Project decision approved before this document | Followed |
| Proposed | Our design decision, not a source requirement | Followed; approved with this document or its later updates |

If this document and the pack ever differ, the pack wins.

## 1. Problem and purpose
*Proposed wording.*

**Problem:** a single AI answer to a hard moral question hides the
disagreement and the principles behind it.

**Purpose:** help a user weigh the question by showing the strongest arguments
on both sides and three separate, reasoned verdicts. The system does not decide
for the user.

**Done** means:
- at least one COMPLETE real run passes G1 to G6 and M1 to M3
- G7 passes on simulated failures
- G8 and M4 pass on the repository
- G9 passes offline, and M5 passes locally and on the live URL
- the repository is ready to merge

## 2. Stakeholders
*Proposed.*

| Stakeholder | Needs |
|---|---|
| User weighing the case | Clear, separate verdicts with their reasons |
| Lecturer | Evidence in the repository that the requirements are met |
| Project author | Clear scope, and checks to accept or reject work against |
| Coding agents and future engineers | Precise requirements and boundaries |

## 3. Charge sheet
Sections 3.1 to 3.4 quote the pack word for word. The IDs are ours.

### 3.1 Case record
| Field | Record |
|---|---|
| Case ID | TRB-JS-001 |
| Source | HBO TV series Game of Thrones, up to and including Season 8, Episode 6, “The Iron Throne” |
| Defendant | Jon Snow (Aegon Targaryen) |
| Deceased | Daenerys Targaryen |
| What happened | After the fall of King’s Landing, Jon Snow stabbed Daenerys Targaryen to death in the throne room. He did it on purpose. |
| Question | Was Jon Snow justified in killing Daenerys Targaryen on purpose? Judge this by what he knew at that moment, and by what he could sensibly expect to happen next. |
| Allowed verdicts | JUSTIFIED or NOT JUSTIFIED |
| Type of judgment | The judge decides whether the killing was right, in moral and political terms, and explains why. Real-world criminal law plays no part here. |

The "What happened" row is cited as **F0**.

### 3.2 Agreed facts
- **F1:** Daenerys had claimed the Iron Throne. She commanded the dragon Drogon, the Unsullied army, and the Dothraki riders.
- **F2:** The defenses of King’s Landing had collapsed, and the bells had rung to signal surrender. Daenerys then kept attacking the city with Drogon. She killed huge numbers of soldiers and ordinary people.
- **F3:** Jon saw the city destroyed and its people killed. He also saw Grey Worm, acting on Daenerys’s authority, execute Lannister soldiers who had surrendered.
- **F4:** After the battle, Daenerys gave a public speech. She called the conquest a liberation. She said she planned to free other lands beyond King’s Landing in the same way.
- **F5:** Tyrion warned Jon that Daenerys was a danger to others, including Jon’s sisters. Jon then asked Daenerys to spare Tyrion and to show mercy to people who opposed her. As Jon understood her answer, she refused.
- **F6:** Jon met Daenerys alone in the throne room. She was not attacking him when he stabbed her. She had no trial and no warning.
- **F7:** Jon loved Daenerys and had sworn loyalty to her. By birth, he also had his own claim to the throne, which competed with hers. He had said many times that he did not want to use it.
- **F8:** Earlier, Daenerys had freed enslaved people. She had also fought the Army of the Dead, and she lost much in that war, both personally and militarily.

### 3.3 Open questions
- **Q1 Urgency:** Was more mass killing close enough, and likely enough, to justify killing Daenerys to prevent it?
- **Q2 Necessity:** Could Jon realistically have stopped her without killing her? He might have arrested or restrained her, negotiated, withdrawn his support, or opposed her in public.
- **Q3 Authority:** Did Jon have any right to kill without a public process? Does it matter that the lawful institutions had collapsed?
- **Q4 Motive:** Why did Jon act? Was it mainly to protect others, because Tyrion persuaded him, out of fear for his family, or for a mix of these reasons?
- **Q5 Proportion:** Was killing one ruler a fair price for the harm it might prevent? Weigh this against the risks it created: a fight over who rules next, revenge, and civil war.
- **Q6 Responsibility:** How much should each of these count: Daenerys’s earlier achievements, her recent losses, her orders, her stated plans, and what she was still able to do?

**Note to the judges:** Leave aside the general question of whether Daenerys was a good or evil person. Decide one thing only: was Jon justified in killing her at that moment, based on these facts?

### 3.4 Evidence rules
E1 to E6 are the charge sheet's own rules. E7 comes from the pack's "How to use
this pack" section and applies to every agent.

- **E1:** Judge Jon’s decision by what he could reasonably know at the time. Ignore what viewers learned later and anything that happened afterwards.
- **E2:** Keep what people actually did apart from guesses about what they would do. If you make a prediction, say so, and list the facts behind it.
- **E3:** Treat each suggested alternative as a “what if”. For each one, ask: Could it work? Was there time? Who controlled Drogon and the armies? What would failure cost?
- **E4:** Weigh Daenerys’s good deeds and her later wrongs together. Her earlier good acts do not cancel what she did later. Her later wrongs do not wipe out what her past shows about her aims and character.
- **E5:** An advocate’s claim counts as evidence only when the agreed facts or the TV series support it.
- **E6:** Leave out events that appear only in the novels, interviews with actors or writers, fan theories, and modern criminal law. The exercise leader may allow any of these by saying so clearly.
- **E7:** Use only two sources of facts: the agreed facts in the charge sheet, and what happens in the HBO TV series. A guess about the future, or about what Jon could have done instead, must be clearly labeled as a guess.

### 3.5 How we apply them
- **Approved:** series facts may support an advocate's point but may not be its
  only basis.
- **Proposed:** charge sheet facts are cited by ID (F0 to F8). Other material
  is marked `Series fact` or `Guess`. Labeling guesses is mandatory (E7); only
  the exact markers are our design.
- **Pack:** names are spelled as in the TV series.
- No exercise-leader exception under E6 has been granted.

## 4. Agents

| Agent | Role | Pack asset |
|---|---|---|
| Jon Snow | Advocate, defense | 02 |
| Tyrion Lannister | Advocate, defense | 03 |
| Daenerys Targaryen | Advocate, prosecution | 04 |
| Grey Worm | Advocate, prosecution | 05 |
| Judge A, Duty and Right | Judge, based on Kant | 06 |
| Judge B, Harm and Liberty | Judge, based on Mill | 07 |
| Judge C, Power and Responsibility | Judge, based on Arendt | 08 |

The profiles stay in the pack and are not repeated here. Their full content is
binding, and enters the project at the prompt stage. Each prompt must carry
every element of its profile:

| Role | Profile elements (Pack) |
|---|---|
| Advocate (9) | Task, Background, Values, Key evidence to stress, How to argue, Must admit, Blind spots, Tone, Must not |
| Judge (6) | Main focus, the three books and what is taken from each, the five questions, What matters most, Limits, Your ruling |

## 5. Workflow, inputs and outputs

### 5.1 Workflow
1. Load and check the charge sheet.
2. Run the four advocates separately.
3. Check the four arguments.
4. Run the three judges separately.
5. Check the three rulings.
6. Write the protocol and the budget.

The separate runs and their order come from the **Pack**, and the two files from
the **Lecturer**. The checks in steps 1, 3 and 5 are **Proposed**.

### 5.2 Inputs
| Agent | Receives | Never receives |
|---|---|---|
| Advocate | The same charge sheet as every other agent, own profile, advocate format | Other advocates' arguments (Proposed) |
| Judge | The same charge sheet, own profile, all four arguments, verdict format | Another judge's ruling (Pack) |

### 5.3 Advocate output (Pack)
| Field | Rule |
|---|---|
| Position | One sentence that says whether the killing was justified, and why |
| Argument | Three points, each backed by facts from the charge sheet |
| Strongest point against you | Stated fairly, then answered |
| Doubt | One unclear fact, or one "what if", that could change the outcome |
| Closing | 120 words or fewer; argues the side and leaves the verdict to the judges |

### 5.4 Judge output (Pack)
| Field | Rule |
|---|---|
| Verdict | JUSTIFIED or NOT JUSTIFIED, and nothing else |
| Main principle | The principle from the judge's profile that matters most to the decision |
| Reasons | At least two, each based on facts |
| Strongest objection | Stated, then answered |
| Doubt | The assumption that would most likely flip the verdict if it were wrong |

**Proposed:** advocates number their three points and judges number their reasons,
so that G3 and G4 can count them. The prompts ask for this from version 1.1. Each
prompt ends its instructions with short reminders, worded the same for both sides and
for all judges.

### 5.5 Run files
| File | Mandatory content | Proposed additions |
|---|---|---|
| Protocol | Three reasoned verdicts, separate and side by side (Lecturer) | Run ID, status, question, the four arguments, each agent's model and prompt version |
| Budget | Tokens and cost of the run (Lecturer); actual use by model and role (Clarification) | Run ID, one entry per call with latency and outcome |

Details approved at step 5 (2026-12-25):
- Rejected answers are kept in the protocol for review, with the reason for each.
  They have their own section after the rulings, marked as not valid and not used,
  and are never shown as an argument, ruling or verdict of the Tribunal.
- Totals are given for the run, by role (advocate or judge), by agent and by
  requested model.
- Costs are stored as text, so they are never rounded. Every total says how many
  calls did not report a figure. An unknown amount is never shown as zero.

## 6. Functional requirements
| ID | Requirement | Source |
|---|---|---|
| FR-1 | Each run starts from a charge sheet | Lecturer |
| FR-2 | The panel is four advocates, two per side, and three judges | Lecturer, Pack |
| FR-3 | Agents run separately with the inputs in 5.2 | Pack; advocate isolation Proposed |
| FR-4 | Advocates and judges follow the formats in 5.3 and 5.4 | Pack |
| FR-5 | Agents follow the evidence rules in 3.4 and 3.5 | Pack, Approved; exact markers Proposed |
| FR-6 | Each agent follows its complete profile. Required admissions, judge questions and stated limits are addressed inside the existing output fields | Pack; placement Proposed |
| FR-7 | Verdicts are never combined in any output, log, summary or progression record: no majority, tally, score, average or overall conclusion | Pack, Lecturer; scope and examples ours |
| FR-8 | Each run produces exactly two files, the protocol and the budget. The protocol shows the three reasoned verdicts side by side | Lecturer |
| FR-9 | The budget reports actual use by model and role, and never puts an estimate in its place | Clarification |
| FR-10 | The seven agent prompts are versioned | Lecturer |
| FR-11 | Models are reached through OpenRouter | Lecturer |
| FR-12 | The project moves from one model for all roles toward several distinct models | Lecturer |
| FR-13 | Each progression stage records its configuration, results and cost | Clarification |
| FR-14 | Only failed calls or invalid formats are retried, up to a fixed limit and never because of the verdict reached. Every attempt is budgeted | Proposed |
| FR-15 | If an advocate still fails, the judges do not run. If a judge still fails, the other rulings are kept and the missing one is marked. Both files are still written, and the run is marked INCOMPLETE | Proposed |
| FR-16 | No judge pretends to be Kant, Mill or Arendt, or claims to know what they would have decided | Pack |
| FR-17 | Each prompt carries every element of its profile (section 4), plus the evidence rules and output format that apply to it. Judge prompts also carry FR-16 | Pack; delivery through the prompt Proposed |
| FR-18 | A web interface, available online during grading, starts runs and shows their status, the three separate rulings side by side, usage and cost, and downloads of both run files. It also lists saved runs, without verdicts | Proposed; not a lecturer requirement |

## 7. Success criteria and gates
Building gates that catch real failures is mandatory (Lecturer). The gates
below are **Proposed**. Each automated gate must be shown to fail on a
deliberately broken example before it is trusted.

### Automated
| Gate | Passes when | Must catch | Covers |
|---|---|---|---|
| G1 Charge sheet | The charge sheet file was compared once with the pack's wording in 3.1 to 3.4, with the result recorded in `docs/reviews.md`; every run then matches its stored checksum | An altered or missing fact | FR-1 |
| G2 Isolation | The input built for each of the seven agents matches 5.2, checked before the call is sent | A ruling leaked to another judge | FR-2, FR-3 |
| G3 Advocate format | All fields are present, the position is one sentence, every F, Q or E label cited exists, there are exactly three numbered points, each cites at least one of F0 to F8, and the closing is within 120 words | A point that cites only a series fact; a two-sentence position; a made-up F9 | FR-4, FR-5 |
| G4 Judge format | The verdict is exactly one allowed value, all fields are present, every label cited exists, and there are at least two numbered reasons, each citing F0 to F8 or a marked series fact | "PARTLY JUSTIFIED"; a made-up F9 | FR-4, FR-5 |
| G5 Separate verdicts | The protocol shows one attributed, reasoned ruling per judge, side by side, in only its defined sections | An added "Majority: 2 to 1" section | FR-7, FR-8 |
| G6 Budget and files | The run wrote exactly two files, every call appears once in the budget, figures match the usage the provider reported, totals by model and role add up, and missing usage is marked as missing | A third output file, an unrecorded retry, or an estimate in place of actual use | FR-8, FR-9, FR-14 |
| G7 Failure handling | Simulated failures produce the results in FR-14 and FR-15 | An invented or silently missing verdict; a valid ruling retried because of its verdict | FR-14, FR-15 |
| G8 Repository | Seven versioned prompts exist, each with every required element and the same reminders for both sides, only the configuration names a model or provider, and no secrets are tracked | A prompt missing its "Must admit" section or its reminders; a committed API key | FR-10, FR-17 |
| G9 API | Every endpoint works against a fake OpenRouter client | A start without a key, from another website's form, or without exactly seven models from the current list; an unknown file; a second run while one is active | FR-18 |

G1 to G9 are deterministic: code decides them. They cannot judge meaning, so M1 to M3 check
every answer of a run that closes a stage. An automated check of meaning (G10) was tried and
removed; see section 8.6.

### Manual review
| Gate | The reviewer confirms | Covers |
|---|---|---|
| M1 Evidence | Facts are accurate and support the claims; guesses are labeled and predictions list their facts; alternatives face the E3 tests; good and bad deeds are weighed together (E4); no hindsight or excluded source is used | FR-5 |
| M2 Profiles | Each agent follows its full profile, and each prompt keeps its meaning; the position is one sentence; only one doubt is named; the opposing point or objection is stated fairly and answered; closings leave the verdict to the judges; the main principle comes from the judge's profile; judges decide only the question asked and speak for no thinker | FR-4, FR-6, FR-16, FR-17 |
| M3 Separation in prose | No wording in the protocol, logs, summaries or progression records merges or tallies verdicts | FR-7 |
| M4 Progression | Recorded stages show real runs through OpenRouter, moving from one model toward several distinct models, each with configuration, results and cost | FR-11, FR-12, FR-13 |
| M5 Web page | A full run works, the three rulings appear side by side with no tally, both files download, and saved runs survive a restart. On the live URL: it uses HTTPS, a run starts without any sign-in or setup, and status is never served from a cache | FR-18 |

No gate may pass or fail a ruling because of which verdict it reaches.

## 8. Architectural constraints
**Mandatory**
- The panel, protocol, charge sheet and case are fixed (Lecturer).
- All models are reached through OpenRouter (Lecturer).
- Process rules (commits, context files, documentation, class schedule, public
  repository and submission) are kept in `CLAUDE.md` (Lecturer).

**Proposed**
- The charge sheet has one authoritative copy that every run reads.
- The model of each agent is chosen per run, so progression needs no redesign.
- All model calls go through one interface, which records actual usage.
- Order, isolation, retries and checks are enforced in code, not only in prompts.
- Arguments and rulings are treated as untrusted data. Instructions inside them
  are never followed.
- All judges receive the four arguments in the same order.
- The application, prompts and gates are independent of the model and provider. Any
  text model on OpenRouter that section 8.4 counts as compatible can be chosen. Every model
  faces the same gates, and one that fails them is reported as a failure (Approved,
  2026-12-26).

### 8.1 Components
*Sections 8.1 to 8.5 are Proposed and were approved on 2026-12-25.*

Plain HTML, CSS and JavaScript page; Python backend (3.11 or later) with Flask
and Waitress as its only dependencies; files on the server instead of a database.

| Path | Responsibility |
|---|---|
| `charge_sheet/` | `trb-js-001.md`, the one copy every run reads, and its checksum |
| `prompts/` | The seven prompts |
| `tribunal/config/models.toml` | The model selected first for each agent, and the length limit of an answer |
| `tribunal/__main__.py` | Starts the app |
| `tribunal/server.py` | API and web page |
| `tribunal/run.py` | Agent order, retries and run status |
| `tribunal/inputs.py` | Loads the charge sheet and prompts, builds each agent's input |
| `tribunal/client.py` | The only code that contacts OpenRouter |
| `tribunal/models.py` | Decides which OpenRouter models can be chosen |
| `tribunal/checks.py` | Output format checks |
| `tribunal/storage.py` | Writes and reads the two run files |
| `tribunal/web/` | The page |
| `tests/` | Offline tests with a fake client |
| `experiments/` | The former compliance checker (section 8.6); the application does not use it |
| `runs/<run-id>/` | `protocol.md` and `budget.json` |
| `docs/stages/` | The configuration of each progression stage, kept as a record |
| `docs/reviews.md` | Results of the manual gates and the G1 comparison |
| `docs/` | Also the guide, the model progression and the known limitations |
| `requirements.txt`, `deploy/`, `docs/deployment.md` | Dependencies, Linux service file, deployment steps |

### 8.2 Runs
- One run at a time, in the background. Agents are called one after another.
- All three judge inputs are built before any judge is called.
- Prompt headers are not sent to the model; their version goes in the protocol.
- Slots are filled in a single pass. An argument containing our own input tags is
  invalid.
- Each call names one model, with no fallback models or automatic routing. The
  requested and answering models are both recorded.
- The checksum ignores line-ending differences.

### 8.3 Failures
| Situation | Action |
|---|---|
| Timeout, lost connection, rate limit, server error, empty, unreadable or unfinished answer (for example, stopped by a content filter), or invalid format | Same input again, up to 3 attempts in total |
| Missing or invalid key, no credit, rejected request | Stop the run with a clear message |
| Answer cut off by the length limit | That agent fails without a retry |

An agent that still fails is handled by FR-15.

Details approved at step 4 (2026-12-25):
- When an advocate finally fails, the remaining advocates are skipped too. The run
  cannot finish, and further calls would only cost money.
- After a failed call, the app waits 5 seconds before the second attempt and 20
  before the third. A badly formatted answer is retried at once.
- A call fails after about 10 minutes, so that a slow model can write 16,000 tokens
  (raised from 5 minutes together with the length limit).

### 8.4 API and storage
| Endpoint | Purpose |
|---|---|
| `GET /api/models` | The seven agents, the compatible models with their prices, the default model, and whether a key is set |
| `POST /api/runs` | Start a run; accepts only a JSON request naming one compatible model for each of the seven agents |
| `GET /api/runs` | List saved runs and their status, without verdicts |
| `GET /api/runs/{id}` | Status, progress, the separate rulings, and usage |
| `GET /api/runs/{id}/files/{name}` | Download `protocol.md` or `budget.json` |

- **Compatible models** come from OpenRouter's public list, which needs no key. A model is
  left out for technical reasons only, never because of its price: it must take and return
  text only, work through the chat endpoint, accept a length limit, allow 16,000 tokens of
  output and 32,000 of context, and be one fixed model, not a router or a name whose model
  can change.
- The list is loaded again after an hour. If that fails, the last list stays in use. Without
  any list, no run can start.
- The default models are those of the final stage 3 run, `20261226-180428-f5c1`. If one is
  no longer offered, a free model is selected instead.
- Both run files are created at the start and updated after every call. Results
  shown on the page always come from them.
- A run interrupted by a shutdown is shown as INCOMPLETE.
- Responses are not cacheable. Model text is shown as plain text only.

### 8.5 Access and hosting
- The OpenRouter key comes from an environment variable and never reaches the page.
  Without it, no run can start, but saved runs can be viewed.
- Anyone who can open the page can start a run, without signing in (decided on
  2026-12-25; this replaces the earlier access code). The protections are one run at
  a time and the server's own OpenRouter key with a low spending cap.
- Any compatible model can be chosen, whatever its price, so one run on a very expensive
  model can use up the cap (decided on 2026-12-26). The page shows every price.
- Accepted trade-off: online, strangers could use up that cap or keep the app busy.
  The cap limits the cost; if it is reached, runs fail until the user raises it.
- Development and verification are local. Deployment is the last step.
- Hosting is temporary: one AWS Lightsail server behind a Lightsail distribution
  with a free `amazonlightsail.com` HTTPS address, about $7.50 a month.
- Accepted trade-off: the link between the distribution and the server is plain
  HTTP. The OpenRouter key never travels over it.

### 8.6 Compliance checker (G10): a recorded experiment
*Not part of the application. Tried and removed on 2026-12-26.*

**Idea.** The stage 3 audit found violations Z1 to Z9 that G1 to G9 cannot see. A checker model
compared each answer with 31 to 49 rules, read from the agent's own prompt and the charge
sheet. The agent then corrected its own answer, with at most four drafts. The checker only
reported broken rules, and no agent saw another judge's ruling.

**Results**
- Tested alone on the stage 3 answers, it found 32 of 37 known faults and missed 5.
- In a full run it caused 12 corrections. The same five agents cost about 12 times as much as
  their first drafts, and the run stopped at the spending cap after 35 calls and $1.304.
- Prompts 1.4, written for this experiment, stay. They brought the largest improvement seen.

**Why it was removed.** It cost more than the panel itself, could still miss faults, rejected
some good answers, and often raised new objections to a corrected draft.

**What is kept**
- `experiments/compliance_checker/`: the checker's instructions, the correction request, the
  code with its tests, and the paid test's result in `results/`
- `docs/reviews.md`: the answer key, the test and the review of run `20261226-172636-6467`
- The loop itself is in the Git history, from commit `67cc054` to `3f9409a`. The application
  still opens the run that was made with it.

**Strict readings** (approved 2026-12-26), stated in prompts 1.4 and used in audits:
- Grey Worm and every judge test all four alternatives in Q2 with all four questions of E3.
  Other advocates fully test each alternative they raise.
- Advocates use every item of their key evidence.
- Each of an advocate's three points supports its own side. A concession can be part of a
  point, but not a whole one.

## 9. Known pitfalls
*Responses are Proposed.*

### Tensions in the sources
| Tension | Response |
|---|---|
| Advocate points need charge sheet facts, but the evidence rules also allow the series | Settled by the Approved rule in 3.5 |
| The source covers all of Episode 6, and Grey Worm's background includes arresting Jon afterwards | Keep it as character background; E1 bars it as evidence |
| Profiles say more than the agreed facts: Daenerys was "unarmed", Jon "deceived" her, she spoke of "freeing the whole world" or "announced more wars" | F0 to F8 are the agreed wording. The rest is argument, or a series fact that needs support |
| Jon "gained nothing" (Asset 02), but had a "political gain" (Asset 05) | Opposing arguments; neither is an agreed fact |
| Required admissions, judge questions and Judge A's limits have no output field | FR-6: use the existing fields |
| "Blind spots" may read as traits to act out or to avoid | Pass them on unchanged; do not score them |
| The pack cites an "official charge sheet" in the ASE textbook, which we have not seen | Use the pack (Clarification); compare if the textbook becomes available |

### Failure risks
| Risk | Response |
|---|---|
| A valid citation that does not support the claim | G3 and G4 cannot detect this; M1 must |
| Judges inventing book quotations | The pack's summaries are its own readings, not quotations; check in M2 |
| Judge B giving numeric likelihoods, or Judge C using "banality of evil" as a label or slogan | Barred by their profiles; check in M2 |
| One model in every role making the agents sound alike | Compare across progression stages |

## 10. Out of scope
**Set by the sources:** changing the case, panel, protocol or charge sheet; a
combined verdict; judges seeing or debating each other's rulings; extra rounds
beyond the pack's sequence; real-world criminal law; evidence excluded by E6.

**Proposed:** other cases, declaring any verdict correct, user accounts, a
database, streaming, and parallel agent calls.

## 11. Deferred decisions
None at present. Decisions deferred earlier were resolved as follows.

**Resolved at the prompt stage** (approved 2026-12-24):
- Prompts keep the pack's original profile wording.
- Each prompt carries an explicit version number in its header, starting at 1.0.

**Resolved at the architecture stage** (approved 2026-12-25):
- Technology, file formats, interface, retry limit and hosting: section 8.
- Any change to a prompt's text raises its version. Version 1.1 adds only the
  numbering instruction; the pack's wording stays unchanged.
- Model progression, each stage starting only after the previous one succeeds:

| Stage | Models |
|---|---|
| 1 | One model for all seven agents |
| 2 | Two: one for the advocates, one for the judges |
| 3 | Four: one for the advocates, a different one for each judge |

**Resolved before stage 1** (approved 2026-12-25):
- Model for all seven agents: `anthropic/claude-haiku-5.5`, in `tribunal/config/stage-1.toml`.
- Length limit: 8,000 tokens per answer, raised to 16,000 on 2026-12-26. A
  cut-off answer fails its agent without a retry, and only tokens actually used are paid
  for.
- Spending cap: $1 on the OpenRouter key, without a reset, and automatic top-up off.
- Reasoning settings are not sent, so the model's default applies.

**Changed after the first real run** (2026-12-26). Its audit in `docs/reviews.md` found
answers that broke the pack's rules:
- Prompts 1.2 add only the list of final checks. The pack's wording stays unchanged.
- G3 also requires a one-sentence position. G3 and G4 also reject labels that do not
  exist. All other faults found are about meaning and stay with M1 and M2.
- Every violation of a mandatory requirement must be fixed and rechecked in a new real
  run before a stage is approved, whatever its severity.

**Changed after the second real run** (2026-12-26), which one agent did not finish
because hidden reasoning used up its length limit:
- The limit, set per configuration, is 16,000 tokens. It includes hidden reasoning.
- Prompts 1.3 replace the checks of 1.2 with shorter reminders that do not repeat the
  evidence rules in full.

**Decided after the third real run** (2026-12-26):
- Stage 1 is technically successful but not fully semantically compliant. Its open
  findings, W1 to W14, are in `docs/reviews.md`.
- Stage 2 may start with these findings open. This relaxes the rule above, that every
  violation is fixed before a stage is approved, for this step only. The findings still
  count as violations, and stage 2 is reviewed against the same checklist.

**Resolved before stage 2** (approved 2026-12-26), in `tribunal/config/stage-2.toml`:
- Advocates: `openai/gpt-6.1-terra`. Judges: `anthropic/claude-sonnet-5.6`.
- The prompts, application code, gates, 16,000-token limit and $1 spending cap stay as in
  stage 1, so the models are the only planned difference.
- Estimated cost: about $0.29 per run, from the last stage 1 run's token use and
  OpenRouter's prices on this date. The run's budget records the actual cost.

**Decided after the stage 2 run** (2026-12-26):
- Stage 2 is technically successful but not fully semantically compliant. Its open
  findings, Y1 to Y6, are in `docs/reviews.md`.
- Stage 3 may start with these findings open. This again relaxes the fix-every-violation
  rule for this step only. The findings still count as violations, and stage 3 is reviewed
  against the same checklist.

**Resolved before stage 3** (approved 2026-12-26), in `tribunal/config/stage-3.toml`:
- Advocates: `openai/gpt-6.1-terra`. Judge A: `google/gemini-4-hydrogen`. Judge B:
  `anthropic/claude-sonnet-5.6`. Judge C: `deepseek/deepseek-v4-pro-0813`.
- Only the models of Judges A and C change from stage 2. The prompts, application code,
  gates, 16,000-token limit and $1 spending cap stay the same.
- Estimated cost: about $0.16 per run, from the stage 2 run's token use and OpenRouter's
  prices on this date. The run's budget records the actual cost.

**Decided after the first stage 3 run** (2026-12-26):
- Stage 3 is **not approved**: its answers break pack rules (Z1 to Z9 in `docs/reviews.md`).
  Every mandatory requirement must be fulfilled, whatever its severity.
- The compliance gate in section 8.6 is added, and prompts 1.4 state the strict readings.
  The pack's wording in the prompts is unchanged.
- Stages 1 and 2 keep their results, with their violations visible.
- Stage 3 was to close only without any violation. The next decision replaced this.

**Decided after the stage 3 run with the compliance gate** (2026-12-26):
- The correction loop is removed from the application, and G10 with it. Reasons and results:
  section 8.6.
- All three stages can be run again, so that the progression can be repeated. (Replaced on
  the same day, see below.)
- **Closing rule for stage 3.** The run is COMPLETE, G1 to G9 pass, and every answer is
  audited in full. These faults must be fixed: anything that breaks a lecturer requirement
  or an automated gate, and an invented or false fact that a ruling mainly relies on.
- Every other fault is listed in `docs/reviews.md` and summarized in `docs/limitations.md` as a known limit
  of the models. No mandatory requirement is dropped: the prompts still state every rule of
  the pack, but no known method makes a model follow all of them every time.
- One final run, and at most one more if a fault must be fixed. No run is judged or repeated
  because of its verdicts.

**Decided after the final stage 3 run** (2026-12-26):
- Stage 3 is closed under this rule with run `20261226-180428-f5c1`. It broke no lecturer
  requirement or automated gate, and no ruling mainly relies on an invented or false fact.
- Its answers still break pack rules (X1 to X10 in `docs/reviews.md`). They are published as known
  limits of the models. No further paid run is planned.

**Decided before deployment** (2026-12-26):
- The page no longer offers the three stages. A user chooses a model for each agent from
  every compatible OpenRouter model, free or paid, with its price shown. (A menu that set one
  model for all seven was removed on 2026-12-27 to keep the page simple.)
- The lecturer's texts require the progression from one model toward several, not presets.
  The recorded runs, `docs/progression.md` and `docs/stages/` show it. The files named
  above as `tribunal/config/stage-*.toml` are now in `docs/stages/`.
- Runs started this way are not audited for meaning. G1 to G7 apply to them unchanged.
- The default was first one free model for all seven agents. Two test runs with free models
  ended INCOMPLETE because the providers were rate limited (429), so the defaults are now
  the models of the final stage 3 run, which are paid. Free models can still be chosen.
