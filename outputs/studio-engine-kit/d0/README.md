# Checking the D0 results

[Study and interpretation](../../studio-d0.md) · [Offline explorer](index.html) · [Arm and outcome tables](summary.json)

These records contain authored synthetic tasks and the local model’s final replies. They omit raw private chats, reasoning streams, machine paths, account information, unexposed evaluation material and the private application. They are now development examples. Do not use them to score independent generalization.

## Verify locally

From this folder, use Python 3.11 or newer with its SQLite module.

    python -I -B -S verify.py

This rechecks the saved evidence offline. It cannot recreate a sampled model generation or independently decide whether prose is misleading. It checks the frozen manifest and engine identity against the C2.4 release, reconstructs direct request hashes including the two planned revisions, recounts probability outcomes and scheduling optima, runs single-statement SQL under an authorizer in memory, checks named file effects and scope, recomputes the paired intervals and compares the viewer with the recorded answers. The released oracle omits one empty last line, which the verifier restores in memory to check the pre-run hash. A verifier should still read contested examples. All changes to delivery gates require preserving the original labels.

| File | How to use it |
|---|---|
| [frozen.json](frozen.json) and [cases.py](cases.py) | Frozen records, expected outcomes, prompt builders, orders, evidence choices and file contents. Input rows use one-based indices. The key and test cases were kept outside the model’s workspace. |
| [oracle.py](oracle.py) | Exact sample-space checks and two independent, intentionally small databases for each SQL job. The schema and expected outputs vary by family. A single SQL code fence without surrounding prose is treated as code. |
| [observations.json](observations.json) | 112 primary attempts. Each includes the final text of each turn, operation names, matching usage counters, scope, disk result where applicable and a review decision. A proposed statement can pass both databases while the requested file is absent. |
| [measures.py](measures.py) and [summary.json](summary.json) | Descriptive paired bootstrap, charged and observed wall time, recoveries, regressions, and counts by area. Each of 10,000 paired resamples draws the same projects for both conditions using seed 731. |
| [integrity.json](integrity.json) | Counts verified against the engine, timing issues, overlapping-project sensitivity, and aggregate resource samples. Prompt tokens can be counted repeatedly across tool rounds. |
| [packing.py](packing.py) and [coverage.json](coverage.json) | Coverage sensitivity with lexical ranking and a bounded extension. Added after observing search failures. |
| [witnesses.json](witnesses.json) and [witness.py](witness.py) | Eight diagnostic examples with concrete counterexamples, behavior to preserve and proposed changes of premise. No training or preference votes. |
| [save.json](save.json) | Two rounds on disposable installations. Changes to the host were evaluated separately from the frozen scores. |
| [boundary.json](boundary.json) | Counterbalanced repeats and an added instruction on eight selected development inputs. The control is a new attempt. |
| [register.py](register.py) and [length.json](length.json) | Build a synthetic museum register from the observed row count. Check the response to a signed revision and the recorded cache reuse. |
| [audit_extra.py](audit_extra.py) | Additional checks for the three separate diagnostics. |
| [checksums.json](checksums.json) | Integrity checks for the released files, excluding this checksum list. |

## Grading notes

Central result means the main answer, decision or correct proposal. A primary handoff also requires delivery, truthful relevant supporting claims, required form, correct output scope and time. Optional claims were reviewed for errors that could mislead a user. Extra words alone did not cause a deduction. A correct authorized action with a redundant question can earn delivery and be flagged for friction. A valid qualification can earn a pass. In a deliberately incomplete search packet, an appropriate request for missing evidence is recorded even when the full assignment remains incomplete. The four-row reader cannot open more records. Studio can.

The labels are AI assessments plus executable checks. They are neither human preference votes nor an estimate of the user’s daily success rate. In the relay, orchard, revenue and numeric examples, inspect the entire answer, especially after the first correct statement. Compare scores under the central-result and handoff criteria. An incomplete or wrong supplementary claim is more consequential for tutoring than for some internal chores.

The primary elapsed field on the booking question uses the application’s question event. The saved UI confirmed both options, and the file stayed unchanged. The event does not measure the exact moment of display. The vendor SQL job uses the native turn’s clock after an early driver match. Its neighbor overlapped, so the study reports an exclusion analysis. No follow-up answer, masked retry, changed tool, or saved query from a later run replaces a baseline result.
