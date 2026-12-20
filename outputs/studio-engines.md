# Same Qwen, three inference paths on 8 GB

20 December 2026 · Windows · RTX 4060 · [Interactive comparison](studio-engine-kit/index.html) · [Reproduction notes](studio-engine-kit/README.md) · [Raw observations](studio-engine-kit/measurements.json)

**Keep the original Studio profile.** The new RustingStrata engine has a strong candidate for a faster long-document profile. The test also exposed a delay that a generation benchmark would have missed.

## A 128K archive and two short follow-ups

One initial prompt contained exactly 131,072 tokens. A signed intake, a return, an unsigned reversal and a later venue change appeared at widely separated positions. The user then proposed another return and withdrew it. Each of these seven settings identified the same five facts, computed 65 for the hypothetical and restored the actual receipt, departure and count of 69. The handoffs all fell in the requested 110–150 word range. The seven runs share a single case.

| Server and settings | Read tok/s | Write tok/s | First text | First answer | Follow-up 1 | Follow-up 2 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Studio today | 659.30 | 43.07 | 199.08 | 205.18 | 2.46 | 3.69 | 211.33 |
| Unsloth beta engine | 826.50 | 23.46 | 158.59 | 170.65 | 0.80 | 1.37 | 172.83 |
| Unsloth CPU sharing | 820.79 | 31.49 | 159.68 | 169.05 | 0.79 | 1.20 | 171.04 |
| Large batch · disk | 921.11 | 39.35 | 142.60 | 149.30 | 3.66 | 82.28 | 235.25 |
| Large batch · RAM | 926.61 | 42.24 | 141.69 | 148.52 | 0.71 | 1.21 | 150.44 |
| Dynamic batch | 808.11 | 53.01 | 162.47 | 167.55 | 0.66 | 0.86 | 169.07 |
| Medium batch | 846.76 | 51.50 | 155.04 | 160.41 | 0.65 | 1.08 | 162.15 |

Rates are from server receipts. Seconds start with a loaded model and include local streaming. Unsloth had 49 template tokens cached and read 131,023 new tokens. RustingStrata read 131,072. The application normally uses reasoning. The timing task used direct greedy answers to separate prompt processing from different amounts of deliberation. The actual reply lengths varied. The results describe the measured configurations and make no broad claim about intelligence.

