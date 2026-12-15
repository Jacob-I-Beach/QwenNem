# Evidence and reasoning on an 8 GB RTX 4060

Use [the report](../../outputs/Qwen4-evidence-policy/report.md) for the main conclusions or open [the offline explorer](../../outputs/Qwen4-evidence-policy/explorer.html) and select a project. The explorer compares three reasoning policies, then separates the reader, progress feedback, file scope, fixed replays and pricing checks. The independent answer check has its own [graded evidence](../../outputs/Qwen4-evidence-policy/resolution/review.json).

## Verification

Extract the study kit into a folder and run `python -I -B -S verify22.py` there with a regular Python 3.10+ installation. The audit reads the extracted files and verifies recorded inputs, checksums, request usage, placement reports, grade totals and service restoration without starting a model. It does not independently regrade natural language, prove external authenticity or reproduce the inference run. The bundled research source is a record of the live experiment, with dependencies and paths tied to its original environment. Only the offline verifier is intended to run from this copy.

| Record | Contents |
|---|---|
| [Study plan](../../outputs/Qwen4-evidence-policy/protocol.json), [methods](methods.md), [inputs](../../outputs/Qwen4-evidence-policy/input.json), [criteria](../../outputs/Qwen4-evidence-policy/criteria.json) | New project conditions and what counted as a delivery. |
| [Results](../../outputs/Qwen4-evidence-policy/results.json), [CSV](../../outputs/Qwen4-evidence-policy/attempts.csv), [first differences](../../outputs/Qwen4-evidence-policy/prefixes.json) | Review, measurements, disagreements and pairs with different actions before any intervention. |
| [Worker 1](../../outputs/Qwen4-evidence-policy/worker-0.json), [2](../../outputs/Qwen4-evidence-policy/worker-1.json), [3](../../outputs/Qwen4-evidence-policy/worker-2.json), [4](../../outputs/Qwen4-evidence-policy/worker-3.json), [5](../../outputs/Qwen4-evidence-policy/worker-4.json), [6](../../outputs/Qwen4-evidence-policy/worker-5.json) | Original actions, saved files, engine receipts, initial masks, primer and stop records. [Deadline recovery](../../outputs/Qwen4-evidence-policy/boundary-3.json) explains the client/server timing mismatch. |
| [New controls](../../outputs/Qwen4-evidence-policy/diagnosis/protocol.json), [fixed runs](../../outputs/Qwen4-evidence-policy/diagnosis/replays.json), [pricing packets](../../outputs/Qwen4-evidence-policy/diagnosis/packet.json), [grades](../../outputs/Qwen4-evidence-policy/diagnosis/results.json) | Post-primary checks with fixed expert placement. Replays are exposed examples. |
| [Evidence resolution](../../outputs/Qwen4-evidence-policy/resolution/protocol.json), [observations](../../outputs/Qwen4-evidence-policy/resolution/data.json), [review](../../outputs/Qwen4-evidence-policy/resolution/review.json) | Isolated answer or continue decisions, including negative and changed cases. |
| [Previous audit and public facts](origin.md), [public numeric control](../../outputs/Qwen4-evidence-policy/public-control.json) | Why this trial was necessary. Original personal transcripts and user media stay outside this kit. |
| [Additional stress tests](../../outputs/Qwen4-evidence-policy/stress.json), [repetition observer](../../outputs/Qwen4-evidence-policy/repetition.json), [teacher candidates](../../outputs/Qwen4-evidence-policy/development.json) | Failure analysis. None of these are human preference pairs. |
| [Preflight](../../outputs/Qwen4-evidence-policy/preflight.json), [postflight](../../outputs/Qwen4-evidence-policy/postflight.json), [offline page test](../../outputs/Qwen4-evidence-policy/ui.json) | Local conditions, control checkpoint integrity and artifact checks. |

The screen and the live study are different things. The offline explorer does not send requests. The direct-mode, high-mode and selection comparisons used local inference and frozen synthetic evidence. The standalone public control used two public documentation pages on the CPU. The costs in the report include unsuccessful attempts but exclude user response time, external grading and startup.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. [License](../../outputs/Qwen4-evidence-policy/LICENSE.md). No new engine or trained model binary is included.
