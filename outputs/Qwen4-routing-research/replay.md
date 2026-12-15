# What the saved routing traces can tell us

December 12, 2026 · CPU replay · [Decisions](report.md) · [Test designs](experiments.md) · [Data](offline-results.json) · [Mismatch controls](history-stress.json)

**Result.** A historical expert profile improved simulated placement on related material. The warm start was dangerous when the expert identities were wrong. The replay also identifies layers where a fixed activation budget could be redistributed. It measures neither model quality nor physical time.

## Inputs and validity checks

The original [routing investigation](../Qwen4-divergence-study/report.html) captured two cache sizes, B and C, on synthetic 128K ledger tasks. Each has an earlier run and a second ledger. The second ledger was already used for research. Both arms concern the same family. These are development traces. Do not treat 4,216 output positions as independent trials.

We used the original committed target rows. We excluded prefill, the auxiliary draft layer, rejected drafts and the first 64 eligible output positions from scoring. The older ledger alone sets the prior and layer ranking. At the start of each new block, a policy may use only past output positions. The saved top-eight weights were normalized again to remove floating-point drift. The hardware pool budgets and mapped expert labels were checked against the archived records. The new code exactly reproduced the [earlier static, older-ledger and rolling-64 counts and byte totals](../Qwen4-divergence-study/expert-cache-replay.json) before scoring any new rules.

B has 990 main-model slots plus 24 reserved for the draft layer. C has 1,390 plus 34. The model has 10,240 routed choices across the main layers. A hit means the selected expert would be in the simulated GPU placement. Movement counts encoded bytes of proposed new placements. It excludes eviction costs, overlap, scheduling, host traffic, prefill and the cost of ranking. It is not a PCIe counter, a measurement of available VRAM, or a latency prediction.

## A smaller transfer budget changes the ranking

| Placement rule | B resident | B moved | C resident | C moved |
|---|---:|---:|---:|---:|
| Original fixed map | 9.20% | 0 | 13.44% | 0 |
| Earlier ledger only | 44.43% | 1.42 GiB | 56.29% | 1.91 GiB |
| Refit every 64 positions from previous 64 | 47.08% | 23.17 GiB | 56.03% | 29.21 GiB |
| Blend history and last 64 | **48.56%** | 11.06 GiB | **58.96%** | 13.70 GiB |
| Bounded recent, same warm start | 44.66% | 2.50 GiB | 55.99% | 2.96 GiB |
| Bounded blend, same warm start | **45.87%** | **2.50 GiB** | **57.30%** | **2.96 GiB** |
| Approximation of existing decay and swap rules | 46.83% | 3.96 GiB | 57.93% | 4.49 GiB |

The blend weights older frequencies as 128 prior positions plus 64 recent positions. The bounded variants spend at most two swaps per pool per 64 positions when estimated demand improves by at least two counts. Both bounded versions start from the same historical map. Initialization is charged. The unbounded blend also pays for the historical placement before the first combined update. The simple rolling comparator starts from the fixed map. A matched warm rolling comparator is in the data file.

**The cleanest comparison is between the bounded rows.** At identical modeled bytes the blend covers another 8,261 of 681,920 expert uses in B and 8,778 of 667,200 in C. Those are 1.21 and 1.32 percentage points. Gains in locality do not translate directly into faster decoding.

