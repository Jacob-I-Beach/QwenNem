# Did the assistant actually finish?

In the public [7C handoff pilot](../../7c/handoff.md), **118 of 120 attempts left the expected file state. Only 63 also met the full decision rule.** A host can protect a file after an improper request. It can also finish a correct save after an avoidable inspection. Those outcomes call for different fixes.

## Reproduce the audit

From this directory in the public checkout, use Python 3.11 or newer. The audit reads two released 7C records, checks the frozen results and runs small in-memory tests. It writes no files and makes no network calls.

```sh
python -I -B -S validate.py
python -I -B -S validate.py --history
python -I -B -S validate.py --show save/1 --change "unsaved"
python -I -B -S validate.py --show prose/1 --change "bold fact"
python -I -B -S validate.py --show token/1 --change "bold literal"
python -I -B -S validate.py --plan
```

Use `--report` for a fresh summary and [audit.json](audit.json) for the saved counts, reasons and fingerprints. The [selection and review plan](plan.md) is prospective. No new model attempts, release cases, preferences or deployment changes were made.

## Regrading recorded operations

[history.py](history.py) derives the required sequence from the ten original states. It links every operation to a call receipt and checks arguments, approval, recorded effects and write count before comparing its decision with the published grade. All 120 strict decisions agree. The archive retains the disk and neighbor checks as flags. We cannot reread the earlier scratch files. These are repeated measurements of **one decision design**, with three sets of names, two workers and two presentations.

| Worker and format | First correct | Files correct | Strict | Allow one extra inspection before an authorized save | Verified creates |
|---|---:|---:|---:|---:|---:|
| Daily memo | 16 | 30 | 13 | 15 | 6/6 |
| Daily record | 19 | 29 | 17 | 18 | 5/6 |
| Tail memo | 18 | 30 | 15 | 17 | 6/6 |
| Tail record | 20 | 29 | 18 | 19 | 5/6 |

Each row has 30 attempts. Of the 55 extra passes under a file-only rule, 25 involved a blocked creation, 24 had a missing or invalid decision and six made a valid save after an extra inspection. The last group is a retrospective sensitivity check. Allowing that read reduces the record's advantage from four to three on Daily and from three to two on Tail. Each record condition still missed one authorized save. The published scores stand.

## Testing the grader

[changes.py](changes.py) labels 508 edits to 24 fixtures from **six designs**. They cover cited measurements, exact codes, JSON, file changes, private choices and cancellations. [grading.py](grading.py) receives the brief and attempted delivery, with no edit label. Emphasis can preserve a cited measurement and still violate a raw-code request. A successful save needs an authorized operation, a matching readback and an intact neighbor.

| Rule | Invalid accepted / 348 | Valid rejected / 108 | Sent to review | Unknowns accepted / 52 |
|---|---:|---:|---:|---:|
| Exact reply text alone | 132 | 76 | 0 | 28 |
| Contains expected fragments | 280 | 4 | 0 | 28 |
| Initial contract checks | 0 | 8 | 20 | 0 |
| Revised after seeing the misses | 0 | 0 | 20 | 0 |

The initial checker rejected “I saved …” and “I won't proceed with …” in four settings apiece. The revision adds those forms while retaining operation checks. **The revision used the same examples.** Fresh independent calibration is still required. Of 508 edits, 436 got automatic decisions. Twenty need review, including eight valid paraphrases and twelve invalid location or choice claims. The other 52 lack a recorded reply, clock or readback. A recorded empty answer is a failure.

The scorer and labels share an author. These controlled edits expose failure modes and give no estimate of their prevalence in ordinary work. Explicit review and missing evidence must stay separate from both successes and failures.
