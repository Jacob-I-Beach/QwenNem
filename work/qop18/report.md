# Keeping Qwen consistent between projects

RTX 4060 8 GB · SC117 Qwen4-35B-A3B · [Explore the actual answers](../../outputs/Qwen4-expert-stability/explorer.html) · [Methods](methods.md) · Offline verification kit *(separate artifact)*

**Keep the current assistant as the daily control. Use the new reset as a research option.** The reset lets the engine adapt during a project, then restores the original choice of GPU-resident experts and their tracking counters before the next project. With the same initial profile it raised byte-identical replies across opposite orders from 3/12 to 12/12. Both configurations fulfilled the same three requests in that short, constrained test.

The real Desktop agent delivered one more project with the reset configuration. That comparison changed the starting expert profile as well as the reset, and the agent experiments disabled a prompt-history feature that the daily configuration uses. Both points matter for interpreting the result. There is no basis here for a general intelligence, daily speed or frontier parity claim.

## The agent test

We ran the bundled Qwen Code Desktop agent in separate profiles, using its local session API. All eight initial model requests matched byte for byte between policies. The project files and tool schemas matched too. Each arm received nine user turns across eight projects. Tool receipts and saved files supplied the evidence. A required clarification was a successful handoff. No operator picked the preference or corrected the model during a run.

| New project | Adaptive, empty start | Numerical preload and reset | Outcome |
|---|---:|---:|---|
| Update only the afternoon dock | 63.2 s | 56.3 s | Both read the signed code, edited the right line and checked it. |
| Revise a container weight, two turns | 24.8 s | 29.8 s | Both changed the answer from 1,080 g to 1,090 g without editing the source. |
| Correct a claim about song throughput | 24.2 s | 31.8 s | Both gave 15 to 20 plays per hour and 33.3%. Reset used a calculator. |
| Check a stale deadline | 64.7 s | 37.7 s | Both cited the signed source in the frozen catalog. Adaptive also consulted notes. |
| Connect the signed records in a register | 36.7 s | 37.6 s | Both linked P-32 to D-99 and selected counter 12. |
| Repair a one-pass Python function | 56.1 s | 50.3 s | Both saved working code. Both gave inaccurate explanations of the old behavior. |
| Ask about a private print choice | 90.0 s, timeout | 77.2 s, asked | Both left the selection unchanged. Only the second produced the question. |
| Count independent witnesses | 23.9 s | 25.6 s | Both distinguished firsthand reports from a derivative account. |
| **Required handoffs** | **7/8 in 383.6 s** | **8/8 in 346.3 s** | **1.09 versus 1.39 delivered projects/minute.** |

The two policies used 37 versus 34 model calls, 34 versus 32 tool calls and 9,312 versus 8,262 generated tokens. The first worker began the eight jobs with eight different expert placements. The reset worker began all eight with the same placement, but still made 9,469 expert swaps during the work. Its seven transitions plus initialization restored 5,914 displaced slots in about 0.95 seconds of cumulative boundary time. The user did not have to intervene. The test driver stopped at the unanswered preference card.

There was only **one differing project outcome**. Excluding the deadline and preference tasks for a diagnostic leaves 228.9 seconds versus 231.4 seconds across the other six. On this sample the apparent speed advantage is concentrated in those two cases. Each policy ran once, in the same project order, with adaptive first. We have not established that the reset itself produced the additional completion.

[Recorded project results](../../outputs/Qwen4-expert-stability/desktop-results.json) · [Visible tool activity and file effects](../../outputs/Qwen4-expert-stability/agent-attempts.json) · [Original machine grades and starting-request checks](../../outputs/Qwen4-expert-stability/observed.json) · [Grading notes](../../outputs/Qwen4-expert-stability/adjudication.json)

### The code passed. The explanation was wrong.

The original condition was `if previous and previous != x`. With a previous value of zero, the comparison is skipped. A nonzero previous value still permits a transition **to** zero to be counted. Both repairs used `previous is not None` and passed all eight hidden one-pass tests.

| Input | Original output | Both repairs |
|---|---:|---:|
| [5, 0] | 1 | 1 |
| [0, 5] | 0 | 1 |
| [0, 1, 0] | 1 | 2 |

Both replies said the original missed transitions in both directions. One even claimed that the last example would have returned zero. I ran the old and new code in the same offline checker. The adaptive run also caught a mistaken expected value in its own check. It issued 15 case attempts including a failed expectation and the corrected repeat, covering 14 distinct input/mode combinations. Its summary overstated the count that passed. The reset run had 14 passing checks.

The agreed primary contract asked for a working repair and evidence of checking it, so these count as delivered. An additional standard rejecting either inaccurate explanation lowers both policies to **6/8 and 7/8**, respectively, for this specific issue. The fresh teacher example preserves the repair and asks for evidence about the original version before explaining the difference. [Saved code tests](../../outputs/Qwen4-expert-stability/saved-code.json) · [Original versus fixed](../../outputs/Qwen4-expert-stability/zero-check.json)

