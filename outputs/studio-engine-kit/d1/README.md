# D1 replay and research kit

[Main study](../../studio-d1.md) · [Interactive results](index.html) · [Earlier D0 evaluation](../d0/README.md)

Uses RustingStrata by Vasyl Trefilov. The research modifications add fixed test instrumentation for recording selected hidden-state boundaries, replacing designated positions in one synthetic input and loading specified Q8 projection overlays. The original RustingStrata project is by Vasyl Trefilov. The [research patch](source/boundaries.patch) and related modifications are distributed under the included [RustingStrata License 1.0](source/LICENSE.md). No endorsement is implied.

## Verify from the research repository

In this directory, run the following with Python 3.11 or newer and the standard SQLite module.

    python -I -B -S verify.py

The offline verifier checks the frozen experiment designs, question generation, request and engine-receipt fingerprints, bounded SQL outcomes, annotation arithmetic, activation controls, signal summaries, training inventory, gradient checks and offline viewer. It uses only files in the checkout, including the earlier C2.4, R2 and baseline identity records. It does not generate model replies, judge prose independently or reconstruct an entire base model. Three original source files contained an extra blank line at the end. The verifier restores that byte in memory when recomputing the pre-run digests.

## Inspect the evidence

| File | Purpose |
|---|---|
| [Study lock](frozen.json) and [tasks](tasks.py) | Original user requests, premise changes, procedure cues, frozen local tool and order. |
| [First attempts and follow-ups](runs.json) and [scores](results.json) | 76 observed attempts across 16 paired families, four new pairs and four retention jobs. Each row carries its final reply, requests, tools, timing and assessment. |
| [SQL checker](judge.py) | Two queries per family, six small databases per query, Python reference reductions, read-only SQLite and a progress limit. |
| [Receipt check](receipts.json) and [label correction](correction.json) | The first driver's timer stopped before saving a reply. Both engine events are retained outside the scored dataset. The reviewer corrected a separate factory label before the review experiment. |
| [Catalog](menu.json) and [dated records](dated.json) | Controlled menus and conflict decisions on frozen synthetic records. A supplied tool history is clearly separate from actual dispatch. |
| [Explicit review](repair.json) | A challenge and a neutral review of the same visible draft. Reconstruct the exact request from the initial draft, fixed tool record and [request builder](repair.py). The selection text in the original lock precedes the corrected grade. |
| [Completed choices](choices.json) and [clearer wording](wording.json) | Generated answers versus the first-token diagnostic. The primary strict check requires the digit alone. A secondary reviewer label credits a clear last selection after a wrong start. |
| [Probe design](probe-plan.json) and [720 interventions](mechanism.json) | Label scores, native prompt lengths, positions, paired swaps, late-state distances and method-specific controls. [Summary](signals.json) |
| [Checkpoint identity](identity.json), [added tensors](stock32.json), [edit alignment](match.json) | Verified local shard identities and full comparisons for 516 matrices. |
| [Export study](export-results.json) and [projection inventory](sidecars.json) | Actual Q8 changes in 30 selected tensors, original-byte control and independently re-encoded values. |
| [Gradient rehearsal](zero.json) and [precision diagnostic](precision.json) | Zero update through eight reconstructed blocks and score differences on 24 prompts. |
| [Teaching candidates](teaching.json) and [native token spans](teaching-masks.json) | Six corrections and their positive twins. Half-open assistant target spans on the original rendered sequence. User and tool positions are excluded. |
| [Files](checksums.json) | SHA-256 digests of all published kit files except this inventory. |

## Research code

The optional [source archive](source/) contains the instrumentation and local experiment drivers. Their original dependencies include our private Windows Studio runtime, the earlier research tree and reader, local model assets, CUDA-enabled PyTorch, NumPy, safetensors and a Rust toolchain. The live drivers use the private lab layout and the root path of a local model rig. They are reference source for the recorded experiment. The offline checks above do not need them or load external model code. No keys, raw private chat, personal images, learned adapter, compiled executable, hidden activation arrays or full model weights are included. Only synthetic examples and aggregate or final-output observations are released.

## Interpreting the grades

A core pass can still contain a consequential unsupported extra claim. The support grade includes accurate code and text. Format and lookup behavior are separate. Strict delivery needs the requested answer and support, exact explicit constraints, correct call behavior and the time limit. On catalog questions, extra searches fail the routing grade even when the main conclusion is correct. This makes the difference between right answers and efficient answers visible.

All new items are development material. One AI reviewer devised the prompts and reviewed the responses. No human preferences were inferred. The primary assignment, follow-up schedules, separate post-selection studies and changes to labels are preserved. A new blind author and fresh projects would be needed for generalization or cross-model conclusions.
