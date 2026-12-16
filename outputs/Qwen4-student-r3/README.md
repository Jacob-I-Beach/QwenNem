# R3 research kit

Use [the report](report.md), [the interactive viewer](explorer.html) or [the teacher review](teachers.md). The [method](methods.md) explains the frozen prefix, BF16 suffix, supervised tokens, selected checkpoints and deployment controls.

From this folder run **python -I -B -S verify27.py** with Python 3.11 or newer for the offline audit. The verifier recomputes the transfer tables, source receipts, first-choice and answer grades, pairing, teacher overlap and file fingerprints. No internet connection, account, model download or GPU is needed to inspect this kit. It cannot independently verify weights that stay on the host, infer general capability from a small sample or adjudicate ambiguous language.

| Evidence | Records |
|---|---|
| Base, numerical checks and GPU capture | [Pinned ranges](upstream.json) · [Engine](r3-build.json) · [Masks and predictions](capture-check.json) · [Backward check](diagnostic.json) |
| Original exercises | [Teaching pool](teaching-tasks.json) · [Hosted plan](audition-plan.json) · [Four teachers](auditions.json) · [Accepted queries](teacher-review.json) · [Student comparison](teacher-overlap.json) |
| Actual training | [Final course](course-plan.json) · [Token counts](train-capture.json) · [Optimization](optimization.json) · [Learning curves](fit.json) |
| Native export | [Unchanged control](exports/original.json) · [Complete](exports/complete.json) · [Final only](exports/final.json) · [No-op parity](parity.json) |
| New projects | [Pre-training plan](plan.json) · [Tasks](exam.json) · [Scoring](grading.json) · [Export lock](export-lock.json) · [Results](results.json) · [Error review](error-audit.json) · [Visible markers](signals.json) |
| Application | [Desktop plan](app-plan.json) · [Results](app-results.json) · [Direct runner](launcher-check.json) · [Restoration](postflight.json) |
| Independent reading | [Explorer checks](ui.json) · [SHA-256 inventory](SHA256SUMS) |

The transfer files are named by batch and weight condition. For example, [batch zero with R3](transfer/0complete.json) contains synthetic prompts by ID, tool calls, exact replies, engine usage and placement evidence. The hosted provider answers, private labels, original model, activation files and credentials stay outside the kit. The source directory records the experiment. Live research depends on the host project and can interrupt an existing model service. The hosted drivers can incur API charges. Use the offline verifier for reviewing the record.

[Source patch](r3.patch) · [License](LICENSE.md). Uses RustingStrata by Vasyl Trefilov.
