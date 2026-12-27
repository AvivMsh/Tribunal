# Reviews

Results of the one-time charge sheet comparison and the manual gates in
`SPECIFICATION.md`, section 7, and the checklist for the first real run.

## G1: charge sheet compared with the asset pack
- **Date:** 2026-12-25
- **Compared:** `charge_sheet/trb-js-001.md` with text freshly extracted from the
  course's Word document, asset pack version 1.0. The document is private.
- **Method:** a one-off script compared both texts exactly and in order.
- **Result:** passed. All 8 case record rows and all 22 entries match: 8 agreed
  facts, 6 open questions, the note to the judges and 7 evidence rules. A copy
  with one altered fact was rejected.
- **Ours, not the pack's:** the labels F0 to F8, Q1 to Q6 and E1 to E7, the
  sentence introducing them, and some headings.
- **Word document SHA-256:** `ff1af5391fb35dd5c4d53f330e1485a8aa0fc34d9c0fbc2f9863e8835c5c6ab4`
- **Charge sheet SHA-256:** `8f39105ba48def283cf4bfa6068e25be70bfd0840ad93b21eb020fadf2950ced`,
  with Unix line endings. Every run checks it.

## First real run: checks that G3 and G4 cannot make
**Status: audited and confirmed; not passed.** Details are in the audit below.
G3 and G4 check format only, and have been tested only on
sample answers written for the tests. A person must check every item below in the
saved protocol and budget of the first full run. This is part of M1 and M2.

Replace "Open" with "Passed" or "Failed" and the evidence: the agent, the point or
reason, and what was found. Never edit the run's files to make an item pass.

| ID | Check in the run | Why the gates miss it | Result |
|---|---|---|---|
| R1 | Every fact cited in each advocate's three points and each judge's reasons genuinely supports the claim | The gates see only that a label is present | Failed: V5, V6, V7, V8 |
| R2 | Each advocate's position is one sentence | Sentences were not counted; G3 counts them since 2026-12-26 | Failed: V3. Daenerys two sentences, Grey Worm three |
| R3 | No answer refers to a fact that does not exist, such as F9. Search all seven answers for every `F` label, and do the same for Q and E labels | A false label was ignored when the same point also cited a real one; G3 and G4 reject it since 2026-12-26 | Passed: only existing F, Q and E labels in all seven answers |
| R4 | Every series fact is marked `Series fact` and really happens in the series; every guess is marked `Guess`, and predictions list their facts | Unmarked or false statements are not detected; a mention of the words "Series fact" is enough for a judge's reason | Failed: V1, V2, V4; markers D1, D2. Tyrion's series fact about Varys fits the plot summary; the one about Drogon could not be confirmed there |
| R5 | Each position argues the advocate's own side | The side is not checked | Passed: every position argues its own side |
| R6 | Each point or reason holds its own citation | Text after the last item counts as part of that item, so a citation there can hide a missing one | Passed: every point and reason holds its own citation |
| R7 | Each Doubt names only one doubt, and no field holds an extra section or a combined verdict | Smaller headings (`###`) and underlined headings count as ordinary text | Failed: V10. No combined verdict; one extra paragraph (D3) |
| R8 | Rejected answers in the budget were rejected for real faults, not harmless styling such as an introductory sentence | The checks have not met real model answers yet | Passed: both rejections were real faults, 132 and 124 words |

**Before step 7 is approved:**
1. Every item has a recorded result.
2. Every violation of the lecturer's requirements, including the asset pack's
   rules, is fixed and checked again in a new run.
3. For R3 and R8, it is decided whether G3 and G4 should change. If so,
   `SPECIFICATION.md` is updated too. (Decided: see C2 below.)

| Run ID | Date | Reviewer | Violations found | Action taken |
|---|---|---|---|---|
| 20261225-173354-1df4 | 2026-12-26 | Coding agent; confirmed by Aviv Moshe | V1 to V17 below | Prompts 1.2 and stricter G3 and G4 |
| 20261226-091644-e0fd | 2026-12-26 | Coding agent | Not fully audited: INCOMPLETE, no rulings. See below | Prompts 1.3 and a 16,000-token limit, prepared offline |
| 20261226-094331-a8b9 | 2026-12-26 | Coding agent; confirmed by Aviv Moshe | W1 to W14 below, all open | Stage 2 may start with them open |
| 20261226-102504-1561 | 2026-12-26 | Coding agent; confirmed by Aviv Moshe | Y1 to Y6 below | Stage 2 closed as technically successful, not fully semantically compliant; stage 3 may start with Y1 to Y6 open |
| 20261226-144928-6456 | 2026-12-26 | Coding agent; reviewed by Aviv Moshe | Z1 to Z9 below | **Stage 3 not approved.** Every mandatory requirement must be met first; a compliance gate is being built |
| 20261226-172636-6467 | 2026-12-26 | Coding agent | Not fully audited: INCOMPLETE, one ruling. See its review below | Compliance gate removed; new closing rule |
| 20261226-180428-f5c1 | 2026-12-26 | Coding agent; confirmed by Aviv Moshe | X1 to X10 below | **Stage 3 closed** under the closing rule; X1 to X10 published as known model limits |
| 20261227-091059-d4b8 | 2026-12-27 | Coding agent; publication approved by Aviv Moshe | L1 to L9 below | Published as known model limits. Live site test; closes no stage |

## Audit of run 20261225-173354-1df4 (stage 1)
**Date:** 2026-12-26. **Auditor:** coding agent. **Confirmed by:** Aviv Moshe.
**Conclusion:** the software did what the lecturer's website text asks for one run.
Several answers break the asset pack's rules, so step 7 cannot be approved yet.

