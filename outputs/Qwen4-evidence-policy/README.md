# Evidence and reasoning on an 8 GB RTX 4060

Use [the report](report.md) for the main conclusions or open [the offline explorer](explorer.html) and select a project. The explorer compares three reasoning policies, then separates the reader, progress feedback, file scope, fixed replays and pricing checks. The independent answer check has its own [graded evidence](resolution/review.json).

## Verification

Extract the study kit into a folder and run `python -I -B -S verify22.py` there with a regular Python 3.10+ installation. The audit reads the extracted files and verifies recorded inputs, checksums, request usage, placement reports, grade totals and service restoration without starting a model. It does not independently regrade natural language, prove external authenticity or reproduce the inference run. The bundled research source is a record of the live experiment, with dependencies and paths tied to its original environment. Only the offline verifier is intended to run from this copy.

| Record | Contents |
|---|---|
| [Study plan](protocol.json), [methods](methods.md), [inputs](input.json), [criteria](criteria.json) | New project conditions and what counted as a delivery. |
| [Results](results.json), [CSV](attempts.csv), [first differences](prefixes.json) | Review, measurements, disagreements and pairs with different actions before any intervention. |
| [Worker 1](worker-0.json), [2](worker-1.json), [3](worker-2.json), [4](worker-3.json), [5](worker-4.json), [6](worker-5.json) | Original actions, saved files, engine receipts, initial masks, primer and stop records. [Deadline recovery](boundary-3.json) explains the client/server timing mismatch. |
| [New controls](diagnosis/protocol.json), [fixed runs](diagnosis/replays.json), [pricing packets](diagnosis/packet.json), [grades](diagnosis/results.json) | Post-primary checks with fixed expert placement. Replays are exposed examples. |
| [Evidence resolution](resolution/protocol.json), [observations](resolution/data.json), [review](resolution/review.json) | Isolated answer or continue decisions, including negative and changed cases. |
| [Previous audit and public facts](origin.md), [public numeric control](public-control.json) | Why this trial was necessary. Original personal transcripts and user media stay outside this kit. |
| [Additional stress tests](stress.json), [repetition observer](repetition.json), [teacher candidates](development.json) | Failure analysis. None of these are human preference pairs. |
| [Preflight](preflight.json), [postflight](postflight.json), [offline page test](ui.json) | Local conditions, control checkpoint integrity and artifact checks. |

The screen and the live study are different things. The offline explorer does not send requests. The direct-mode, high-mode and selection comparisons used local inference and frozen synthetic evidence. The standalone public control used two public documentation pages on the CPU. The costs in the report include unsuccessful attempts but exclude user response time, external grading and startup.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. [License](LICENSE.md). No new engine or trained model binary is included.
