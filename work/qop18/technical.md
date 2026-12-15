## Why the reset mattered

We used the same local Qwen checkpoint and prompt text in each condition. With an empty prompt slot, one server can still keep a list of which expert weights should be resident on the graphics card. The processor that performs an operation can change its numerical result. The next routing decision can then differ, and later tokens have a different starting point. This mechanism can explain a change without a prior message entering the new prompt.

The new controller takes one snapshot of the original slot owners and routing counters. While the assistant works it can keep adapting. When the harness marks a new project, it restores the displaced slot owners, checks the affected tables and restores the counters. It leaves the rest of the GPU pool in place. Normal prompt reuse within a project remains available. In a separate control I verified all 1,651,441,664 resident expert bytes against the source files on each of seven starts.

### Results for the short requests

The matched comparison starts both adaptive workers from the same numerical membership. The first continues learning placement across requests. The second restores it between projects. Each comparison contains the same 12 questions, once after a numerical background and once after a story in the opposite order.

| Policy | Identical replies /12 | Fully delivered in both /12 | Scored time, 24 requests | Speed probe, tokens/s |
|---|---:|---:|---:|---:|
| Adaptive, empty start | 4 | 3 | 69.89 s | 64.6 |
| Adaptive, numerical start | 3 | 3 | 68.74 s | 66.9 |
| Numerical start with project reset | **12** | **3** | **70.04 s** | **86.4** |
| Fixed numerical set | 12 | 3 | 74.63 s | 79.4 |
| Fixed narrative set | 12 | 3 | 75.14 s | 50.0 |
| Protect selected layers | 4 | 3 | 72.79 s | 75.5 |
| Protect the opposite layers | 4 | 3 | 69.43 s | 76.2 |
| Protect selected layers and reset | 12 | 3 | 69.73 s | 87.3 |
| Match GPU rounding, numerical start | 3 | 3 | 66.81 s | 66.9 |
| Match rounding and reset | 12 | 3 | 72.40 s | 85.5 |

The matched reset added 1.30 seconds or 1.9% to the 24 requests. Across all 29 calls in that process, including primers and speed checks, 1,043 restored slots required 1,694.9 MiB of expert transfers and the boundary operations took 0.209 seconds in total. The slowest took 61 milliseconds. This cost is included in the relevant request. Combining layer protection with the reset reduced restoration to 496 slots. Work time fell just 0.30 seconds against reset alone. This small difference cannot establish a real speed advantage.

The speed probe generated **the same 112 tokens of visible output** twice under each setting. All 20 visible text hashes matched. The sequence was a predictable list of squares, which can benefit from drafting. For the 24 actual tasks, the reset worker generated 2,086 tokens at 50.9 tokens/s during decoding. Its 70.04 seconds included 28.69 seconds reading prompts. The two speed checks alone would significantly overstate how fast users receive answers.

The combination of matching rounding and resetting added no new repeatability beyond resetting. The difference of differences on total scored time was +4.28 seconds. Each policy ran as a single process, in a fixed order, with naturally different response lengths. That timing interaction is descriptive. All requests and comparisons *(separate artifact)*

**A consistency improvement can preserve a bad answer just as reliably as a good one.** Every policy delivered the same three tasks under this strict 144-token, tool-free, no-separate-reasoning setup. Those were the call sign, translated code and private choice. Of 240 attempts, 96 reached the cap. The museum answer started correctly in all 20 appearances, and the catalog answer started with the right array in all 20. Both required the answer alone. The model added more. Those examples illustrate why a machine grade needs an explanation. The first-line diagnostic *(separate artifact)* is exploratory and cannot certify the rest of the answer.

### Can a single active expert matter?

The local research build exchanged the selected expert's execution device with an unused expert **in the same block**. It checked that the selected expert IDs and gate weights were unchanged at that block and that the entire earlier route stayed identical. This changes where the arithmetic happens, without selecting more experts or dropping any.