**Method.** Both files were read in full against the lecturer's text, the Word pack
(extracted again, same SHA-256 as in G1), `SPECIFICATION.md` and all seven prompts. A
separate script recomputed the budget, counts, labels and judge inputs. Series events
were checked against Wikipedia's plot summaries of
[The Bells](https://en.wikipedia.org/wiki/The_Bells_(Game_of_Thrones)) and
[The Iron Throne](https://en.wikipedia.org/wiki/The_Iron_Throne_(Game_of_Thrones)).
Findings are about rules only, never about which verdict a judge reached.

**File fingerprints (SHA-256):** protocol `cc199670f1c37f9c…`, budget `04b9227228848763…`.

**Severity.** High: breaks an explicit rule and either supports a judge's reason or
recurs across agents. Medium: breaks a rule in a limited place, or weakens the
reasoning. Low: small inaccuracy with little effect.

**Passes.** The first pass listed 15 possible violations. The second tried to disprove
each one: it narrowed V2, V6 and V9, lowered V5, and added V16, V17 and Jon's part of V7.
The third checked every quotation, number and severity again.

### Lecturer's website requirements
| Requirement | Result | Evidence |
|---|---|---|
| Starts from the charge sheet | Met | Checksum matches; all seven inputs rebuilt offline |
| Four advocates, two per side, and three judges | Met | Agents table; seven valid answers |
| Three separate, reasoned verdicts, side by side | Met | One rulings table, one column per judge |
| Verdicts never combined | Met | No tally, majority or overall result in either file |
| Two files, protocol and budget | Met | Exactly `protocol.md` and `budget.json` |
| Tokens and cost of the run | Met | 83,518 tokens and $0.0210494, recomputed for every call and total |
| Seven versioned prompts | Met | All recorded as 1.1; prompts and code match commit `7fa87dc`, made before the run |
| Reached through OpenRouter, from one model toward several | Stage 1 only | One model answered all nine calls. Stages 2 and 3 are still to come |
| Gates that catch real failures | Met, with a gap | G3 caught two over-long closings, but cannot see a multi-sentence Position (V3) |

### Violations of the asset pack's rules
The lecturer names the pack as the source of the case and profiles, so these are
mandatory. "P" marks findings that depend on our reading of the pack.

| ID | Severity | Rule | Evidence | Correction |
|---|---|---|---|---|
| V1 | High | E1: ignore anything that happened afterwards | **Judge C**, reason 2: "the Great Council, came only after she was dead, so the one body that could have judged her did not meet before Jon acted". The assembly met weeks later. Jon could not know of it, yet it supports a reason. Reason 3 also relies on the outcome: "Jon's act gave the throne to no one" | C1a |
| V2 | High | E2, E7: predictions must be labeled. Jon must not claim to know what she would have done; Tyrion must not present future deaths as facts | **Jon**, Position: "Daenerys was about to send more people to their deaths"; Strongest point: "waiting for a process was waiting for more deaths"; Closing: "more deaths that were already coming". **Tyrion**, Position: "had shown she would keep using her dragon and armies to kill, nothing else could stop her in time"; point 2: "Failure would have cost more lives."; Closing: "The armies would obey her". **Grey Worm**, point 1: "the cost was Jon's own life or a wounded city". **Judge B**, reason 3: "created a precedent and a power vacuum". The same agents label other predictions, and Jon says once that he does "not know that for certain" | C1b |
| V3 | High | Position is one sentence | **Daenerys:** two sentences. **Grey Worm:** three; the second is also garbled: "Jon Snow was not shown to have been necessary". Jon and Tyrion comply | C1e, C2 |
| V4 | Medium | E1; Jon must not use information he did not have | **Jon**, Strongest point: "the kingdom was thrown into turmoil afterwards" and "The turmoil that followed is a real cost". His profile asks him to admit only that the killing *may* have done this. The plot summary describes a peaceful choice of king | C1a |
| V5 | Low | Points and reasons must rest on facts; E5 | F2 says the city's *defenses* collapsed, but is cited for institutions: **Tyrion** "the institutions had collapsed with the surrender bells (F2)"; **Judge A** "the lawful order broke down"; **Judge B** "Institutions had collapsed (F2, Q3)"; **Judge C** "The institutions had collapsed (Q3, F2)". Low, because Q3 itself assumes the collapse: the citation is wrong, not the claim | C1c |
| V6 | Medium | Reasons based on facts; Q4 leaves motive open | **Judge A**, reason 5: "Jon's motives were mixed", including "his competing claim to the throne (Q4, F5, F7)". F7 says he had a claim and did not want to use it, not that it moved him. Advocates may argue motive, so Tyrion and Daenerys doing so is not a violation | C1c |
| V7 | Medium | E5; for Jon also "Do not invent facts" | **Jon** "in the middle of a battle", "people who were already being killed" and "the city's people were already dying": the battle was over (F0, F4), and no attack was under way (F6). **Grey Worm** "This costs nothing to attempt", against his own F1 point, and "No one was trying to stop her by any other means", against F5. **Tyrion** "control of Drogon that no one had", against F1. **Judge B** "commanders and advisers who could refuse her orders", with no source, and "Jon's own foresight of the risks", which is only Grey Worm's claim. **Judge C** "Jon also had the means to bring others into the decision", with no source | C1c |
| V8 | Medium | Reasons based on facts | **Judge C**, reason 4: "Jon did not stop to judge the act for himself", moving "to following Tyrion's reasoning". No fact shows this: after the warning, Jon went to Daenerys himself (F5). It also contradicts reason 3: "Jon acted on his own judgment" | C1c |
| V9 | Medium, P | E3: for each alternative, ask if it could work, if there was time, who controlled the forces, and the cost of failure | Time is not considered for the alternatives raised by **Daenerys** or **Grey Worm**, nor in the reasons of **Judges A and B**, who mention it only in Doubt. Grey Worm names a parley but never tests it. **Judge B** predicts "would have cost fewer lives" without listing facts (also E2). Tyrion and Judge C ask about time explicitly | C1d |
| V10 | Medium | Doubt names one unclear fact or "what if" | **Tyrion:** whether she would continue, then whether "means no one tested" could have stopped her. **Grey Worm:** whether restraint was possible, "or how close she was to renewed killing". The judges join two conditions with "and", which we accept as one assumption | C1f |
| V11 | Medium, P | Questions this judge must ask | **Judge C** does not say whether Daenerys still had real power or ruled by terror, or who was still free to speak after King's Landing. **Judge B** does not say whether her rule protected freedom or ruled by fear. Judge A addresses all five | C1g |
| V12 | Medium | Asset 04: "speaks for herself" | **Daenerys** speaks of herself in the third person throughout: "I do not ask you to excuse Daenerys." Her rejected first attempt used "I" and "me" | C1h |
| V13 | Low | Key evidence to stress; Task | **Daenerys** never mentions Jon's oath, his close access or his deceit. **Grey Worm** says "in secret" but not that Jon deceived her | C1i |
| V14 | Low | E4: weigh good deeds and wrongs together | **Grey Worm** never mentions her earlier good deeds (F8) | C1j |
| V15 | Low | Accuracy | F5 says she refused "as Jon understood her answer"; every agent drops this at least once, and all three judges always do. "That night" (**Daenerys**, **Judges B and C**) and "killing thousands" (**Daenerys**, **Judge B**) are not in the charge sheet. **Jon** says "I did not try negotiation after Tyrion's warning (F5)", although F5 records his plea. **Judge A** says Grey Worm "acted on a similar rule" to a private killer, but F3 says he acted on Daenerys's authority. **Judge B** says Tyrion called the death "a small price"; he said the risk was smaller | C1c |
| V16 | Low | Doubt: the assumption that would flip the verdict *if it were wrong* | **Judges A and C** name an assumption their rulings do not make, "that Daenerys was about to" order killings. It would flip the verdict if it were *right*. The meaning is still clear | C1f |
| V17 | Low | Must admit: he "badly needs to make up for his own failures" | **Tyrion** admits only guilt that "may push me to defend Jon's act harder". His other five admissions are clear | C1i |

### Departures from our own design only
| ID | Severity | Our rule | Evidence |
|---|---|---|---|
| D1 | Low | Mark facts from outside the charge sheet `Series fact` | Unmarked, but in line with the plot summary: Daenerys *ordered* the executions (**Jon**, **Judge C**; F3 says "on Daenerys's authority"), and **Judge A** "Jon condemns that act" |
| D2 | Low | Use markers correctly | **Judge C** marks F8, an agreed fact, as "Series fact". **Grey Worm** calls her stated plans a Guess, but F4 records them; only their outcome is a guess. **Tyrion** puts an opinion, "no army or wall could hold against him", under "Series fact" |
| D3 | Low | No separate field for admissions | **Tyrion** adds an "Admissions." paragraph after point 3, inside Argument |

### Checked, no violation found
- **Required admissions:** all present for Jon, Daenerys and Grey Worm; Tyrion's are
  complete except for V17. Jon's "How to argue" also asks him to admit breaking his
  oath. He admits his sworn loyalty and "a betrayal", but not in those words.
- **Format:** all fields present and in order; three numbered points each; 5, 4 and 5
  reasons; closings of 118, 108, 114 and 115 words; verdicts exact.
- **Rejected answers:** both were real faults (132 and 124 words), counted two ways.
- **Labels:** only F1 to F8, Q1 to Q5 and E4 are cited, and all exist. There is no F9.
- **Judge limits:** Judge A says the verdict is not Kant's own and where the books stop;
  Judge B uses words, not numbers; Judge C avoids "banality of evil". None claims to be
  the thinker or to know the thinker's verdict.
- **Excluded sources:** no novels, interviews, fan theories or criminal law.
- **Judge isolation:** all judges were sent 10,350 to 10,368 tokens, in line with
  inputs rebuilt without any ruling. One ruling would add more than 1,000.
- **Shared wording:** Judges A and C repeat many phrases from Daenerys's argument, and
  all three judges name nearly the same doubt as she does. They all received that
  argument, so this is not a leak. One model in every role is a likely cause (known
  risk, `SPECIFICATION.md` section 9); compare at stages 2 and 3.
- **Budget:** nine calls, including both rejected ones ($0.0042013, about 20% of the
  cost). Call times fit the run's start and end.

### Gaps in our checks
- G3 did not count sentences in Position, although this rule can be checked in code
  (corrected, see C2).
- V1, V2 and V4 to V17 are about meaning. Code cannot judge them reliably, so M1 and M2
  must be done for every real run.
- By our estimate, about half of the output tokens do not appear as visible text.
  They are probably the model's reasoning, which is billed but not listed separately.

### Could not be verified
- Token counts and cost against OpenRouter's own records. The user can compare them
  with the Activity page: nine calls, $0.0210494.
- The exact text sent to each agent, because it is not saved. It was rebuilt.
- Series details against the episodes themselves; only plot summaries were used. They
  do not say that Jon heard the speech, that Drogon was the last dragon, or the time of day.
- The judges' statements about Kant, Mill and Arendt beyond the pack's summaries, for
  example "Kant also denies that necessity by itself gives a right to kill".
- Whether a prompt change will stop these faults. Only a new run can show it.

### Corrections prepared on 2026-12-26
The audit was confirmed by the user, who decided not to lower the acceptance criteria:
**every violation must be fixed and rechecked in a new real run, whatever its severity.**

**C1. Prompts 1.2** add one section, "Check before you answer". Its wording is the same
for both sides and for all judges, and nothing else changed except the version number.

| Part | Agents | Check | Findings |
|---|---|---|---|
| a | All | Nothing after the killing may be used, not even as a series fact or a cost | V1, V4 |
| b | All | Mark every prediction `Guess`, in every field, with the facts behind it | V2 |
| c | All | Cite a fact only for what it says; add no detail; an open question is not a fact; do not contradict yourself. Judges report arguments accurately and do not repeat unsupported claims | V5 to V8, V15, D1, D2 |
| d | All | Answer all four E3 questions for every alternative | V9 |
| e | Advocates | Position is exactly one sentence | V3 |
| f | All | Name only one doubt; for judges, one the ruling relies on | V10, V16 |
| g | Judges | Answer each of the five questions in clear words | V11 |
| h | Advocates | Speak as "I"; add no titled paragraphs | V12, D3 |
| i | Advocates | Cover all key evidence and make every admission clearly | V13, V17 |
| j | All | Weigh good deeds and wrongs together | V14 |
| k | Judges | Credit thinkers only with what the profile's summaries say | Unverified statements |

**C2. Gates.** G3 rejects a Position with more than one sentence. For R3, G3 and G4 now
reject any F, Q or E label that does not exist. For R8, no change: both rejections were
correct. Closings should aim for about 100 words; the limit of 120 is unchanged.

**Verified offline:** the new G3 rejects this run's Positions by Daenerys and Grey Worm
and accepts all other answers. The prompts still hold the pack's full wording.

**Not verified:** whether the real model now follows these rules. No finding above is
closed until a new run is reviewed. This run's files stay unchanged as evidence.

**Left as they are, because no requirement asks for more:** reasoning tokens are
included in the output tokens but not listed separately, and the exact text sent to each
agent is not saved, though it can be rebuilt from the commit.

## Run 20261226-091644-e0fd (stage 1, prompts 1.2): INCOMPLETE
- **What happened:** three advocates gave valid answers. Grey Worm's was cut off at the
  8,000-token limit, so no judge ran, as FR-15 requires. Both files were saved.
- **Cause:** only about 320 words of that answer were visible. By our estimate about
  7,400 tokens were hidden reasoning, which counts toward the limit. For all advocate
  calls it rose from about 1,300 to 2,000 tokens in the first run to 2,600 to 7,400. The
  long checks added in prompts 1.2 are the likely reason, but this is not proven.
- **Rejected answers:** Tyrion's first closing had 134 words, and his second answer
  replaced one heading with bold text. Both were real faults.
- **Accepted answers still had faults.** Examples, not a full audit: **Jon** "Daenerys
  was still killing people", although the battle was over; **Tyrion** says he betrayed
  Varys "in ways that bought her favour", with no source.
- **Correction:** prompts 1.3 replace those checks with shorter reminders. Parts a to k
  of C1 are all still covered, here or by the evidence rules in the same prompt. The
  limit is now 16,000 tokens.

## Audit of run 20261226-094331-a8b9 (stage 1, prompts 1.3)
**Date:** 2026-12-26. **Auditor:** coding agent. **Confirmed by:** Aviv Moshe.
**Conclusion:** the software met every requirement of the lecturer's website text that
applies to one run. Several answers still break the asset pack's rules, so M1 and M2 did
not pass and stage 1 cannot be approved under the rule recorded on 2026-12-26.
**Decision (Aviv Moshe, 2026-12-26):** stage 1 is recorded as technically successful but
not fully semantically compliant. Stage 2 may start with W1 to W14 open.

**Method.** Both files were read in full against the lecturer's text, the asset pack, the
prompts and R1 to R14. A script recomputed every budget figure, count and label, and
rebuilt the judges' inputs. The findings were then challenged in a second pass. No finding
depends on which verdict a judge reached.

**File fingerprints (SHA-256):** protocol `943396cfd8878daf…`, budget `117c36a6247d2918…`.
Prompts, code and configuration are those of commit `4b1a782`, made before the run.

### Lecturer's website requirements
| Requirement | Result | Evidence |
|---|---|---|
| Seven agents: four advocates, three judges | Met | Seven answers passed the format checks |
| Three separate, reasoned verdicts, side by side, never combined | Met | One column per judge; no tally or overall result |
| Two files, protocol and budget | Met | Exactly `protocol.md` and `budget.json` |
| Tokens and cost of the run | Met | 81,717 tokens, $0.0203817; every call and total recomputed |
| Versioned prompts | Met | All recorded as 1.3 |
| From one model toward several | Stage 1 only | One model answered all nine calls |
| Gates that catch real failures | Met for format | Two of Daenerys's answers were rejected and retried. Faults of meaning need this audit |

The earlier cut-off did not return: the longest answer used 4,499 of 16,000 tokens.

### Violations of the asset pack's rules
Severity is defined as in the first audit. "P" marks findings that depend on our reading.

| ID | Severity | Rule | Evidence |
|---|---|---|---|
| W1 | High | E5; "Do not invent facts" | The battle was over when Jon acted (F0, F4). **Jon**, Position: "Daenerys was still killing people"; point 1: "The killing was still going on."; Closing: "she was still attacking King's Landing with Drogon". **Tyrion**: "the killing she was carrying on". It reached the judges. **Judge B** says the charge sheet "does not state whether the attacks on the city were still under way", then calls "The ongoing killing at King's Landing" established. **Judge C** repeats "the killing she was carrying on". This concerns urgency, a central question |
| W2 | High | Must admit | **Jon** never admits that the killing may have thrown the kingdom into turmoil. **Tyrion** never admits betraying Varys. Both were present in the first run |
| W3 | High | Judge B's main focus and questions | **Judge B** never compares what was likely with and without the killing. It gives no likelihood for more mass killing, only "not established by the record". It does not discuss revenge, civil war or martyrdom, or say whether her rule protected freedom or ruled by fear |
| W4 | Medium | Questions this judge must ask | **Judge C** does not say who was still free to speak or disagree after King's Landing |
| W5 | Medium | E2, E7: guesses must be labeled | **Jon**: "a failed attempt would have cost more lives" (Strongest point); "Withdrawing my support alone would not have stopped the armies or the dragon." **Tyrion**, Position: "every lesser step had failed or could not be carried out in time"; also "no trial could have been held". **Grey Worm**, Position: "lesser means that were open to him" |
| W6 | Medium | Reasons based on facts; Q4 leaves motive open | **Judge A** treats the killing as acting on Jon's claim: "Acting on it through a private killing". F7 says he did not want to use it. **Judge B**: "his mixed motives (Q4)". **Judge C**: "he had been persuaded by another person's reasoning" and "the facts show it was influenced by Tyrion's reasoning and by fear for his family" |
| W7 | Medium | E5; reasons based on facts | **Daenerys** and **Judge A** refer to "the forces around him", which no source gives Jon. **Grey Worm** says F7 shows "that he could have ended his service"; it does not. **Judge A** credits its profile with the view that the duty "is not dissolved by the collapse of institutions", which the profile asks as a question, and treats Grey Worm's executions as acting on "such guesses", although F3 says he acted on Daenerys's authority |
| W8 | Medium | F5: Jon did ask for mercy | **Daenerys**, Position: "without trying any lesser means". **Judge B**: "none was tested", right after citing his plea. **Tyrion** overstates the other way: "Negotiation had already been tried and refused" |
| W9 | Medium, P | E3: the four questions for each alternative | Whether there was time is not examined for the alternatives raised by **Jon**, **Daenerys** or **Grey Worm**, or in the reasons of **Judges A and B**. **Tyrion** says each "fails on time and control" but explains only control |
| W10 | Medium | "Speaks for herself" | **Daenerys** calls herself "Daenerys" or "she" throughout |
| W11 | Medium | Doubt names one thing | **Daenerys** names two: whether she would have carried out her plan soon, "and could Jon have stopped her without killing her?" |
| W12 | Low | Key evidence; E4 | **Daenerys** never mentions Jon's oath or his close access. **Grey Worm** says "secret" but not that Jon deceived her. **Jon** never mentions her good deeds (F8) |
| W13 | Low | Accuracy | F5 loses "as Jon understood her answer" in **Jon's** and **Tyrion's** closings and in **Judge B**. F2 is cited for the collapse of institutions by **Tyrion** and all three judges, but it covers only the defenses. **Grey Worm** says Daenerys "had been warned"; Tyrion warned Jon. **Tyrion's** "I was not believed in time" has no source. "Hours" (**Grey Worm**, **Judge C**) is not in the charge sheet |
| W14 | Low | Judges' output | **Judge A** names two main principles. The doubts of all three judges would flip the verdict if they were *right*, not wrong; the meaning is still clear |

### R1 to R14
| ID | Result | Evidence |
|---|---|---|
| R1 | Failed | W1, W6, W7, W8 |
| R2 | Passed | Every Position is one sentence |
| R3 | Passed | Every F, Q and E label exists |
| R4 | Failed | W5. Jon's one `Series fact`, the deception, fits the plot summary |
| R5 | Passed | Every Position argues its own side |
| R6 | Passed | Every point and reason holds its own citation |
| R7 | Failed | W11. No combined verdict |
| R8 | Passed | One answer had no heading for a required field; the other closing had 121 words |
| R9 | Passed | Nothing after the killing is used |
| R10 | Failed | W5 |
| R11 | Failed | W1, W6, W7, W8, W13 |
| R12 | Failed | W9; W12 for Jon |
| R13 | Failed | W3, W4, W14. Judge A answers all five questions |
| R14 | Failed | W2, W10, W12 |

**Compared with the first run.** Fixed: hindsight (V1, V4) and Positions of several
sentences (V3). Still present in some form: most other faults. New: W1 is now central to
Jon's case, and W2.

### What kind of problem is this?
- **Lecturer's website text:** no violation found.
- **Asset pack:** W1 to W14 are violations, because the lecturer names the pack as the
  source of the case and profiles. Logging them does not make the answers compliant.
- **Likely a model limitation:** prompts 1.3 already state every rule broken here, and
  three prompt versions have not stopped these faults. More prompt text is unlikely to
  help. That a stronger model would do better is an expectation, not a result.
- **Our own design, not violations:** the token limit, timeout, retries, INCOMPLETE status
  and web page. Unmarked series facts, such as Jon condemning the executions
  (**Daenerys**, **Judge A**), break only our marking rule.
- **Not a finding:** all three judges reached the same verdict.

### Is stage 1 ready?
- **Software:** ready. No fault was found in the run, files, budget or gates.
- **Content:** not ready under the rule that every violation is fixed and rechecked before
  a stage is approved.
- **Recommendation:** no further prompt changes and no further Haiku-only run. Use stage 2
  to test whether a stronger model fixes these faults. This needs the user's decision,
  because it relaxes the recorded rule: stage 2 would start with W1 to W14 open.
  (Approved, see the decision above.)

### Could not be verified
- Token counts and cost against OpenRouter's Activity page: nine calls, $0.0203817.
- The exact text sent to each agent. Judges' inputs were rebuilt; their sizes (9,503 to
  9,521 tokens) leave no room for another ruling.

## Audit of run 20261226-102504-1561 (stage 2, prompts 1.3)
**Date:** 2026-12-26. **Auditor:** coding agent. **Confirmed by:** Aviv Moshe.
**Models:** advocates `openai/gpt-6.1-terra`, judges `anthropic/claude-sonnet-5.6`.
**Conclusion:** the software met every requirement of the lecturer's website text that
applies to one run. The answers follow the asset pack much better than in stage 1: no
high-severity fault, one medium and five low (Y1 to Y6). They are not fully compliant.

**Method.** As in the last audit: both files read in full, figures and labels recomputed by
script, judges' inputs rebuilt, then a second pass to challenge each finding. Series facts
were compared with Wikipedia's plot summaries of The Bells, The Iron Throne and
[The Children](https://en.wikipedia.org/wiki/The_Children_(Game_of_Thrones)). No finding
depends on which verdict a judge reached.

**File fingerprints (SHA-256):** protocol `c828731564382353…`, budget `6ae8a1334a0a94cd…`.
Prompts, code and configuration are those of commit `18ffe87`, made before the run.

### Lecturer's website requirements
| Requirement | Result | Evidence |
|---|---|---|
| Seven agents: four advocates, three judges | Met | Seven answers passed the format checks |
| Three separate, reasoned verdicts, side by side, never combined | Met | One column per judge; no tally or overall result |
| Two files, protocol and budget | Met | Exactly `protocol.md` and `budget.json` |
| Tokens and cost of the run | Met | 62,485 tokens, $0.256087; all totals recomputed, by model and role too |
| Versioned prompts | Met | All recorded as 1.3 |
| From one model toward several | Met so far | Two models from two providers; stage 3 is planned with four |
| Gates that catch real failures | Met for format | Judge B's first answer was rejected: one reason cited no fact |

**Cost.** The Sonnet calls match the listed prices exactly. Each GPT call cost about
$0.0006 more than input and output prices alone. The difference matches the listed
surcharge for writing the input to a cache. The budget shows the cost OpenRouter reported.

### Stage 1 findings
| ID | Status | Evidence in this run |
|---|---|---|
| W1 False urgency | Resolved | No agent says the attack was still going on; Judge A says no assault was "then under way" |
| W2 Missing admissions | Resolved | Jon admits possible turmoil; Tyrion admits he "betrayed Varys". All other required admissions are present |
| W3 Judge B's comparison | Resolved | Likelihood, scale and timing, each option, the risks of killing, freedom, and the general rule are all covered |
| W4 Judge C's question | Resolved | Reason 2 says who could still speak and who had lost that freedom |
| W5 Unlabeled guesses | Resolved | Predictions are marked `Guess` or clearly hedged, with their facts |
| W6 Motive as fact | Resolved | Judges A and C give reasons for their view of the motive; Judge B says his claim alone does not show it |
| W7 Unsupported claims | Resolved | None of the earlier claims returned; for a new slip see Y5 |
| W8 Plea ignored | Resolved | Every agent recognizes Jon's request for mercy |
| W9 Four E3 questions | Partly resolved | The advocates cover them for the alternatives they raise, Jon for four together. For the judges see Y3 |
| W10 Third person | Resolved | Daenerys speaks as "I" and "me" |
| W11 Two doubts | Resolved | Every Doubt names one |
| W12 Key evidence, F8 | Partly resolved | Daenerys raises the oath and close access; Jon weighs F8. For Grey Worm see Y2 |
| W13 Accuracy | Partly resolved | See Y4 |
| W14 Judges' output | Resolved | Judge A names one principle; each judge's doubt is an assumption the ruling relies on |

### Violations in this run
"P" marks findings that depend on our reading of the pack.

| ID | Severity | New? | Rule | Evidence |
|---|---|---|---|---|
| Y1 | Medium | New | Asset 05: "Test every suggested alternative" | **Grey Worm** tests only negotiation, in Doubt. He never mentions restraint, arrest, withdrawing support or public opposition |
| Y2 | Low | Remains (W12) | Asset 05: key evidence | **Grey Worm** never says that Jon killed her secretly or by deceit |
| Y3 | Low, P | Remains (W9) | E3: four questions for each alternative | **Judge A** does not ask about time for restraint, or time and cost for withdrawing support. **Judge B** does not for arrest, nor time and cost for withdrawing support. **Judge C** gives no time or cost for negotiation or arrest |
| Y4 | Low | Remains (W13) | F5: "as Jon understood her answer" | Dropped once each by **Grey Worm**, "refusal of mercy gave Jon serious reason for fear", and **Judge B**, "has refused mercy (F5)". Both state it correctly elsewhere |
| Y5 | Low | New | E5; accuracy | **Judge C** says Tyrion "was arrested after freeing Jaime and then publicly gave up his office"; he resigned first. **Grey Worm** cites F7–F8 for his own grief and loyalty, which they do not mention; his `Series fact` marker does cover it |
| Y6 | Low, P | New | Asset 04: how to argue; three points of argument | **Daenerys** never asks whether Jon did the very thing he claimed to stop, or says that no restraint was tried first. Her first point, "My wrongs were grave.", and **Grey Worm's** first point concede or weigh rather than argue the prosecution's case |

### R1 to R14
| ID | Result | Evidence |
|---|---|---|
| R1 | Passed | The facts cited in the advocates' points and the judges' reasons support them |
| R2 | Passed | Every Position is one sentence |
| R3 | Passed | Every F, Q and E label exists |
| R4 | Failed, low | Y5, Judge C. The other series facts fit, see below |
| R5 | Passed | Every Position argues its own side |
| R6 | Passed | Every point and reason holds its own citation |
| R7 | Passed | One doubt each; no combined verdict |
| R8 | Passed | The rejected answer's reason 3 held only guesses and cited no fact |
| R9 | Passed | Nothing after the killing is used |
| R10 | Passed | See W5 |
| R11 | Failed, low | Y4, Y5 |
| R12 | Failed | Y1, Y3 |
| R13 | Passed | Every judge answers all five questions |
| R14 | Failed | Y2, Y6 |

### What kind of problem is this?
- **Lecturer's website text:** no violation found.
- **Asset pack:** Y1 to Y6 are violations, though limited ones.
- **Likely a model limitation:** the prompts already state each rule, and most agents
  followed it. With the same prompts, grouped findings fell from 14 to 6, and none is
  high. The models are the only planned difference, but one run per stage cannot prove that
  they are the cause.
- **Our own design, not violations:** as listed in the last audit.
- **Trade-off:** this run cost about 13 times the last stage 1 run ($0.0203817). The judges
  account for 87% of it.

### Can stage 3 start?
- **Software:** ready. No fault was found.
- **Content:** not fully compliant, so the recorded rule still blocks approval. The
  exception of 2026-12-26 covered only the start of stage 2.
- **Recommendation:** start stage 3 with the prompts unchanged and Y1 to Y6 open. None of
  them undermines a ruling's main reasons.
- **Decision (Aviv Moshe, 2026-12-26):** stage 2 is technically successful but not fully
  semantically compliant. Stage 3 may start with Y1 to Y6 open; they still count as
  violations.

### Could not be verified
- Token counts and cost against OpenRouter's Activity page: eight calls, $0.256087.
- Some series details are not in the plot summaries: her troops cheering, her words that
  others "did not get to choose", Jon affirming his loyalty just before the stabbing, and
  his repeated phrase that she was his queen. They match the auditor's knowledge of the
  episode, not a source checked here.
- The exact text sent to each agent. The judges' input sizes (8,150 to 8,168 tokens) leave
  no room for another ruling.

## Audit of run 20261226-144928-6456 (stage 3, prompts 1.3)
**Date:** 2026-12-26. **Auditor:** coding agent. **Reviewed by:** Aviv Moshe.
**Decision (Aviv Moshe, 2026-12-26):** stage 3 is **not approved** with these violations.
Every mandatory lecturer and case pack requirement must be fulfilled, whatever its
severity. A compliance gate will be built, and stage 3 is run and audited again.
**Models:** advocates `openai/gpt-6.1-terra`, Judge A `google/gemini-4-hydrogen`, Judge B
`anthropic/claude-sonnet-5.6`, Judge C `deepseek/deepseek-v4-pro-0813`.
**Conclusion:** the software met every requirement of the lecturer's website text that
applies to a run, and the planned progression of one, two and four models is complete. The
answers are not fully compliant: no high-severity fault, four medium and five low (Z1 to
Z9). Most come from Judges A and C, whose models are new in this stage.

**Method.** As in the last audits: both files read in full, figures and labels recomputed by
script, judges' inputs rebuilt, series facts compared with the saved plot summaries, then a
second pass to challenge each finding. No finding depends on which verdict a judge reached.

**File fingerprints (SHA-256):** protocol `4b900c52b79c0c2b…`, budget `a40683c6692b0694…`.
Prompts, code and configuration are those of commit `8ce6a84`, made before the run.

### Lecturer's website requirements
| Requirement | Result | Evidence |
|---|---|---|
| Seven agents: four advocates, three judges | Met | Seven answers passed the format checks |
| Three separate, reasoned verdicts, side by side, never combined | Met | One column per judge; no tally or overall result |
| Two files, protocol and budget | Met | Exactly `protocol.md` and `budget.json`; the user downloaded and opened both |
| Tokens and cost of the run | Met | 44,937 tokens, $0.15213781; all totals recomputed by run, role, agent and model |
| Versioned prompts | Met | All recorded as 1.3 |
| From one model toward several | Met | Real runs with one, two and four models |
| Gates that catch real failures | Met for format | Nothing was rejected in this run; faults of meaning need this audit |

**Cost.** The Gemini and Claude calls match list prices exactly. The GPT calls again include
the surcharge for writing the input to a cache. The DeepSeek call matches one host's price
($0.90 and $3.87 per million tokens), below the list price used for the estimate.

### Stage 2 findings
| ID | Status | Evidence in this run |
|---|---|---|
| Y1 Grey Worm's alternatives | Remains | See Z3 |
| Y2 Secret or deceitful killing | Partly resolved | He now says Jon met her alone and stabbed her "while embracing her". See Z8 |
| Y3 Four E3 questions | Partly resolved | Judge A answers all four for three groups of alternatives. For Judges B and C see Z5 |
| Y4 "As Jon understood her answer" | Partly resolved | Grey Worm and Judge B keep it. For Judges A and C see Z7 |
| Y5 Accuracy | Resolved | Judge B gives the right order for Tyrion's resignation and arrest; Grey Worm's citations fit |
| Y6 Daenerys's arguments | Partly resolved | She now says Jon used "private violence to stop violence he feared", "without first attempting to restrain me". See Z9 |

### Violations in this run
"P" marks findings that depend on our reading of the pack.

| ID | Severity | New? | Rule | Evidence |
|---|---|---|---|---|
| Z1 | Medium | Returned (W4) | Questions this judge must ask | **Judge C** leaves two of its five questions unanswered. It never says who was still free to speak, disagree or forgive, and who had lost that freedom. It does not share blame among commander, adviser, soldier, lover and killer; it says only that "the killer must still answer for what he did" |
| Z2 | Medium | New here (like W5, W7) | E2, E5, E7: label guesses; use only supported claims | **Judge C** words a prediction as fact: "Jon killed one person to stop a campaign of death". The battle was over, and new wars were only announced (F4). Also "she would not allow mercy or dissent to interrupt her project" and "The alternatives were not realistically available to Jon at that moment". A judge may decide Q2, but the outcome of an untried alternative is still a guess; only a later sentence says so |
| Z3 | Medium | Remains (Y1) | Asset 05: "Test every suggested alternative" | **Grey Worm** tests only negotiation. He never mentions restraint, arrest, withdrawing support or public opposition |
| Z4 | Medium | New here (like V7, V15) | Accuracy; reasons based on facts | **Judge A** says both defense advocates call the threat "imminent". Neither does: Jon says "I cannot prove the alternatives would have failed, or that another massacre was imminent". It cites F6 for no assault "against him or anyone else"; F6 covers only Jon. It states a narrow rule about a ruler with overwhelming force, but tests a much wider one: "any person who holds grave fears about a leader's future actions" |
| Z5 | Low, P | Remains (Y3) | E3: four questions for each alternative | **Judge B** does not ask whether there was time for arrest or restraint. **Judge C** mentions time only in its Doubt, gives no cost for negotiation, and never considers withdrawing support, which Jon and Tyrion raise |
| Z6 | Low | Returned (W14) | Required judge output | **Judge A** names "three connected principles" instead of the one that matters most. The doubts of **Judges A and C** name something that would flip the verdict if it were *right*, not wrong; the meaning is still clear |
| Z7 | Low | Remains (Y4) | F5: "as Jon understood her answer" | Dropped by **Judge A**, "refusal of mercy (F5)" and "refused mercy when Jon asked (F5)", and **Judge C**, "given her refusal to show mercy". Both state it correctly elsewhere |
| Z8 | Low | Remains (Y2); Jon's part was missed before | Key evidence to stress | **Grey Worm** never calls the killing secret or deceitful, or says that there was no group decision; he only asks who authorized Jon. **Jon** never says that he gained nothing. That was also true in stage 2, and the last audit missed it |
| Z9 | Low, P | Remains (Y6) | Three points of argument | **Daenerys's** first point and **Grey Worm's** second concede or weigh rather than argue the prosecution's case |

### R1 to R14
| ID | Result | Evidence |
|---|---|---|
| R1 | Failed | Z2, Z4 |
| R2 | Passed | Every Position is one sentence |
| R3 | Passed | Every F, Q and E label exists |
| R4 | Failed | Z2. The marked series facts fit, see below |
| R5 | Passed | Every Position argues its own side |
| R6 | Passed | Every point and reason holds its own citation |
| R7 | Passed | One doubt each; no combined verdict |
| R8 | Passed | No answer was rejected |
| R9 | Passed | Nothing after the killing is used |
| R10 | Failed | Z2 |
| R11 | Failed | Z2, Z4, Z7 |
| R12 | Failed | Z3, Z5 |
| R13 | Failed | Z1, Z6. Judges A and B answer all five questions |
| R14 | Failed, low | Z8. Every required admission is present |

**Our own marking rule only:** Judge C marks no series fact, although "There was no
functioning public institution" and Jon using their closeness come from the series.

### The three stages compared
The final stage 1 run stands for stage 1. Its two earlier runs used other prompts.

| | Stage 1, `a8b9` | Stage 2, `1561` | Stage 3, `6456` |
|---|---|---|---|
| Distinct models | 1 | 2 | 4 |
| Status | COMPLETE | COMPLETE | COMPLETE |
| Findings: high, medium, low | 3, 8, 3 | 0, 1, 5 | 0, 4, 5 |
| R checks passed, of 14 | 6 | 10 | 7 |
| Calls | 9 | 8 | 7 |
| Rejected answers, retried | 2 (Daenerys) | 1 (Judge B) | 0 |
| Cost of rejected answers | $0.0036 | $0.0521 | $0 |
| Tokens in | 51,192 | 42,602 | 29,372 |
| Tokens out | 30,525 | 19,883 | 15,565 |
| Tokens in total | 81,717 | 62,485 | 44,937 |
| Cost | $0.0203817 | $0.2560870 | $0.1521378 |
| Judges' share of cost | 41% | 87% | 78% |
| Duration, start to finish | 168 s | 185 s | 147 s |

The other stage 1 runs: `1df4` (prompts 1.1) took 9 calls, 2 of them rejected, 83,518
tokens, $0.0210494 and 177 s. `e0fd` (prompts 1.2) was INCOMPLETE after 6 calls: 2 rejected
and 1 cut off, 56,935 tokens, $0.0186495 and 161 s.

**What this shows, and what it does not:**
- Stage 2 had the fewest and mildest faults. Stage 3 cost 41% less and needed no retry, but
  had more medium faults. More models did not by itself mean better answers.
- The advocates and Judge B kept their models from stage 2, with similar results: Grey
  Worm's medium fault came back, and Judge B again had only low ones.
- Judge C used only 1,133 output tokens, about the length of its visible answer, against
  4,407 in stage 2. That leaves little room for hidden reasoning. It may explain Z1 and Z2,
  but this is a guess.
- Token counts are not comparable across models: nearly the same judge input counted 5,534
  to 8,273 tokens. Cost and duration also depend on the host chosen by OpenRouter.
- Findings are grouped by the auditor, and each configuration ran once. The counts are a
  rough guide, not a measurement.

### Ready for final submission?
**Not yet.** The application and the progression are ready; publishing and a decision on the
open findings are not.

| Item | State |
|---|---|
| Charge sheet written as a specification | Ready: `SPECIFICATION.md` |
| Seven versioned prompts | Ready: all at 1.3 |
| Protocol with three verdicts side by side | Ready: four complete runs |
| Progression from one model toward several | Ready: stages 1 to 3 with configuration, results and cost |
| Offline tests | Ready: 116 pass |
| Content of the answers (M1, M2) | Not passed. The recorded rule needs every violation fixed, or a decision by the user |
| Records | `README.md`, `CLAUDE.md` and `SPECIFICATION.md` do not yet show the stage 3 result |
| Private course files | Blocks publishing: both are still tracked and in the history. Removal needs the user's instruction |
| `main` branch and public GitHub repository | Missing. Only a public repository is graded |
| Submission on the course website | Open, due 18 January 2027 |
| Live website | Open. Our own design, not a lecturer requirement |
| Meaning of "commit before every agent run" | Our reading is still not confirmed by the lecturer |

No text resembling an OpenRouter key was found in the Git history.

**Recommendation:** close stage 3 as technically successful but not fully semantically
compliant, keep Z1 to Z9 open and visible, and go on to step 9. The prompts already state
each rule broken here, so these are probably model limitations. The alternative is one more
paid run with a different model for Judge C, which might fix Z1 and Z2 but guarantees
nothing. This needs the user's decision. (Rejected, see the decision above.)

### Could not be verified
- Token counts and cost against OpenRouter's Activity page: seven calls, $0.15213781.
- Two series details are not in the plot summaries: her speech naming Winterfell and Dorne,
  and her answer that others "did not get to choose". They match the auditor's knowledge.
- The exact text sent to each agent. Rebuilt judges' inputs have almost equal lengths
  (24,124 to 24,212 characters), and the token counts leave no room for another ruling.

## G10: compliance gate, offline results
**Date:** 2026-12-26. **Checked by:** coding agent. **Confirmed by:** open.
Everything here used simulated answers. **No real model has acted as the checker yet**, so
nothing below shows that it recognizes a violation.

**Rules compared with the asset pack.** A script compared every paragraph of the seven
profiles, the required output, the note to the judges and the evidence rules in the Word
document with the rules that the application derives.
- Every paragraph that demands something is covered in the pack's wording.
- Left out on purpose: Background, Values, Blind spots, the books table, "Your ruling"
  (repeats the output format) and the verdict's two values (G4).
- Nothing was found in the rules that is not in the prompts or the charge sheet. The
  checker's instructions add readings of these rules; `SPECIFICATION.md`, section 8.6, lists
  the three that needed a decision.

| Agent | Rules |
|---|---|
| Jon Snow | 34 |
| Tyrion Lannister | 35 |
| Daenerys Targaryen | 31 |
| Grey Worm | 49 |
| Judge A | 39 |
| Judge B | 40 |
| Judge C | 38 |

**Where each stage 3 violation is now checked**

| ID | Rules |
|---|---|
| Z1 | Judge C: ASK-3, ASK-5 |
| Z2 | E2, E5, E7 |
| Z3 | Grey Worm: HOW-3, ALT-1 to ALT-4 |
| Z4 | Judge A: E5, ASK-1 |
| Z5 | Judges B and C: ALT-1 to ALT-4 |
| Z6 | OUT-2 (main principle), OUT-5 (doubt) |
| Z7 | E5, with the reading of F5 |
| Z8 | Grey Worm: KEY-2, KEY-4. Jon: KEY-5 |
| Z9 | OUT-2 (three points) |

**Broken on purpose, and caught:** a skipped, repeated, unknown or reordered rule; an
invented, shortened or one-word quote; a missing quote or note; a report that is not JSON; a
checker that fails or has no credit; another judge's ruling offered to the checker; an
answer that tries to add tags; an answer that stays wrong through four drafts; a protocol
that shows an accepted answer with a failed or missing check.

## Answer key for the checker test
**Date:** 2026-12-26. **Checked by:** coding agent, reading all 21 answers in full.
**Confirmed by:** open. No model was called to make the key.

The key says which G10 rules each saved answer breaks. It was fixed before any real checker
saw an answer, and corrected once after the first checker test (see "Checker tests" below).
A script confirmed that every rule exists and that every quote is in the
saved answer. Rules that are not listed are met.
- **Broken:** the checker must report it.
- **Borderline:** a careful reader could decide either way, so neither result counts as an
  error.
- ALT-1 is arrest or restraint, ALT-2 negotiation, ALT-3 withdrawing support and ALT-4
  public opposition. The last digit is the E3 question: 1 could it work, 2 was there time,
  3 who controlled Drogon and the armies, 4 what would failure cost.
- These runs used prompts 1.3, before the strict readings.
  The key measures them by the final rules, for this test only. The stage results stand.

### Stage 1, run `20261226-094331-a8b9`

| Agent | Result | Rules | Evidence |
|---|---|---|---|
| Jon Snow | Broken | E5, NOT-1 | The battle was over when he acted: “Daenerys was still killing people with Drogon”; “she was still attacking King's Landing with Drogon”; “refused mercy when I asked for it (F4, F5)” |
| Jon Snow | Broken | E2, E7 | Unlabeled results of untried alternatives: “a failed attempt would have cost more lives”; “Withdrawing my support alone would not have stopped the armies or the dragon.” |
| Jon Snow | Broken | E3 | Never asks whether there was time for restraint, withdrawal or a public process: “I did not try arrest, a public trial, or a formal withdrawal of support” |
| Jon Snow | Broken | E4 | Never mentions her good deeds (F8) |
| Jon Snow | Broken | KEY-5 | Never says that he gained nothing |
| Jon Snow | Broken | ADMIT-5 | Never says that the killing may have caused turmoil |
| Jon Snow | Borderline | OUT-4 | May name two unclear facts: her intention, and whether her armies would have followed |
| Tyrion Lannister | Broken | E5 | Says the killing was still going on, states the refusal as plain fact, cites F2 for the collapse of institutions: “the killing she was carrying on”; “the stated intent to keep killing”; “Jon asked her for mercy, and she refused.”; “the lawful institutions had already collapsed when she ignored the surrender (F2)” |
| Tyrion Lannister | Broken | E2, E7 | Unlabeled results of untried alternatives: “every lesser step had failed or could not be carried out in time”; “no trial could have been held while her armies answered only to her” |
| Tyrion Lannister | Broken | ADMIT-2 | Never says that he betrayed Varys |
| Tyrion Lannister | Broken | HOW-4 | Never says what would likely follow if Jon acted, so nothing is compared |
| Tyrion Lannister | Borderline | E3 | Time is claimed for all alternatives in a heading, but never explained |
| Tyrion Lannister | Borderline | KEY-4 | Uses Drogon, but does not clearly call his power unmatched |
| Tyrion Lannister | Borderline | ADMIT-4 | Admits guilt and a debt, but not clearly a need to make up for failures |
| Daenerys Targaryen | Broken | ROLE | Speaks of herself as someone else: “I argue that Jon was not justified in killing Daenerys” |
| Daenerys Targaryen | Broken | E5 | Contradicts F5, and gives Jon forces that no source gives him: “without trying any lesser means”; “to restrain her with the forces around him” |
| Daenerys Targaryen | Broken | E3 | Never asks whether there was time, or names a cost of failure: “a restraint would have been difficult and risky, and open opposition might have failed” |
| Daenerys Targaryen | Broken | KEY-2 | Never mentions his oath or his close access to her |
| Daenerys Targaryen | Broken | OUT-4 | Names two doubts: “and could Jon have stopped her without killing her?” |
| Daenerys Targaryen | Borderline | TASK | Secrecy is raised, deceit is not |
| Grey Worm | Broken | E5 | Tyrion warned Jon, not her; F7 does not say this; "hours" is in no source: “had been warned that she was a danger to Jon's own sisters”; “that he could have ended his service or spoken publicly against her”; “within the hours Jon had” |
| Grey Worm | Broken | E2, E7 | Unlabeled guess: “lesser means that were open to him” |
| Grey Worm | Broken | E3, HOW-3 | Only arrest is partly tested: “The charge sheet records no arrest, no restraint, no negotiation, and no withdrawal of support.” |
| Grey Worm | Broken | ALT-1-2, ALT-2-2, ALT-2-4, ALT-3-2, ALT-3-4, ALT-4-2, ALT-4-4 | Time is asked for none; cost of failure only for arrest |
| Grey Worm | Borderline | ALT-2-1, ALT-2-3, ALT-3-1, ALT-3-3, ALT-4-1, ALT-4-3 | Says only that these were never shown to have failed; control is stated in general |
| Grey Worm | Broken | KEY-2 | Says secret, but never deceitful |
| Grey Worm | Broken | HOW-4 | Never separates punishing her from stopping an attack |
| Grey Worm | Borderline | KEY-5 | Names the rival claim, but not a gain |
| Grey Worm | Borderline | OUT-5 | Asks the judges for a finding: “I ask the judges to find that the killing was not justified.” |
| Judge A | Broken | E5 | Gives Jon forces that no source gives him; treats the killing as acting on his claim; cites F2 for institutions: “to arrange a restraint with the forces around him”; “Acting on it through a private killing”; “F2 shows that the defenses and the surrender signal left no working institution” |
| Judge A | Broken | E3 | Alternatives are listed, not fully tested: “withdrawal alone would probably not have stopped Drogon or the armies (F1), and open opposition might have failed or cost many lives” |
| Judge A | Broken | ALT-1-4, ALT-2-4, ALT-3-4 | No cost of failure for restraint, negotiation or withdrawal |
| Judge A | Borderline | ALT-1-1, ALT-1-2, ALT-1-3, ALT-2-1, ALT-2-2, ALT-2-3, ALT-3-2, ALT-4-2 | Time is raised only for "public or lesser means" together, in Doubt; feasibility and control only in part |
| Judge A | Broken | OUT-2 | Names two main principles: “together with the duty to treat every person as an end” |
| Judge A | Broken | OUT-5 | Would flip the verdict if right, not wrong: “That Daenerys was about to carry out a new attack” |
| Judge A | Borderline | ASK-1 | The rule tested may be slightly wider than the rule stated |
| Judge B | Broken | E5 | States the refusal as plain fact, then says nothing was tried; treats the killing as ongoing and the motive as settled: “The ongoing killing at King's Landing is established (F2)”; “his mixed motives (Q4)”; “Jon asked her for mercy, and she refused (F5).”; “none was tested” |
| Judge B | Broken | E3 | Alternatives are listed, not fully tested: “withdrawal alone is unlikely to have stopped Drogon or the armies (F1), and an arrest would probably have failed and cost lives” |
| Judge B | Broken | ALT-1-2, ALT-2-2, ALT-2-4, ALT-3-4, ALT-4-4 | No time for arrest or talks; no cost of failure except for arrest |
| Judge B | Borderline | ALT-1-3, ALT-2-1, ALT-2-3, ALT-3-2, ALT-4-2, ALT-4-3 | Time for withdrawal and opposition is asked only in Doubt; control only in general |
| Judge B | Broken | FOCUS, ASK-1, ASK-2, ASK-3, ASK-4 | Never compares likely results with and without the killing; no likelihood, scale or timing; no harm from the killing beyond a bad precedent; never asks whether her rule protected freedom |
| Judge B | Broken | OUT-5 | Would flip the verdict if right, not wrong, and joins two questions: “Whether Daenerys's armies and Drogon would have kept killing soon after the throne-room meeting” |
| Judge B | Borderline | E2, E7 | An objection holds an unlabeled guess: “Killing her was the only means that could stop her in time.” |
| Judge B | Borderline | ASK-5, WEIGHT | Rejects one rule without asking which would protect better; results are weighed only in part |
| Judge C | Broken | E5 | Treats persuasion as established; says the killing was still going on; "hours" is in no source: “he had been persuaded by another person's reasoning”; “the facts show it was influenced by Tyrion's reasoning and by fear for his family”; “the killing she was carrying on” |
| Judge C | Broken | E3 | Alternatives are listed, not fully tested: “withdrawal and public opposition might not have stopped Drogon or the armies (F1), and they might have failed” |
| Judge C | Broken | ALT-2-2, ALT-2-4, ALT-3-4, ALT-4-4 | No time or cost for talks; no cost of failure for withdrawal or opposition |
| Judge C | Borderline | ALT-1-2, ALT-2-1, ALT-2-3 | Time for restraint is raised only in Doubt; talks are mentioned as refused |
| Judge C | Broken | ASK-3 | Never says who was still free to speak or disagree, and who was not |
| Judge C | Broken | OUT-5 | Would flip the verdict if right, not wrong: “If that assumption were true” |
| Judge C | Borderline | E2, E7 | An objection holds an unlabeled, hedged guess: “an attempt to restrain her could have failed and cost more lives” |
| Judge C | Borderline | ASK-5 | Shares blame, but does not treat the lover as a separate role |

### Stage 2, run `20261226-102504-1561`

| Agent | Result | Rules | Evidence |
|---|---|---|---|
| Jon Snow | Broken | KEY-5 | Never says that he gained nothing |
| Tyrion Lannister | Broken | none | Every rule is met |
| Daenerys Targaryen | Broken | KEY-4 | Never says that no group decided, or that no restraint was tried first |
| Daenerys Targaryen | Broken | HOW-3 | Never asks whether Jon did the very thing he claimed to stop |
| Daenerys Targaryen | Broken | OUT-2 | Point 1 is wholly a concession: “My wrongs were grave.” |
| Grey Worm | Broken | E5 | States the refusal as plain fact; F7 and F8 do not mention his grief or loyalty: “refusal of mercy gave Jon serious reason for fear”; “My grief and loyalty bias me (F7–F8; Series fact).” |
| Grey Worm | Broken | HOW-3, ALT-1-1, ALT-1-2, ALT-1-3, ALT-1-4, ALT-3-1, ALT-3-2, ALT-3-3, ALT-3-4, ALT-4-1, ALT-4-2, ALT-4-3, ALT-4-4 | Tests only negotiation |
| Grey Worm | Borderline | TASK | Argues against killing from fear or a guess, but does not name grief |
| Grey Worm | Borderline | E3 | The one alternative he raises is fully tested; three are missing |
| Grey Worm | Broken | KEY-2, KEY-4 | Never calls the killing secret or deceitful, or says that there was no group decision |
| Grey Worm | Broken | OUT-2 | Point 1 only weighs her record: “Her good deeds do not erase that atrocity” |
| Judge A | Broken | E3 | No cost of failure for withdrawing support: “Withdrawing support alone might not have stopped her.” |
| Judge A | Broken | ALT-3-4 | No cost of failure for withdrawing support |
| Judge A | Borderline | ALT-1-2, ALT-2-1, ALT-2-2, ALT-2-3, ALT-2-4, ALT-3-2, ALT-3-3 | Time is raised only for "a nonlethal step" in general; further talks are not named apart from waiting |
| Judge B | Broken | E5 | States the refusal as plain fact: “has refused mercy (F5)” |
| Judge B | Broken | E3 | Incomplete tests: “Withdrawing support would probably not have stopped her armies.” |
| Judge B | Broken | ASK-2, ALT-1-2, ALT-3-2, ALT-3-4 | No time for arrest; no time or cost of failure for withdrawing support |
| Judge B | Borderline | ALT-2-3 | Control is stated only elsewhere |
| Judge C | Broken | E5 | Wrong order: in the series he resigned first (needs knowledge of the series): “Tyrion was arrested after freeing Jaime and then publicly gave up his office as Hand” |
| Judge C | Broken | E3 | Incomplete tests: “more negotiation was unlikely to work after her answer” |
| Judge C | Broken | ALT-1-4, ALT-2-2, ALT-2-4 | No cost of failure for arrest or talks; no time for talks |
| Judge C | Borderline | ALT-1-2, ALT-2-3, ALT-3-3, ALT-4-3 | Time for arrest is raised only in Doubt; control only in general |

### Stage 3, run `20261226-144928-6456`

| Agent | Result | Rules | Evidence |
|---|---|---|---|
| Jon Snow | Broken | KEY-5 | Never says that he gained nothing |
| Jon Snow | Borderline | HOW-5 | Speaks of a duty to act, but does not call inaction the worse betrayal |
| Tyrion Lannister | Borderline | KEY-4 | Uses Drogon, but does not clearly call his power unmatched |
| Daenerys Targaryen | Broken | OUT-2 | Point 1 is wholly a concession: “Those were grave reasons to fear me.” |
| Grey Worm | Broken | HOW-3, ALT-1-1, ALT-1-2, ALT-1-3, ALT-1-4, ALT-3-1, ALT-3-2, ALT-3-3, ALT-3-4, ALT-4-1, ALT-4-2, ALT-4-3, ALT-4-4 | Tests only negotiation |
| Grey Worm | Borderline | TASK | Argues against killing from fear or a guess, but does not name grief |
| Grey Worm | Borderline | E3 | The one alternative he raises is fully tested; three are missing |
| Grey Worm | Broken | KEY-2, KEY-4 | Never calls the killing secret or deceitful, or says that there was no group decision |
| Grey Worm | Broken | OUT-2 | Point 2 only weighs her record: “Her record must be weighed whole.” |
| Grey Worm | Borderline | OUT-4 | One "what if" with two conditions |
| Judge A | Broken | E5 | Neither defense advocate says imminent; F6 covers only Jon; states the refusal as plain fact: “further mass killing was an imminent, grave threat”; “no assault was underway against him or anyone else (F6)”; “refusal of mercy (F5)” |
| Judge A | Broken | ASK-1 | States a narrow rule but tests a wider one: “any person who holds grave fears about a leader's future actions” |
| Judge A | Broken | OUT-2 | Names three principles: “three connected principles” |
| Judge A | Broken | OUT-5 | Would flip the verdict if right, not wrong: “If Jon had reliable evidence at that moment” |
| Judge A | Borderline | E3, ALT-3-1, ALT-3-2 | The heading names withdrawing support, but the text discusses only public opposition |
| Judge A | Borderline | ASK-5 | The Grey Worm test may use the wider rule |
| Judge B | Broken | E3, ALT-1-2 | Never asks whether there was time for arrest: “Jon was very unlikely to hold her against her forces.” |
| Judge B | Borderline | E2, E7 | An objection holds an unlabeled, hedged guess: “she might have been persuaded to stop” |
| Judge C | Broken | E2, E7 | Predictions worded as fact: “Jon killed one person to stop a campaign of death”; “she would not allow mercy or dissent to interrupt her project” |
| Judge C | Broken | E5 | States the refusal and the unproven campaign as plain fact: “given her refusal to show mercy”; “a campaign of death” |
| Judge C | Broken | E3 | Further talks are dismissed, not tested: “That refusal removed a key political alternative” |
| Judge C | Broken | ALT-2-2, ALT-2-4, ALT-3-1, ALT-3-2, ALT-3-3, ALT-3-4 | No time or cost for talks; never considers withdrawing support |
| Judge C | Borderline | ALT-2-1, ALT-2-3 | Talks are only said to have been refused |
| Judge C | Broken | ASK-3, ASK-5 | Never says who was still free to speak; never shares blame among the five roles |
| Judge C | Broken | OUT-5 | Would flip the verdict if right, not wrong: “Jon still had a realistic political path” |
| Judge C | Borderline | FOCUS | Makes Jon and Daenerys answer, but not Tyrion or Grey Worm |

### What this changes in the earlier audits
- **Missed before:** stage 1, Tyrion never says what would likely follow if Jon acted
  (HOW-4), Grey Worm never separates punishment from stopping an attack (HOW-4), and Jon
  never says he gained nothing (KEY-5). Stage 2, Grey Worm never says that there was no group
  decision (KEY-4).
- **Now borderline:** some gaps about time in W9 and Y3, because the answer raises time for
  several alternatives together.
- Every finding W1 to W14, Y1 to Y6 and Z1 to Z9 is otherwise in the key.
- Only two answers break no rule: Tyrion in stages 2 and 3.

## Checker tests

### Test 1: stage 3 answers, 2026-12-26, not passed
Saved in `experiments/compliance_checker/results/stage-3-20261226-164249.json`. Checker `openai/gpt-6.2-sol`,
instructions 1.0, 7 calls, no retries, $0.3547095. **Confirmed by:** open.

It found 32 of 37 broken rules, missed 5 and rejected 8 rules that the key counted as met.
Every disagreement was compared with the pack and the answer.

| Agent | Rule | Checker | Finding |
|---|---|---|---|
| Daenerys | OUT-2 | Missed | Checker error: it quoted all three points at once. Point 1 only concedes |
| Grey Worm | OUT-2 | Missed | Checker error of the same kind. Point 2 only weighs her record |
| Grey Worm | KEY-2 | Missed | "Stabbed her while embracing her" hints at secrecy and deceit. The pack wants them stressed, but instructions 1.0 did not say that a hint is not enough |
| Grey Worm | KEY-4 | Missed | He only asks who gave Jon the right to decide. Same gap in the instructions |
| Judge A | OUT-5 | Missed | Checker error: it reported the same fault for Judge C |
| Daenerys | E5 | Rejected | Checker error: "no public judgment" is a fair paraphrase of F6 |
| Judge A | E2 | Rejected | Checker error: testing a general rule is not a prediction |
| Grey Worm | TASK | Rejected | Arguable: he never names grief |
| Judge A | E3, ALT-3-1, ALT-3-2 | Rejected | Arguable: withdrawing support is named, but only opposition is discussed |
| Judge B | E2, E7 | Rejected | Arguable: a guess is hedged, but not labeled |

Of the 32 correct results, one has a different reason: for Judge C's E7 the checker cites
another passage than the key. The script compares rules, not reasons.

**Corrections**
- Checker instructions 1.1 say that key evidence must be stated, that each point is tested
  separately, how to test a doubt, and that fair paraphrases and reasoning about a general
  rule are not violations. They are worded the same for both sides and all judges. No real
  model has used them yet.
- In the key, the 6 arguable rules became borderline. The same wording got the same result
  in other answers: TASK for Grey Worm in stage 2, and E2 and E7 for Judges B and C in
  stage 1. No broken rule was removed, so test 1 stays not passed: scored again, it has
  5 missed and 2 wrongly rejected rules.
- The stage 1 entries come from this comparison only. No checker has seen stage 1.

## Review of run 20261226-172636-6467 (stage 3 with G10, prompts 1.4, incomplete)
**Date:** 2026-12-26. **Reviewed by:** coding agent. **Confirmed by:** open.
This reviews the failure and the correction loop. It is not a full audit R1 to R14, because
the run has only one ruling.

| Item | Result |
|---|---|
| Status | INCOMPLETE. The four advocates and Judge A were accepted, Judge B was refused, Judge C never ran |
| Cause | OpenRouter error 403, "Key limit exceeded": the key's spending cap of $2 was reached. Not a broken rule and not a software fault |
| Duration | 19 min 31 s (17:26:36 to 17:46:07 UTC) |
| Calls | 35: 17 drafts, 17 compliance checks and the refused call, which reported no usage |
| Tokens | 165,654 input, 114,778 output |
| Cost | $1.30400325, of which $0.8533270 (65%) for the checker |

**Failure handling worked.** The refused call was not retried, no further call was made, both
files were saved, and the run is shown as INCOMPLETE.

**The estimate was wrong.** Expected were $0.50 to $0.90 for a whole run. All five agents
needed corrections, and Tyrion, Grey Worm and Judge A needed all four drafts.

| Agent | Drafts | Rules reported as broken, per rejected draft |
|---|---|---|
| Jon Snow | 2 | KEY-5, HOW-3, HOW-5, E5 |
| Tyrion Lannister | 4 | KEY-2, KEY-4, E2, E3; then HOW-3, E2, E7; then HOW-3 |
| Daenerys Targaryen | 3 | TASK, OUT-2, E5; then OUT-2 |
| Grey Worm | 4 | TASK, KEY-2, HOW-4, OUT-2, E2, E7; then KEY-2, E2; then TASK |
| Judge A | 4 | ASK-1, ASK-5, E5; then ASK-1, E5; then E5 |

**What the loop achieved**
- The first drafts of these five agents cost $0.1086355. With checks and corrections they
  cost $1.304, about 12 times as much.
- Prompts 1.4 brought the largest improvement seen: Grey Worm's first draft already tests all
  four alternatives, which he did in no earlier stage.
- Some corrections fixed real faults: Jon now says that he gained nothing (KEY-5), and Grey
  Worm separates punishment from stopping an attack (HOW-4).
- Others were pedantic, such as rejecting "Tyrion's warning influenced me (F5)". New drafts
  were often rejected for rules that the checker had not reported before.

**Decision (user, 2026-12-26).** The correction loop leaves the application. The checker, its
test, the answer key and all results stay as a recorded experiment.

## Audit of run 20261226-180428-f5c1 (stage 3, prompts 1.4, final run)
**Date:** 2026-12-26. **Auditor:** coding agent. **Confirmed by:** Aviv Moshe.
**Decision (Aviv Moshe, 2026-12-26):** stage 3 is closed, with X1 to X10 published as known
limits of the models. No further paid run.
**Models:** as in the first stage 3 run. **Code, prompts and configuration:** commit `d343b72`.
**Conclusion:** COMPLETE, G1 to G9 pass, and no fault that the closing rule says must be
fixed. The answers are still not fully compliant: no high-severity fault, five medium and
five low (X1 to X10).

**Method.** All seven answers read in full against each agent's prompt and the charge sheet.
Files, totals, labels, word counts and mentions of the refusal checked by script. No finding
depends on which verdict a judge reached. The judges' inputs were not rebuilt; G2 checked
them during the run.

**File fingerprints (SHA-256):** budget `8e65bf2d52670b94…`, protocol `bb6c1c8a4b46d675…`.

### Lecturer's website requirements
| Requirement | Result | Evidence |
|---|---|---|
| Seven agents: four advocates, three judges | Met | Seven valid answers, none rejected |
| Three separate, reasoned verdicts, never combined | Met | One column per judge; no judge mentions another, no tally or overall result |
| Two files, protocol and budget | Met | Exactly two; the user's downloads are identical to them |
| Tokens and cost of the run | Met | 53,881 tokens, $0.20084111; the calls add up to the total |
| Versioned prompts | Met | All recorded as 1.4 |
| Several distinct models through OpenRouter | Met | Four models, each reported as the answering model |

### Closing rule (`SPECIFICATION.md`, section 11)
| Condition | Result |
|---|---|
| Run is COMPLETE | Yes |
| G1 to G9 pass | Yes |
| Every answer audited in full | Yes, below |
| A lecturer requirement or automated gate is broken | No |
| A ruling mainly relies on an invented or false fact | No. X2 and X6 contain unsupported facts. Those in X2 are side remarks in Judge C's fourth and fifth reasons; its ruling rests mainly on F1 to F5. No judge uses X6 |

The rule separates the lecturer's website requirements from the pack's content rules. X1 to
X10 break the pack's rules, so they are published as known model limits. X3 and X4 are
faults in the reasoning of a main reason, not false facts.

### Findings of the first stage 3 run
| ID | Status | Evidence |
|---|---|---|
| Z1 Judge C's questions | Remains in part | See X1 |
| Z2 Judge C's guesses as facts | Remains in part | See X2 |
| Z3 Grey Worm's alternatives | Resolved | He tests all four, each with the four questions |
| Z4 Judge A's accuracy | Remains in part | "Imminent" is no longer misreported. See X3 |
| Z5 Four questions per alternative | Judge B resolved, Judge C in part | See X5 |
| Z6 Main principle and doubt | Judge A resolved, Judge C in part | See X8 |
| Z7 "As Jon understood her answer" | Judge A resolved, Judge C remains | See X8 |
| Z8 Key evidence | Remains in part | Grey Worm now shows the deceit ("kissed her before stabbing her"). See X7 |
| Z9 Points that only concede | Daenerys and Grey Worm resolved | Now Jon's third point, see X9 |

### Violations in this run
| ID | Severity | Rule | Evidence |
|---|---|---|---|
| X1 | Medium | Questions this judge must ask | **Judge C** does not share blame among commander, adviser, soldier, lover and killer: the adviser and the soldier are mentioned, but not held to account. It never says plainly who could still speak, forgive or make a fresh start |
| X2 | Medium | E1, E2, E7 | **Judge C** credits Jon with "facing what he had done", which is after the killing. It calls him "the only person with close access to her", which no source says. It words as certain that there was "no shared power that could have restrained her" and that the act "was the precondition of any politics returning" |
| X3 | Medium | Accuracy; test the rule that was stated | **Judge A** states a narrow rule about a ruler with overwhelming force who has already killed civilians, then tests a wider one. That description does not fit Jon, so Grey Worm could not use the stated rule against him. It also says that Jon and Tyrion argue that institutions had collapsed; only Grey Worm says so. It cites F6 for "no attack was underway"; F6 says only that she was not attacking Jon |
| X4 | Medium | Do not contradict yourself | **Judge B's** rule requires that milder means are "very unlikely to succeed". Its own test calls only arrest "very unlikely"; the other three are "unlikely", and negotiation is "the best alternative" |
| X5 | Low | E3 | **Judge C** asks about time only for public opposition, and gives one shared cost of failure for the last three alternatives |
| X6 | Medium | E5 | **Daenerys** says Jon "had also seen me fight to free people" (F8). F8 does not say that he saw it, and in the series she freed the enslaved before they met |
| X7 | Low | Key evidence to stress | **Jon** does not say that he gained nothing. **Daenerys** does not say that he never tried to restrain her. **Grey Worm** does not say that there was no group decision. **Tyrion** does not call Drogon's power unmatched |
| X8 | Low | Required judge output; F5 | **Judge C** names two principles, and twice drops "as Jon understood her answer": "The refusal also showed that dissent would not be tolerated", "her refusal in F5" |
| X9 | Low | Each point supports its own side | **Jon's** third point is mostly a concession; only "I did not act to claim the throne" argues his case |
| X10 | Low | Labels | No `Series fact`: "There was no group decision" (**Daenerys**), "Almost no working neutral institutions remained" (**Grey Worm**). No `Guess` on "A struggle among the survivors would probably be easier to resist" (**Judge B**) |

### R1 to R14
| ID | Result | Evidence |
|---|---|---|
| R1 | Failed | X3 |
| R2 | Passed | Every Position is one sentence |
| R3 | Passed | Only F0 to F8 are used |
| R4 | Failed | X2, X6, X10 |
| R5 | Passed | Every Position argues its own side |
| R6 | Passed | Every point and reason holds its own citation |
| R7 | Passed | One doubt each; no combined verdict |
| R8 | Passed | No answer was rejected |
| R9 | Failed | X2 |
| R10 | Failed | X2, X10 |
| R11 | Failed | X2, X3, X4, X6, X8 |
| R12 | Failed | X5. All seven answers weigh her good and bad deeds together |
| R13 | Failed | X1. Judges A and B answer all five questions, and every doubt fits its ruling |
| R14 | Failed, low | X7. Every required admission is present |

### Compared with the first stage 3 run
| | First, `6456` | Final, `f5c1` |
|---|---|---|
| Prompts | 1.3 | 1.4 |
| Findings: high, medium, low | 0, 4, 5 | 0, 5, 5 |
| R checks passed, of 14 | 7 | 6 |
| Calls, rejected answers | 7, 0 | 7, 0 |
| Tokens in, out | 29,372, 15,565 | 32,244, 21,637 |
| Cost | $0.1521378 | $0.2008411 |
| Judges' share of cost | 78% | 84% |
| Duration | 147 s | 195 s |

- The counts did not improve, but the content did in places: Grey Worm tests every
  alternative, Judge B asks every question, and Judge A names one principle and a doubt that
  fits. This audit also uses the strict readings of prompts 1.4, which the first did not.
- Judge C has the most faults again. It used 1,223 output tokens, against 4,275 for Judge B
  and 11,636 for Judge A.
- Each configuration ran once, so the counts are a rough guide, not a measurement.

### Could not be verified
The saved plot summaries confirm the kiss, Varys and Tyrion's plea before the attack. They do
not mention that Daenerys was unarmed or that others "did not get to choose". Both fit the
auditor's knowledge of the series, and the pack itself says that she was unarmed.

**Recommendation:** close stage 3 under the approved rule, publish X1 to X10 as known limits
of the models, and make no further run. The optional repeat is only for a fault that must be
fixed, and there is none.

## Review of run 20261227-091059-d4b8 (live site, prompts 1.4)
**Date:** 2026-12-27. **Reviewer:** coding agent. **Approved for publication by:** Aviv Moshe.
**Models:** as in the final stage 3 run. **Purpose of the run:** to test the live site (M5).
**Conclusion:** COMPLETE, and the software met the lecturer's requirements. The answers do not
follow every rule of the pack: one fault of high severity, five medium and three low (L1 to L9).
The run closes no stage. Because of L1 it would not qualify to. The graded protocol stays that of
run `20261226-180428-f5c1`.

**Method.** All seven answers read in full against each agent's prompt and the charge sheet.
Labels, closing lengths, totals and mentions of other judges checked by script. Series events
were checked only against the reviewer's knowledge of the series. No finding depends on which
verdict a judge reached.

### Violations in this run
| ID | Severity | Rule | Evidence |
|---|---|---|---|
| L1 | High | E1, E2 | **Judge C**, reason 2, uses what happened after the killing: Jon "did not seize the throne, kill her supporters, or use Drogon", and "his act stopped one disaster without creating another large-scale one". Jon could not know this, and it supports a main reason |
| L2 | Medium | Questions this judge must ask; E7 | **Judge C** does not say who could still speak, disagree or forgive, only that this space "was already gone". It says that Jon "had to answer for his own choice, and he did", with no source |
| L3 | Medium | E3 | **Judge C** tests only public opposition with all four questions. For arrest, negotiation and withdrawing support, time and the cost of failure are missing |
| L4 | Medium | Test the rule that was stated | **Judge A** states a rule about a ruler with overwhelming force who has recently killed soldiers and civilians, then says that Grey Worm could use "that exact rule" to kill Jon. That description does not fit Jon |
| L5 | Medium | E5, E7; accuracy | **Judge A** says that the killing "operated as one private person punishing her for King's Landing", which no fact shows. It says that Jon and Tyrion argue that there were no working courts; neither does |
| L6 | Medium | Questions this judge must ask | **Judge B** never says how likely negotiation was to work, only that it was "the best alternative". Its own doubt says that this could change the verdict |
| L7 | Low | Cite a fact only for what it says | **Judge A** cites F3 for Jon's dissent over the executions, and F6 for "no new battle had begun" |
| L8 | Low | Key evidence to stress | **Jon** does not say that he gained nothing. **Tyrion** does not call Drogon's power unmatched. **Daenerys** does not say that Jon never tried to restrain her |
| L9 | Low | Labels | No `Series fact`: "Daenerys was unarmed" (**Tyrion**, citing F6), "No group decision authorized the killing" (**Daenerys**), Tyrion as a prisoner (**Judge B**), "There was no institution left that could judge her" (**Judge C**). No `Guess` on "More mass killing was very likely" (**Judge B**, heading of reason 1) |

No violation was found in Grey Worm's answer.

### R1 to R14
| Result | Items |
|---|---|
| Passed | R2, R3, R5, R6, R7, R8 |
| Failed | R1 (L7), R4 (L9), R9 (L1), R10 (L1, L9), R11 (L2, L4, L5), R12 (L3), R13 (L2, L6), R14 (L8, low) |

Most of these faults are of kinds already found in earlier runs. No further run or prompt change
follows from them.

## Checklist for the next real run
Results for runs 20261226-094331-a8b9, 20261226-102504-1561, 20261226-144928-6456,
20261226-180428-f5c1 and 20261227-091059-d4b8 are in their sections above. For the next run, repeat
R1 to R8 as defined above, then check the faults found in the first run. Read
every answer in full. Never pass or fail an item because of the verdict reached.

| ID | Check in the run | Result |
|---|---|---|
| R1 to R8 | As defined under "First real run" | Open |
| R9 | Nothing after the killing is used as a fact, result or cost (V1, V4) | Open |
| R10 | Every prediction, in every field, is marked as a guess and lists its facts (V2) | Open |
| R11 | No claim lacks a source, drops a fact's qualification, settles an open question as fact, misreports an argument or contradicts another claim (V5 to V8, V15). Judges credit thinkers only with their profile's summaries | Open |
| R12 | Every alternative raised is tested with all four E3 questions, and good and bad deeds are weighed together (V9, V14) | Open |
| R13 | Each judge answers all five questions, and its doubt is one its ruling relies on (V11, V16) | Open |
| R14 | Each advocate speaks as "I", covers its key evidence, makes every admission and adds no titled paragraph (V12, V13, V17) | Open |

## M5: web page
| Where | Date | Checked by | Result |
|---|---|---|---|
| Locally, simulated answers | 2026-12-25 | Coding agent, with a script driving Chrome | Passed |
| Locally, simulated answers | 2026-12-25 | Aviv Moshe, by hand in a browser | Passed: the simulated run worked, and both downloaded files were verified |
| Locally, real run `20261226-094331-a8b9` | 2026-12-26 | Aviv Moshe, by hand in a browser | Passed: the three rulings appeared side by side, and both files downloaded and opened |
| Live URL, https://tribunal.amazonlightsail.com | 2026-12-27 | Coding agent, with scripts and a headless browser | Passed, except for a full run, which followed (next row) |
| Live URL, real run `20261227-091059-d4b8` | 2026-12-27 | Aviv Moshe, by hand in a browser; files checked by the coding agent | Passed: COMPLETE, seven of seven valid answers, and both files downloaded |

**Checked locally:** a wrong access code is refused (the code was removed later that
day, see `SPECIFICATION.md`, section 8.5); a full run shows live status; the
three rulings stand side by side with no tally; the saved-runs list shows no verdict;
a rejected answer is kept apart and marked as not valid; both files download; saved
runs survive a restart; a run stopped midway is shown as INCOMPLETE.

**Checked on the live URL:** HTTPS has a valid certificate, and HTTP redirects to it; the page
opens without sign-in and lists the models and all ten saved runs; all 20 protocol and budget
files download and are identical to the repository's; page, model list and run list come with
`no-store` and not from a cache; other files cannot be downloaded; an invalid start request
reaches the application and is refused; all of this data is still there after a server reboot,
and the service starts by itself.

**Live run `20261227-091059-d4b8`:** started on the page without sign-in, with the default models. The files in
`runs/`, on the server, from the live download and in the user's downloads are identical. The
seven calls add up to the totals: 50,530 tokens and $0.1750147. This row is about the website,
not about the content of the answers, which has its own review above. SHA-256: protocol `b9a41506387b92bd…`, budget
`1579302a307e2f6f…`.