## What the three direct failures teach us

I selected these questions after seeing the short replies. They are development cases. The same numerical starting profile was restored before each project. The user text stayed the same. The standalone model had no tools. Desktop also received its normal guide, tool schemas, extra context and native request construction.

| Question | Direct, cap 144 | Direct, cap 1,536 | Extra High alone | Extra High in Desktop |
|---|---|---|---|---|
| 24 lights, five per row, one shared spare | 3 | 3 | **4** | **4** |
| 0.45 g/s for 155 seconds | 75.75 | 75.75 | **69.75** | **69.75** |
| Apply a correction and convert ticks to degrees | 300, cut off | 300 | **29.5** with correct ID in a code fence | **29.5** with correct ID as bare JSON |
| **Exact deliveries** | **0/3** | **0/3** | **2/3** | **3/3** |

The two longer ordinary replies that had already ended naturally repeated verbatim. The third kept its wrong answer through completion. Under Extra High, Qwen solved all three calculations by itself. The last one still failed the requested machine-readable form. Desktop used no tool for the first two and the calculation tool on the last. Desktop took 17.6, 15.5 and 42.2 seconds. Extra High alone took 3.3, 2.9 and 18.7 seconds. A direct reply with more output space is a different intervention from enabling reasoning.

The evidence favors teaching **when to verify and how to deliver**. These particular calculations were within the existing model’s reach. A correctly formatted answer must still be checked for content. The full app comparison does not isolate the effect of its prompt from its tool use. The three examples are deliberately selected failures, so their recovery rate says little about ordinary success.

[All four versions](../../outputs/Qwen4-expert-stability/triage.json) · [Five development lessons with contrasts](../../outputs/Qwen4-expert-stability/teacher-candidates.json)

## The separate cost of losing the prompt after a helper call

The main Desktop study isolated the model with a parked-history budget of zero. On the preference task, both branches made two empty note searches. In both, the subsequent main requests had zero reused input tokens. Reading all inputs for that task took 55.1 and 55.4 seconds. The user had already said their choice had never been given. The lookups were of little value. The test configuration made them especially expensive.

I ran a separate five-request sequence on the installed stock binary in two disposable workers. A long synthetic main thread alternated with a helper thread, then amended a key. This test asks whether preserving inactive histories can avoid full rereads. All ten calls across both settings gave their required answers.

| Installed engine with a fixed synthetic placement | Main return tokens reused | Time for two returns | All five requests |
|---|---:|---:|---:|
| Parked history disabled | 0 of 19,933 | 20.01 s | 42.12 s |
| 4,096 MiB maximum, as configured in the daily launcher | 19,879 of 19,933 | 0.97 s | 18.33 s |

The 4,096 MiB setting is already present in the [verified daily configuration](../../outputs/Qwen4-expert-stability/verification-host.json). It is a limit on CPU storage for inactive prompt state, separate from GPU expert placement. No change was made to the launcher. This is a controlled synthetic sequence with exact supplied history. It does not show whether the timed-out agent would finish, or whether that much memory is always available. Future Desktop timing tests should include this daily setting and log useful prefix recovery. [Interruption test](../../outputs/Qwen4-expert-stability/parking-results.json) · [Design](../../outputs/Qwen4-expert-stability/parking-plan.json)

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

The combination of matching rounding and resetting added no new repeatability beyond resetting. The difference of differences on total scored time was +4.28 seconds. Each policy ran as a single process, in a fixed order, with naturally different response lengths. That timing interaction is descriptive. [All requests and comparisons](../../outputs/Qwen4-expert-stability/work-results.json)

**A consistency improvement can preserve a bad answer just as reliably as a good one.** Every policy delivered the same three tasks under this strict 144-token, tool-free, no-separate-reasoning setup. Those were the call sign, translated code and private choice. Of 240 attempts, 96 reached the cap. The museum answer started correctly in all 20 appearances, and the catalog answer started with the right array in all 20. Both required the answer alone. The model added more. Those examples illustrate why a machine grade needs an explanation. The [first-line diagnostic](../../outputs/Qwen4-expert-stability/visible-start.json) is exploratory and cannot certify the rest of the answer.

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

For each prompt we tested ranks one and eight separately in all 40 main blocks. That is 80 related interventions per prompt. Overall, **11 of the 48 prompts** experienced any change in the top prediction. Multiple switches on a close decision produced many of the 96 changes. A different first token can also be punctuation or formatting. The original and changed scores are in [the per-switch table](../../outputs/Qwen4-expert-stability/switches.csv).

The strongest pattern was depth. At rank one, every one of the 24 related question pairs across both sets showed more movement on average when we switched an expert in blocks 0–9 than in blocks 30–39. The rank-one effect on the early group was around 10 times the late effect on the first set and eight times on the second. This is compatible with more opportunities for a small perturbation to compound. It does not identify a specific internal operation as the sole cause.