| Original one-token comparison | First 24 prompts | Other 24 prompts |
|---|---:|---:|
| Active device switches | 1,920 | 1,920 |
| Changes in at least one later selected set | 1,293 | 1,280 |
| Changes in the top next token | 53 | 43 |
| Changes in the ordering of the two specified answers | 1 | 0 |
| Changes after swapping two unused experts | 0 of 960 | 0 of 960 |
| Original routing and scores recovered at the end | 24 of 24 | 24 of 24 |

For each prompt we tested ranks one and eight separately in all 40 main blocks. That is 80 related interventions per prompt. Overall, **11 of the 48 prompts** experienced any change in the top prediction. Multiple switches on a close decision produced many of the 96 changes. A different first token can also be punctuation or formatting. The original and changed scores are in the per-switch table *(separate artifact)*.

The strongest pattern was depth. At rank one, every one of the 24 related question pairs across both sets showed more movement on average when we switched an expert in blocks 0–9 than in blocks 30–39. The rank-one effect on the early group was around 10 times the late effect on the first set and eight times on the second. This is compatible with more opportunities for a small perturbation to compound. It does not identify a specific internal operation as the sole cause.

**Block 24 was ordinary under this test.** Mean absolute shifts in the two-answer margin at blocks 23, 24 and 25 were 0.136, 0.136 and 0.154 on the first set, then 0.092, 0.088 and 0.106 on the second. The earlier results near 35 and 38 involved replacing much larger internal states *(separate artifact)*. Different interventions answer different questions.

Ranking the experts by gate strength gave surprisingly little separation. Average rank-one weights were over three times the eighth-ranked weights on both panels. The mean margin movements were 0.297 versus 0.288 and 0.192 versus 0.185. In one panel the top rank was more sensitive on only five of twelve pairs. Rank is associated with residence and therefore with the direction of the switch. It is a poor standalone way to select precision or cache protection here.

We selected two layers from each group of four using the first panel. The selected and opposing halves moved scores by 0.338 and 0.255 there. The second panel shrank that gap to 0.195 versus 0.190, and only six of 12 pairs favored the selection. The later live comparison of those same policies gave them the same repeatability. Layer data *(separate artifact)*

### A failed prediction about arithmetic

I predicted that matching the GPU scale groups to the CPU would cut the effect of moving one selected expert by at least half. We changed only routed token calculations and matched both the gate/up input and the down-projection input, with independent one-sided controls. A separate implementation using the original scale reproduced every recorded score and route for the 12 calibration questions, including all interventions.

| Matched subset | Original | Input only | Down only | Both |
|---|---:|---:|---:|---:|
| First group, absolute margin movement | 0.266 | 0.323 | 0.293 | 0.234 |
| Second group, absolute margin movement | 0.215 | — | — | 0.170 |
| First group, next-token changes of 960 | 45 | 36 | 52 | 9 |
| Second group, next-token changes of 960 | 27 | — | — | 44 |

The mean movement fell by only 12% and 21%. The **location** of the remaining effect is informative. In the final block, average centered vocabulary score movement dropped from about 0.016 to 0.0000002 on both subsets. Across the earliest ten blocks, it fell from 0.429 to 0.400 and from 0.338 to 0.260. The first questions and numbers in the second table refer to a subset of the earlier 48. The experiments changed the baseline computations and the exposure to subsequent perturbations. They do not isolate amplification from differences in the initial state.

On the second panel with matching enabled, one question accounted for 37 of the 44 top changes. Its leading gap was only 0.024. A useful next probe would start from identical saved inputs and change grouping at only one boundary at a time. Depth results *(separate artifact)* · Grouping comparison *(separate artifact)*

### Uncertainty about the next token

An exploratory split at a one-logit gap between the two highest vocabulary scores isolated 95 of 96 top changes on the original panels. The 14 low-gap prompts had zero wrong rankings between the two named answer options. The 34 other prompts had all seven wrong rankings. The leading vocabulary token was often neither specified option. The threshold was chosen after seeing results and does not have the same behavior under changed arithmetic. **Do not trigger a retry solely on first-token confidence.** Test a prediction at the first meaningful answer or action, and measure verified corrections, lost successes and elapsed time. Per-prompt diagnostic *(separate artifact)*
