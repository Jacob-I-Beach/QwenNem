# Student R2 · Offline research kit

A reversible weight update trained on 12 blocks of the local SC117 model. Start with the [findings](../../outputs/Qwen4-student-r2/report.md), [comparison viewer](../../outputs/Qwen4-student-r2/explorer.html) or [methods](../../outputs/Qwen4-student-r2/methods.md).

**From the [study directory](../../outputs/Qwen4-student-r2)**, run **python -I -B -S verify26.py** using Python 3.11 or later. The check uses the standard library and published files only. It recomputes scores, paired analyses and receipt counts, verifies the release manifest, and checks the recorded baseline, software and weight hashes. It cannot re-evaluate the private hardware, recover the original model weights, or adjudicate ambiguous prose.

| Stage | Materials |
|---|---|
| Match the upstream and installed releases | [Reference](../../outputs/Qwen4-student-r2/lineage.json) · [All sampled projections](../../outputs/Qwen4-student-r2/ancestry.json) · [Column order](../../outputs/Qwen4-student-r2/layout.json) |
| Fit R2 | [Plan](../../outputs/Qwen4-student-r2/plan.json) · [160 + 40 positions](../../outputs/Qwen4-student-r2/learning.json) · [Fit](../../outputs/Qwen4-student-r2/fit.json) · [Approximation error](../../outputs/Qwen4-student-r2/attribution.json) · [Portable factor check](../../outputs/Qwen4-student-r2/portable.json) |
| Select an exported variant | [Decision rule](../../outputs/Qwen4-student-r2/selection-plan.json) · [Reader results](../../outputs/Qwen4-student-r2/development.json) · [Selected update](../../outputs/Qwen4-student-r2/selection.json) · [Q8 measurements](../../outputs/Qwen4-student-r2/exports/r2.json) |
| Full responses and controls | [Inputs](../../outputs/Qwen4-student-r2/transfer-inputs.json) · [Rules](../../outputs/Qwen4-student-r2/test-plan.json) · [Comparison](../../outputs/Qwen4-student-r2/summary.json) · [Unaided review](../../outputs/Qwen4-student-r2/raw-review.json) · [Adaptive repeat](../../outputs/Qwen4-student-r2/repeat-plan.json) |
| Separate the components | [Eight combinations](../../outputs/Qwen4-student-r2/withdrawal-plan.json) · [Six pairs](../../outputs/Qwen4-student-r2/scope-questions.json) · [Interaction check](../../outputs/Qwen4-student-r2/combination-plan.json) |
| Actual Desktop tools | [Plan](../../outputs/Qwen4-student-r2/desktop-plan.json) · [Outcomes](../../outputs/Qwen4-student-r2/desktop-results.json) · [Original](../../outputs/Qwen4-student-r2/desktop/noop.json) · [R2](../../outputs/Qwen4-student-r2/desktop/r2.json) |
| Larger sample | [Predeclared primary](../../outputs/Qwen4-student-r2/breadth/plan.json) · [Cards](../../outputs/Qwen4-student-r2/breadth/cards.json) · [Scores](../../outputs/Qwen4-student-r2/breadth/summary.json) · [Sensitivity](../../outputs/Qwen4-student-r2/breadth/sensitivity.json) · [Power estimates](../../outputs/Qwen4-student-r2/power.json) |
| Controls | [Service restoration](../../outputs/Qwen4-student-r2/postflight.json) · [Direct test](../../outputs/Qwen4-student-r2/trial-check.json) · [Viewer checks](../../outputs/Qwen4-student-r2/ui.json) · [Checksums](../../outputs/Qwen4-student-r2/SHA256SUMS) |

The study uses synthetic tasks. It includes no personal conversations, real notes, model weights, secret evaluation sets or authentication tokens. The live research scripts depend on a local lab installation and earlier research modules. They can interrupt local serving and are distinct from the offline verifier. The embedded results are inert text. The viewer uses no online assets.

The [measurement patch](../../outputs/Qwen4-student-r2/r2.patch) and [serving patch](../../outputs/Qwen4-student-r2/measure.patch) are changes to the original [RustingStrata source under its license](../../outputs/Qwen4-student-r2/LICENSE.md). Uses RustingStrata by Vasyl Trefilov.