**Why the beta result differs from the headline.** [Unsloth's beta](https://github.com/unslothai/unsloth/releases/tag/v0.1.939-beta) announced a Qwen4 speedup. [Its Qwen guide](https://unsloth.ai/docs/models/qwen4) compares its own expert cache against ordinary decoding, including 95 vs 53 tokens/s at 8 GB. Here, the daily baseline already had an expert cache, mixed CPU and GPU inference, and multi-token prediction (MTP). The comparison used the [Windows CUDA inference binary](https://github.com/unslothai/llama.cpp/releases/tag/b13171-mix-ed41b12) from the same release period with explicit settings. No Unsloth UI was installed. Unsloth selected a 1,271 MiB expert cache for the main archive. Its default trial logged a failed 16,640 MiB host mapping and used host lookups. Giving the CPU 75% of misses improved generation from 23.46 to 31.49 tokens/s. Model-ready time fell from 51.49 to 12.72 seconds. That warning was absent in the latter run. These observations do not identify the sole cause of the difference.

**How the parts interact.** [RustingStrata 1.8.6](https://github.com/RustingStudio/RustingStrata/releases/tag/v1.8.6) used the same language shards and visual projector as 1.8.0. At 8,192, the scratch reservation took 2,220 MiB, leaving 51 expert slots and a 4.7% hit rate on the response. The [dynamic policy](https://github.com/RustingStudio/RustingStrata/blob/v1.8.6/docs/USAGE.md) displaced 575 slots for input, then restored them for a total of 615. It only reached a 3,922-token batch on this card. A fixed 4,096 with MTP 2 had 727 slots and read faster than dynamic. Under equal-rate assumptions, the fastest reader and fastest writer would cross near 4,320 generated tokens on this record, outside the 4,096 positions reserved for the response and follow-ups. The answer length, accepted drafts and working set change in real conversations.

**Why disk settings matter.** The 8,192 disk test reused 131,379 tokens. It had just 39 new ones on the third turn. After reporting progress on 34, GPU activity fell close to zero and the temporary copy of a roughly 3.5 GiB prompt snapshot kept growing. The request took 82.28 s. Removing just the persistent cache argument in an isolated rerun left the 4,096 MiB RAM history enabled. The third reply then took 1.21 s. The first-text wait changed by less than a second. The original daily engine was already much quicker on that third turn. This single comparison supports testing deferred or incremental saves. RAM alone cannot preserve a computational prefix across restarts. Chat records and persistent model state are separate.

## What the short screen missed

A 16,384-token input with 240 tokens of output was used to choose candidates. Every screen hit the short output limit. Only coverage of the five initial fields and speed were used for selection. The 8,192 batch reached 1,374 tokens/s in that screen, then read the full archive at 921–927 tokens/s. The old setup fell from 780 to 659. It would have been misleading to divide the short run for one engine by the long run for another.

| Small screen | Read tok/s | Write tok/s | Initial GPU slots |
|---|---:|---:|---:|
| 1.8.0 · 2,048 · MTP 1 | 779.64 | 47.94 | 1199 |
| 1.8.6 · 2,048 · MTP 1 | 893.19 | 57.42 | 1117 |
| 2,048 · no drafting | 947.33 | 47.25 | 1290 |
| 2,048 · lookup | 938.07 | 43.28 | 660 |
| 2,048 · lookup and MTP 1 | 953.85 | 57.71 | 1117 |
| 4,096 · MTP 1 | 1191.49 | 53.01 | 768 |
| 4,096 · no drafting | 1240.83 | 45.66 | 930 |
| 2,048 · MTP 2 | 958.89 | 61.77 | 1086 |
| 8,192 · MTP 1 | 1373.92 | 45.95 | 51 |

A combined Unsloth run used 75% CPU sharing plus MTP 1. It read at 859.19 tokens/s and wrote at 32.55 on the 16K screen. It accepted 107 of 131 draft tokens, but the GPU expert budget fell to 479 MiB. It did not earn another 128K trial. The same input on the original engine gave 47.94 output tokens/s.

One change at a time gave a mixed picture. Disabling the built-in draft head improved the short read but cost output speed. Lookup by itself also trailed. A single token of MTP plus prompt lookup was close to MTP alone on generation. The two-draft trial reached the highest short generation rate. The server can verify proposals from the same model or a look-up table. Running two whole inference servers concurrently would duplicate state and compete for an already full card. Switching engines mid-conversation would require rebuilding compatible attention and recurrent state. No such interchange was assumed.

## Native 256K is usable once the archive is loaded

Both options took exactly 262,144 input tokens and left 4,096 more positions. Both delivered all five dispatch facts and both follow-ups. The Q4 entry changes the **attention cache**, batch size and drafting together. All language weights remain the same mixed IQ4_XS.

| Long profile | Read tok/s | Write tok/s | First text | First answer | Follow-up 1 | Follow-up 2 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| 256K · Q8 cache | 549.63 | 38.89 | 477.39 | 484.39 | 0.93 | 1.27 | 486.59 |
| 256K · Q4 cache | 663.73 | 44.02 | 395.37 | 401.16 | 0.87 | 1.17 | 403.19 |

The 256K Q8 trial reserved 2,762 MiB for KV state and reported zero resident expert slots, compared with 1,402 MiB for KV on the daily profile. The GPU still ran the prompt. The second trial reserved 1,462 MiB for KV, 1,955 for input scratch and 49 for 30 resident expert slots. The Q8 and Q4 runs respectively peaked at 7,228 and 7,435 MiB of measured system-wide GPU use. Minimum available system RAM sampled in those runs was 6,894 and 6,499 MiB.

Interpolating the progress reports for the Q4 configuration places the halfway mark at about 148.5 s and the second half at about 247 s. Around 162,000 tokens had been processed by the daily 199 s cutoff. The Q8 trace puts halfway at 191.5 s and the second half at about 286 s. A larger configured window alone does not hold first-read time constant. The full 256K Q4 conversation took 403.19 seconds, including two short replies that each reused more than 262,400 positions. A second cold document, an early edit or a lost cache would have different costs.

These trials support an **optional long-document session** that keeps its prefix warm. Further testing needs independent natural sources, misleading amendments, exhaustive counts, absent evidence, citations, prompt corrections and recovery after an interruption. Reading one ledger correctly cannot establish general long-context parity.

## Will the faster setting preserve the work?

The second archive was added after seeing the first task. It changes the domain, record format and arithmetic, uses the opposite of a common double-subtraction error, and switches reasoning only for the last question. Runs were ordered 1.8.6, beta, daily. All three engines started fresh. This is an independent development project, without a new sealed release test.

| Concert · 128K | First text | First answer | Write tok/s | Hypothetical | High follow-up | Reused on High | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Studio today | 197.38 | 203.61 | 47.19 | 2.56 | 200.06 | 0 | 406.23 |
| Unsloth beta engine | 154.68 | 167.56 | 22.97 | 1.26 | 169.66 | 0 | 338.48 |
| Medium batch | 158.84 | 164.37 | 51.58 | 1.14 | 156.89 | 0 | 322.40 |

All three first replies gave Copper Hall, 18:15, 78 seats, LV-891 and approval. They treated 177 as a net capacity, subtracted 99 once and rejected the unsigned proposal. On the hypothetical, all returned 64 with extra arithmetic rather than only the count. They then recovered 78, SC-39 and the 45-minute interval in one line. Switching to High cost a full reread in all three settings. The medium batch finished 20.6% sooner than the daily one here and 23.3% sooner on the dispatch. This comparison concerns two project families and changes several variables at once.

### The cost of a change at the very beginning

Qwen4 puts the reasoning setting before the messages in [RustingStrata 1.8.0](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/chat.rs#L317-L326) and [1.8.6](https://github.com/RustingStudio/RustingStrata/blob/v1.8.6/src/chat.rs#L1708). A setting change can invalidate the prefix. The 1.8.6 concert trial reused 131,366 positions on the second turn. The switch from direct mode to High reused zero of 131,462. The first generated token arrived after 155.63 seconds. The rest of that answer took about 1.3 seconds.

The separate 16K probe used the same follow-up and identical visible messages across the three calls. With 1.8.0, staying on High, switching to direct and returning to High took **1.35, 16.63 and 16.88 s** respectively. The engine reused 16,307, 0 and 49 tokens. On 1.8.6 medium these took **1.79, 13.60 and 1.04 s**, with 16,307, 0 and 16,415 tokens reused. All six named RA-592. The medium direct reply added extra explanation. The differing recovery is a single observed comparison, with different first replies. The operational advice is to choose the needed effort before a long read, keep that setting and the tool list stable, and route short checks onto compact evidence instead of changing the long session's header. Never reuse attention state across incompatible prefixes.

### Short decisions and application checks

Reading longer and deciding correctly are separate skills. On eight closely matched question pairs with a new server for each configuration and identical question order, the daily profile gave 13/16 correct meanings. Unsloth, the 1.8.6 default-size run, the 4,096 two-draft run and dynamic each gave 14/16. The 8,192 run gave 13/16. Requiring a single numeric answer after normalizing presentation gave 12–13/16. The dynamic configuration used 10.90 seconds across these prompts, the original 13.54, the 4,096 run 12.62 and the beta 18.98. Model startup is excluded. This sample does not resolve a small capability difference.

- **Wording and history.** A bin currently contains 19 items and seven were removed yesterday. The daily engine gave 19 after a shorter archive, then 12 when starting fresh. The dynamic engine gave 12 after the long dispatch and 19 from a fresh start. All six fresh configurations subtracted the five damaged kits a second time from a closing tally of 60. The same question can change with execution history. Adaptive placement and floating-point differences are possible contributors. The test does not identify a single cause.
- **Coding.** The original output cap of 55 tokens cut off the answer to a tracing task. A 384-token allowance let the model reach 3. The separate function-writing task exposed a more serious error. A sentinel on both sides counted an extra transition and yielded two runs in a one-element list. For one beta reply the six successive code blocks passed 1, 49, 1,093, 1,093, 1,093 and 1,093 of the enumerated inputs. The final block was correct but the user had asked for code only. A single correct implementation followed by unsolicited prose also missed that instruction. The wide RAM run delivered a correct implementation, while the original auxiliary and the dynamic and 4,096 archive runs delivered the off-by-one expression. On the concert rerun, the medium setup repeated the bad implementation while the beta again returned multiple alternatives ending in a correct implementation. These runs retest one function and are unsuitable as an overall coding comparison.
- **Vision and tools.** Every completed image check returned the correct order, blue circle then red square. At a clean auxiliary start, the original and beta took 2.84 and 1.97 s. The 1.8.6 medium batch took 14.64 s after the dispatch and 13.07 s after the concert. GPU margin warnings showed some vision work falling back to CPU. The beta took 2.13 s after the concert. The test does not provide a matched old-engine time after the concert. The chart evaluates recognition only. No diffusion model was loaded for these trials. The synthetic tool response carried both an unsigned draft and a signed record. All eight completed checks called the expected tool with the correct RQ-483 identifier and returned 47 and D-61. These checks test capability on an explicit request. They do not test autonomous tool selection in Studio.

**Excluded work.** The 8,192 persistent run was stopped after completing the three measured turns when the next auxiliary test started. The daily concert run finished its three turns and one short question. Its next 76-token auxiliary request then spent more than two minutes without yielding an answer while another multi-GiB prompt snapshot was being written. The isolated process had written about 18.94 GiB in total by the time we stopped it. The remaining auxiliary checks in that process are missing. Do not treat the disk observation as a timing distribution or a diagnosis of the storage hardware. Two preliminary startup or input preparation attempts also stayed out of the measurements.

## Searching for a smaller input

A local selection pass kept rare header and query words, linked record IDs and neighboring lines. On the 256K archive it selected 15 of 5,594 lines and took 36.73 ms for the scan. The daily engine processed **811 tokens** and returned all five facts in 8.88 s after selection. The same approach reduced the 128K dispatch to 810 tokens with an answer in 9.61 s. The 256K number describes the searchable source. Only the excerpts entered the model.

Two different problems disqualify this as a universal substitute for reading. Adding a separate closure with no project identifier left it out of both dispatch packets, although the concert packet retained it. On the original concert data, retrieval kept the needed records but the 1,221-token answer computed 17:40 plus 35 minutes as 18:25. All three full readers gave **18:15**. The short reply took only 8.77 seconds and was wrong. A better design would check global rules independently, verify time arithmetic and preserve an explicit route to the original document.

## Decision

Leave Studio on 1.8.0, Q8, chunk 2,048, MTP 1, with its current persistence. The strongest candidate for a separate long-project trial is RustingStrata 1.8.6, Q8, chunk 4,096, MTP 2, in-memory history 4,096 MiB. Validate recovery after restarts and media and tool use before making any change. It finished first answers 44.8 s and 39.2 s sooner across these projects, with generation above the daily rate on both. Unsloth came closer on first text, then spent more time generating. Compare equal starter states with the same active project and the same High policy before extending the result to the full application.

These tests consumed no hosted teacher, API or rental budget. The installed application, both GGUF language shards and projector stayed on their original versions. No adapter was trained or promoted. The test profiles and computational caches were isolated from the daily application. Verify reproducibility with the [offline kit](studio-engine-kit/README.md).

## Would GPU-Unlock close the gap?

A cold 262,144-token request must sustain roughly **1,317 input tokens/s** to reach the first text in the daily 199.08 seconds, before any additional overhead. The Q8 trial would need a **2.40× end-to-end gain**. Doubling the speed of every part would still take 239 seconds. The compact-cache trial needs 1.986× overall. If a portion of the request time halved and everything else stayed constant, the affected share would have to reach 2 × (1 − 199.079 / 395.366), or **99.3%**. Even extending a 63% throughput gain to the entire faster run would yield 243 s. These are hypothetical bounds.

The [upstream project](https://github.com/Zagitta/gpu-unlock) lists Linux and treats Ada hardware as experimental. A [Windows desktop RTX 4060 report](https://github.com/physicsdolphin/nv-uefi-unlocker/issues/124) measured about 57% and 63% improvements on selected FP16 and BF16 matrix benchmarks at size 4,096, with FP32 accumulation. Integer throughput was largely unchanged. The board differs from the one in this experiment. A [second Windows 4060 experiment](https://github.com/RedMatterGG/Windows-Gpu-Unlock-4060-Experiment/blob/main/README.md) describes firmware-specific requirements, boot security constraints and possible display loss. These are material trade-offs on a daily PC. None of these tests establishes the effect on these model files, lengths, kernels and Windows machine.

In the [earlier local 128K trace](Qwen4-clarification-4060/backend.md) with the older engine and fixed placement, integer matrix kernels took about 34.7 s, floating matrix kernels about 0.92 s, main attention about 60.1 s and explicit host-to-device copies totaled 407.4 GiB. Kernel names do not identify every eligible instruction. That experiment used a different placement, no projector and no parked history. It suggests where to look, without estimating the affected fraction of today's 256K run. Matrix throughput cannot add physical memory, increase PCIe bandwidth or eliminate a blocking snapshot. No GPU, driver, boot, security or firmware changes were tested.

A useful follow-up would trace both halves of the same input, identify eligible operations and estimate the possible time saving before considering hardware modifications. The safer first investment is measuring a long-project profile with asynchronous checkpointing and preserving the daily profile until repeatability, restart, session switching, phone and visual use pass.