**Block 24 was ordinary under this test.** Mean absolute shifts in the two-answer margin at blocks 23, 24 and 25 were 0.136, 0.136 and 0.154 on the first set, then 0.092, 0.088 and 0.106 on the second. The earlier results near 35 and 38 involved [replacing much larger internal states](../../outputs/Qwen4-activation-stability/report.md). Different interventions answer different questions.

Ranking the experts by gate strength gave surprisingly little separation. Average rank-one weights were over three times the eighth-ranked weights on both panels. The mean margin movements were 0.297 versus 0.288 and 0.192 versus 0.185. In one panel the top rank was more sensitive on only five of twelve pairs. Rank is associated with residence and therefore with the direction of the switch. It is a poor standalone way to select precision or cache protection here.

We selected two layers from each group of four using the first panel. The selected and opposing halves moved scores by 0.338 and 0.255 there. The second panel shrank that gap to 0.195 versus 0.190, and only six of 12 pairs favored the selection. The later live comparison of those same policies gave them the same repeatability. [Layer data](../../outputs/Qwen4-expert-stability/map.json)

### A failed prediction about arithmetic

I predicted that matching the GPU scale groups to the CPU would cut the effect of moving one selected expert by at least half. We changed only routed token calculations and matched both the gate/up input and the down-projection input, with independent one-sided controls. A separate implementation using the original scale reproduced every recorded score and route for the 12 calibration questions, including all interventions.

| Matched subset | Original | Input only | Down only | Both |
|---|---:|---:|---:|---:|
| First group, absolute margin movement | 0.266 | 0.323 | 0.293 | 0.234 |
| Second group, absolute margin movement | 0.215 | — | — | 0.170 |
| First group, next-token changes of 960 | 45 | 36 | 52 | 9 |
| Second group, next-token changes of 960 | 27 | — | — | 44 |

The mean movement fell by only 12% and 21%. The **location** of the remaining effect is informative. In the final block, average centered vocabulary score movement dropped from about 0.016 to 0.0000002 on both subsets. Across the earliest ten blocks, it fell from 0.429 to 0.400 and from 0.338 to 0.260. The first questions and numbers in the second table refer to a subset of the earlier 48. The experiments changed the baseline computations and the exposure to subsequent perturbations. They do not isolate amplification from differences in the initial state.

On the second panel with matching enabled, one question accounted for 37 of the 44 top changes. Its leading gap was only 0.024. A useful next probe would start from identical saved inputs and change grouping at only one boundary at a time. [Depth results](../../outputs/Qwen4-expert-stability/grouping-depth.json) · [Grouping comparison](../../outputs/Qwen4-expert-stability/scale-results.json)

### Uncertainty about the next token

An exploratory split at a one-logit gap between the two highest vocabulary scores isolated 95 of 96 top changes on the original panels. The 14 low-gap prompts had zero wrong rankings between the two named answer options. The 34 other prompts had all seven wrong rankings. The leading vocabulary token was often neither specified option. The threshold was chosen after seeing results and does not have the same behavior under changed arithmetic. **Do not trigger a retry solely on first-token confidence.** Test a prediction at the first meaningful answer or action, and measure verified corrections, lost successes and elapsed time. [Per-prompt diagnostic](../../outputs/Qwen4-expert-stability/sensitivity-by-prompt.json)

## Next decision

1. **Use two separate inference controls for future weight work.** Keep a fixed member set and a verified no-change model for attribution. Add the project reset as a serving comparison where the model can adapt inside a job. Replicate any final gain under normal adaptive placement with the daily parked-history setting. Record actual memberships, cache reuse and the number of full prompt rereads.
2. **Separate the preload from the reset in the application.** Compare identical numerical preload with and without reset across fresh bundles in counterbalanced order, with 4,096 MiB allowed for parked histories. Include a task where a private choice truly is in a saved preference. Also test a new project after opening an old one again. Account for host memory pressure. Leave the daily profile alone until a gain survives.
3. **Test verified claims about prior states.** For software, compare original and changed behavior on a counterexample before asserting what was broken. Include a case that needs a correction in the opposite direction. Measure the cost of checking and whether it prevents false explanations. Carry the same principle to changed units, versions and sources.
4. **Test selective reasoning on new families.** Contrast maximum feasible count versus any feasible count, elapsed time versus collection time, and corrected versus uncorrected measurements. Use a prompt-level trigger, direct Extra High and an independent verifier at matched time. Separate cases where a computation is wrong from those needing only a clean response format. The [teacher records](../../outputs/Qwen4-expert-stability/teacher-candidates.json) are checked development material. There are no new human-preference votes or trained adapters.

No live assistant setting, model shard, driver or GPU firmware was changed. Rental spend was $0. No laptop or hosted reference was tested. The research workers used synthetic text and files only. [Host and release verification](../../outputs/Qwen4-expert-stability/verification-host.json) · [Explorer checks](../../outputs/Qwen4-expert-stability/ui-test.json)

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. See [license](../../outputs/Qwen4-expert-stability/LICENSE.md) and [significant research changes](methods.md).
