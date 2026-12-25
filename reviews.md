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
**Status: open.** G3 and G4 check format only, and have been tested only on
sample answers written for the tests. A person must check every item below in the
saved protocol and budget of the first full run. This is part of M1 and M2.

Replace "Open" with "Passed" or "Failed" and the evidence: the agent, the point or
reason, and what was found. Never edit the run's files to make an item pass.

| ID | Check in the run | Why the gates miss it | Result |
|---|---|---|---|
| R1 | Every fact cited in each advocate's three points and each judge's reasons genuinely supports the claim | The gates see only that a label is present | Open |
| R2 | Each advocate's position is one sentence | Sentences are not counted | Open |
| R3 | No answer refers to a fact that does not exist, such as F9. Search all seven answers for every `F` label, and do the same for Q and E labels | A false label is ignored when the same point also cites a real one | Open |
| R4 | Every series fact is marked `Series fact` and really happens in the series; every guess is marked `Guess`, and predictions list their facts | Unmarked or false statements are not detected; a mention of the words "Series fact" is enough for a judge's reason | Open |
| R5 | Each position argues the advocate's own side | The side is not checked | Open |
| R6 | Each point or reason holds its own citation | Text after the last item counts as part of that item, so a citation there can hide a missing one | Open |
| R7 | Each Doubt names only one doubt, and no field holds an extra section or a combined verdict | Smaller headings (`###`) and underlined headings count as ordinary text | Open |
| R8 | Rejected answers in the budget were rejected for real faults, not harmless styling such as an introductory sentence | The checks have not met real model answers yet | Open |

**Before step 7 is approved:**
1. Every item has a recorded result.
2. Every violation of the lecturer's requirements, including the asset pack's
   rules, is fixed and checked again in a new run.
3. For R3 and R8, it is decided whether G3 and G4 should change. If so,
   `SPECIFICATION.md` is updated first.

| Run ID | Date | Reviewer | Violations found | Action taken |
|---|---|---|---|---|
| None yet | | | | |

## M5: web page
| Where | Date | Checked by | Result |
|---|---|---|---|
| Locally, simulated answers | 2026-12-25 | Coding agent, with a script driving Chrome | Passed |
| Locally, simulated answers | 2026-12-25 | Aviv Moshe, by hand in a browser | Passed: the simulated run worked, and both downloaded files were verified |
| Locally, first real run | | | Open |
| Live URL | | | Open |

**Checked locally:** a wrong access code is refused (the code was removed later that
day, see `SPECIFICATION.md`, section 8.5); a full run shows live status; the
three rulings stand side by side with no tally; the saved-runs list shows no verdict;
a rejected answer is kept apart and marked as not valid; both files download; saved
runs survive a restart; a run stopped midway is shown as INCOMPLETE.