The unbounded blend reduced movement by 52.3% and 53.1% relative to a naive rolling rule. A stronger test changed the interpretation. The local [cache implementation](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/expert_cache.rs#L452-L484) already maintains decayed demand and rejects marginal swaps. Our approximate replay starts with an older profile scaled to 160 positions. It decays by 0.95 every 16 target positions and admits at most 16 swaps per pool if the missed score reaches 1.5 times the resident score plus two. These are derived from the pinned [serving path](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/gpu_model.rs#L4484-L4492). It omits actual serving history, settling after prefill, accepted and rejected speculation, changing slot allocation, exact scheduling and tie order. Treat it as an offline comparator only.

Against this approximation the unbounded blend gained 1.73 and 1.04 points while moving 2.79× and 3.05× the bytes. The bounded blend lost some coverage and also moved less. Both are trade-offs. Keep the current runtime until a paired live timing test shows a benefit.

## Negative control for bad history

After seeing the first result, we shifted historical expert IDs by eight different nonzero offsets within each layer, preserving their frequencies and chronology. The evaluation demand never moved. Average blend coverage fell to **29.76% in B and 38.09% in C**. The bounded blend was slower to escape the bad starting map, covering just 19.18% and 25.35% on average. An approximation using decay was less sensitive at 45.03% and 55.55%. These are artificial negative controls. They cannot establish the frequency or magnitude of natural drift.

We then tested a simple history check. Build a recent map on positions 1–32 and compare both maps on positions 33–64. Use the historical blend only if the prior placement covers at least as many requests as the recent placement. Both matched profiles passed. All 16 artificial mismatches were rejected. The suffix measurement starts at position 65. This check was chosen after the initial replay. Its control experiment ignores the cost of serving the first 64 positions and changing a previously loaded profile. Next, test real switches among code, research, multilingual and file tasks, including short requests that end before position 65. Compare a frozen native policy, normal adaptation and a confidence-gated prior. The existing cache is the opponent to beat.

## The same 320 expert selections, spent differently

In the deployed [tensor atlas](../Qwen4-divergence-study/tensor-atlas.json), every main-layer routed expert has three 2,048-by-512 matrices. One more selected expert in every layer uses 125,829,120 additional parameters and selects 65 MiB of encoded weights across the main layers for one token. Eight per layer selects 520 MiB. These figures exclude the shared branch, other model components and the draft layer. The same weights can be cached or reused.

**Candidate.** In 16 layers select six experts, in 20 layers keep eight, and in four layers select 16. This costs 16 × 6 + 20 × 8 + 4 × 16 = **320** selections, just like 40 × 8. Slot payloads from the atlas give 520 MiB in both cases. The calculation is about equal selected weight volume. Latency, work scheduling, precision, transfer and usefulness can all differ.

For each placement, rank layers on the earlier trace by average normalized weight of the seventh and eighth selections. Choose the lowest 16 as potential donors. The highest four are **exploratory** recipients. The trace never observed experts ranked 9–16. It cannot establish whether those extra experts are useful.

| Second ledger | B | C |
|---|---:|---:|
| Scored target positions | 2,131 | 2,085 |
| Correlation of earlier and later layer means | 0.966 | 0.992 |
| Average fraction removed across 40 layers by 16 uniformly chosen donors | 7.78% | 7.92% |
| Average fraction removed by the proposed 16 donors | 7.31% | 7.45% |
| Relative reduction in removed weight | 6.06% | 5.87% |
| Candidate wider layers, zero-based | 6, 19, 27, 37 | 6, 24, 27, 37 |

Fifteen of sixteen donor IDs and three of four recipient IDs agreed between the two historical traces. This is a limited signal of stability on one kind of work. The advantage over random donors is roughly 0.47 percentage points of the original routed mass. Gate weight does not equal causal value. Dropping a low-weight expert can still change an important token.

The first experiment should record the next eight scores without letting them affect output. Then perturb individual layers on shared prefixes, compare equal-sized noise and check final behavior with and without downstream routing frozen. Test the proposed budget against random masks and measured sensitivity. Count the time and cost of the selection rule. No weights have been changed and no six- or sixteen-expert answers have been generated here.

## Reproduction

[Analysis kit · study record](report.md) · [Initial design](design.json) · [Checks](checks.json). The first replay uses saved synthetic routing traces. The subsequent stress test and decay comparator are exploratory. The code checks include selected-count and byte conservation, source digests, independent checks of totals, direction of calibration, and changing future demand without changing earlier predicted placement. No private session material is needed.
