# Research, visual evidence and context recovery

[Interactive report](index.html) · [Study](../../studio-research-recovery.md)

Open the local HTML file to switch between the short and research turns, compare the retained reader with its withdrawn prototype, or inspect memory estimates. This is an offline report. These figures come from a previous conversation and CPU tests. No new inference or 128K GPU run is represented.

## Recompute

From this directory run `python -I -B -S -X utf8 validate.py`. Python 3.10 or later and its standard library are sufficient. The checks cover recorded timing sums and non-overlap, compression thresholds, input counts, image-endpoint outcomes and dashboard consistency. Raw user material, the original chart, credential material, model files and local executables are excluded. Replaying this public kit cannot recover the original conversation or independently judge its content.

| File | Interpretation |
|---|---|
| [timing.json](timing.json) | Aggregate milliseconds, model calls and overlapping tool intervals merged within each of two turns. Prompt tokens sum multiple context windows. The two later decode times and the compression call are subsets of the full research turn. |
| [reading.json](reading.json) | Isolated token counts for nine public-source receipt bodies using the same local tokenizer. These counts do not include all Studio instructions or the complete request chain. The preview variant is included as a failed design. |
| [plan.json](plan.json) | Context lengths verified by a CPU tokenizer, memory projections and the next model comparison arms. The four synthetic fixtures use the same kind of ledger. The pair for each size includes a late correction, an answerable destination and a deliberately absent deposit. |
| [checks.json](checks.json) | Reported software checks, replay controls and exclusions. No measured live speedup is assigned to an untested engine. |

The measured 4,096-position snapshot was 164,283,596 bytes. The 12,288-position file was 306,922,700 bytes. Subtracting the four bytes stored per token ID gives 17,408 incremental bytes per position. This estimate is about the attention state represented by that snapshot format. GPU use may differ because the runtime grows its buffers in discrete chunks, changes expert residency and allocates additional workspace.

Uses RustingStrata by Vasyl Trefilov.
