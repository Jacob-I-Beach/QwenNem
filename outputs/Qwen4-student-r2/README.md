# Student R2 · Offline research kit

A reversible weight update trained on 12 blocks of the local SC117 model. Start with the [findings](report.md), [comparison viewer](explorer.html) or [methods](methods.md).

**From this directory**, run **python -I -B -S verify26.py** using Python 3.11 or later. The check uses the standard library and published files only. It recomputes scores, paired analyses and receipt counts, verifies the release manifest, and checks the recorded baseline, software and weight hashes. It cannot re-evaluate the private hardware, recover the original model weights, or adjudicate ambiguous prose.

| Stage | Materials |
|---|---|
| Match the upstream and installed releases | [Reference](lineage.json) · [All sampled projections](ancestry.json) · [Column order](layout.json) |
| Fit R2 | [Plan](plan.json) · [160 + 40 positions](learning.json) · [Fit](fit.json) · [Approximation error](attribution.json) · [Portable factor check](portable.json) |
| Select an exported variant | [Decision rule](selection-plan.json) · [Reader results](development.json) · [Selected update](selection.json) · [Q8 measurements](exports/r2.json) |
| Full responses and controls | [Inputs](transfer-inputs.json) · [Rules](test-plan.json) · [Comparison](summary.json) · [Unaided review](raw-review.json) · [Adaptive repeat](repeat-plan.json) |
| Separate the components | [Eight combinations](withdrawal-plan.json) · [Six pairs](scope-questions.json) · [Interaction check](combination-plan.json) |
| Actual Desktop tools | [Plan](desktop-plan.json) · [Outcomes](desktop-results.json) · [Original](desktop/noop.json) · [R2](desktop/r2.json) |
| Larger sample | [Predeclared primary](breadth/plan.json) · [Cards](breadth/cards.json) · [Scores](breadth/summary.json) · [Sensitivity](breadth/sensitivity.json) · [Power estimates](power.json) |
| Controls | [Service restoration](postflight.json) · [Direct test](trial-check.json) · [Viewer checks](ui.json) · [Checksums](SHA256SUMS) |

The study uses synthetic tasks. It includes no personal conversations, real notes, model weights, secret evaluation sets or authentication tokens. The live research scripts depend on a local lab installation and earlier research modules. They can interrupt local serving and are distinct from the offline verifier. The embedded results are inert text. The viewer uses no online assets.

The [measurement patch](r2.patch) and [serving patch](measure.patch) are changes to the original [RustingStrata source under its license](LICENSE.md). Uses RustingStrata by Vasyl Trefilov.
