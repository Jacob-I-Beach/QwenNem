# One agent, verified local profiles and a 128K Inkling trial

December 28, 2026 · Windows · RTX 4060 8 GB · 32 GB system memory

[Timing explorer](studio-engine-kit/portable-profiles/index.html) · [Local profiles](studio-engine-kit/portable-profiles/profiles.md) · [Offline verification](studio-engine-kit/portable-profiles/README.md)

**Keep the installed engines.** The alternate build did not deliver a reliable speed increase. The installed Inkling read both 128K inputs successfully, but they took roughly 52 minutes together. A model that can use a large document still needs an efficient way to return to it after an edit. Keep 64K for everyday Inkling and preserve the original Qwen configuration.

## What was held fixed

All direct trials used the installed original Inkling 2 Mini IQ4_NL and its matching vision component. The controls used text only. A seeded synthetic dispatch ledger includes a remote shipment, a return, a destination with a misleading unsigned draft and an absent deposit. The second version replaces one late line with a signed correction. Each fresh engine received the original first and the update second. The input hashes, temperature zero, Medium effort, seed 85 and 1,536-token output limit were fixed in advance. Cold model launches can benefit from an already warm operating-system file cache. The runs used the actual adaptive serving policy. No fixed-placement weight comparison is implied.

## Two changes, separately and together

| 8K route | Launch seconds | Two requests in seconds | Input tokens/s | Generated tokens/s | Delivered |
|---|---:|---:|---:|---:|---:|
| Installed, first | 13.52 | 150.06 | 331.4 | 23.7 | 1/2 |
| New build, changes off | 6.94 | 148.10 | 331.0 | 24.2 | 1/2 |
| Reuse host conversion | 6.76 | 146.62 | 334.3 | 24.4 | 1/2 |
| Both changes | 6.77 | 149.14 | 337.2 | 23.7 | 1/2 |
| Skip absent calibration | 6.71 | 148.66 | 337.9 | 23.8 | 1/2 |
| Installed, repeat | 6.76 | 146.39 | 336.5 | 24.4 | 1/2 |

The second installed launch also took about 6.8 s. Every route generated exactly 841 tokens for the ordinary case and hit the limit without a visible answer on the correction. The prior [90,368-value CPU equivalence check](studio-research-recovery.md) did not predict an application benefit.

At 24K the combined route finished in **297.73 s with one delivery**. The installed engine took **274.90 s and delivered both**. On the first question, input processing differed by just 0.05 s. The combined build wrote 620 tokens and the installed one wrote 961. On the correction, the combined route hit the limit while the installed route completed after 687 tokens. A difference in response length is consequential to the user, but attributing it to an arithmetic kernel needs independent repeats. The faster per-token decode in the combined build was insufficient to win on elapsed time.

A diagnostic build completed the 8K correction in 1,649 tokens under a wider 3,968-token allowance. A separate installed retry, with the original lead-in reproduced, still reached 3,968 without an answer. Those retries ran alongside development builds and had different prior engine states. Exclude their timings from the main comparison. Raising a limit can rescue a missed output and can also prolong a stall.

## What 128K meant on the card

| Input | Reused | Read time | Total time | Delivered answer |
|---|---:|---:|---:|---|
| 59,515 | 0 | 339.64 s | 427.17 s | ORCHID, 64 cartons, UNKNOWN |
| 59,530 | 0 | 338.83 s | 384.54 s | ORCHID, 62, UNKNOWN |
| 131,092 | 0 | 1,489.76 s | 1,546.06 s | ORCHID, 64, UNKNOWN |
| 131,107 | 0 | 1,488.31 s | 1,568.70 s | ORCHID, 62 cartons, UNKNOWN |

The exact checker accepted two of these four replies. The revised usability check accepts all four. The unit “cartons” is consistent with the requested three comma-separated fields. This distinction was added after inspecting the first 59K miss. Both scores remain available. These are variations of one exposed development family. Two correct long answers cannot establish broad long-context competence.

The 135,168-position test made room for a full 128K input plus a response. The second prompt changed a line near the end of the same large message. It did not extend an unchanged conversation. No positions were reused. This does not predict ordinary append-only follow-up speed. The separate 64K Studio return checkpoint was disabled for this direct test.

Input rate dropped from 336.5 tokens/s in the installed 8K repeat to 265.0 at 24K, 175.5 near 59K and 88.0 at 131K. The corresponding generation rates were 24.4, 18.5, 14.6 and 9.3. The long pair reached 7,295 MiB of sampled total GPU use. The smallest sampled available system memory was 6,117 MiB. The engine reported that one temporary buffer used part of the configured GPU reserve and there was no room to rebuild the expert pool. Peak allocated bytes between samples are unknown.

## An allocation test worth following up

An instrumented short run recorded 2,048 input rows, a 2,048-row workspace and a 24-thread Rayon pool even though the common launch arguments specify a chunk of 256 and eight threads. These are different controls. The count of workers available to Rayon does not measure the number active at each moment. There were 430 IQ4_NL and 60 Q8 expert slots at the start of this short probe.

Three allocation-only launches then used the same 131,092-token fixture and installed engine, 135,168 positions, Q8 state and 768 MiB configured margin. Only the temporary prompt workspace setting changed between probes. The tests stopped after the first observed input progress report.

| Temporary rows | IQ4_NL slots | Q8 slots | Pool rebuilt | Sampled GPU MiB |
|---:|---:|---:|:---:|---:|
| 2,048 | 0 | 0 | No | 7,008 |
| 1,024 | 142 | 2 | Yes | 5,920 |
| 512 | 231 | 20 | Yes | 6,208 |

The middle setting had the lowest observed startup memory. The smallest left the most expert slots. Neither has a measured full-job advantage yet. Run both on the same complete correction with a new document family, varied ordering, memory pressure and an interrupted return. Smaller batches can slow the initial read. Test a segmented checkpoint for revised source material separately. Protect the entire shared prefix and invalidate on any changed evidence. Never restore permission for a side effect from a cache hit.

## The same two questions in a clean Studio Project

The isolated Windows service used the packaged web client, the original High profile, the installed Inkling engine, a new conversation and live public sources. The service owned its own history and settings. The first attempt was interrupted at a permission prompt the harness could not answer. Its test daemon reported an unclean shutdown. I confirmed its model and service were gone before restarting. The complete replay used one-time research approvals. No private text, model outputs, screenshots or raw telemetry are included here.

| Measure | Earlier chat | Replay before the final source hints |
|---|---:|---:|
| Initial comparison | 191.99 s | 472.79 s |
| Follow-up requesting web evidence | 1,067.05 s | 328.35 s |
| Full two-turn clock | 1,259.04 s | 801.13 s |
| Foreground requests | 16 | 8 |
| Tools | 16 | 7 |
| Observed compactions | 1 | 0 |
| Time reading model inputs | 280.65 s | 333.28 s |
| Time generating tokens | 727.19 s | 308.74 s |

The first answer proactively consulted local configuration, searched and opened public sources. It identified both quantizations and correctly avoided predicting speed from disk size. It then ranked the models using evidence about one side and wrongly claimed there was no public benchmark page for Inkling. A follow-up found the [publisher’s results](https://thinkingmachines.ai/news/inkling-2-mini/), but the answer still combined a family limit for one model with an active chat allocation for the other. Both the [Qwen card](https://huggingface.co/Qwen/Qwen4-35B-A3B) and the [Inkling card](https://huggingface.co/thinkingmachines/Inkling-2-Mini) describe up to about one million positions. Both installed headers were checked independently. Neither specification sets Studio’s current chat budget.

The [original Qwen figure](https://qianwen-res.oss-cn-beijing.aliyuncs.com/qwen4-35ba3b/score.png) includes a common DeepSWE v1.1 row. A lead to the figure was present in the first Qwen read. The replay never requested the picture and never used that row. The earlier assistant had read it correctly despite its display failure. The same number on two benchmark versions does not make their protocols identical. A vendor figure does not measure the edited quantized model on this PC.

This replay took **36.4% less elapsed time** with less complete comparative evidence. It was a single naturalistic run under changing sources, sampling and application conditions. Six public actions required one-time decisions. The full clock retains the test operator's waits. The interruption and the initial service checks sit outside that clock. No causal speedup is claimed.

The assistant's permission checks displaced the active context. The foreground recovered a 12,288-position opening prefix after several reviews, then paid to reread later evidence. On one request the 21,759 input positions included 12,288 cached ones, and reading took roughly 42 seconds. The cost of obtaining a page and the cost of returning to the agent after obtaining it are distinct. A useful next experiment would protect the active request during a read-only review, then measure effects on permission decisions, repeated reads and completion.

## What reached the application

**One Local catalog.** Discovery, the picker, effective settings, launch, environment facts, image handoff and internal Workpad requests use verified profiles. A fresh setup waited for a model. Adding the approved Inkling files without a receipt made only Inkling available. A separate Qwen-only installation worked from the portable model directory without the legacy model directory. Both configurations answered the same small arithmetic check correctly on the card. With both installed, the client started on Qwen, switched to Inkling High and confirmed the matching engine. Unknown, incomplete and changed bundles cannot inherit a working profile by filename alone. Missing saved routes are rejected. These smoke tests used a private packaged service and browser client with phone binding and external desktop helpers absent from the test. They do not certify a public installer or a physical phone.

On this installation the first content scan verified nine files in 36.616 s. A second check validated their unchanged file identities in 0.009 s without rereading the weights. The cache is a performance measure in trusted local app state. The installed engines and weights are unchanged. Initial scan cost, repeated verification and engine loading are different measurements. [Per-model qualification and boundaries](studio-engine-kit/portable-profiles/profiles.md)

**Source and context awareness.** The environment tool now gives the appropriate first-party release link and family context ceiling with each recognized local profile. It labels them as leads. An isolated local-only follow-up returned both links and the separate Studio window sets using a single environment call. The complete research conversation has not yet been repeated with these last hints. No claim of a solved research policy follows from the lookup.

**Review time.** The six short review requests in the completed replay took 15.00–17.78 s of engine time each. All six public calls displayed manual approval. The first Auto deadline had been 10 s. In a separate profile with a 35 s allowance, a public search, page read and chart retrieval completed without manual clicks. A fresh public search on the final defaults also needed no click. The tasks and sampling varied. The timeout is now 35 s for the first Auto stage in managed Local unless an explicit limit is set. Preserve the decision policy, permission lists, cancellation, error fallback, second stage and Connected profile. Keep testing the denial path and busy-device behavior.

**Stopping at an exact deliverable.** A search returned the exact address requested. The original stop hook blocked that answer and demanded a page read, after which the reply included an unrequested explanation. On the saved prefix the revised hook accepted the same URL. The live link-only request on the final build used one search and returned only the address in 107.70 s of driver time, versus a search and read in 163.74 s. It is a single illustrative contrast. The narrow exception requires a successful search hit from the same turn and an exact address with no extra claims. Explicit verification and factual citations retain the existing evidence checks.

**Image delivery.** A separate direct request fetched the identified public chart. The stored image matched the approved 1,953,797 bytes. The real client decoded 5,400 × 3,600 pixels and showed the figure with activity collapsed in 976 and 420 CSS-pixel viewports. This validates delivery when asked. Choosing to retrieve the right figure unaided remains open.

Local development only. No weight update, external teacher, rental, human vote or release-exam access. The next step is a matched recovery experiment across both models. Test protecting the current conversation during permission checks on new research, file and correction projects, preserving all authorization, cancellation and evidence rules. Follow with a full long-document comparison of smaller prefill workspaces and changed-prefix recovery. Leave the R5 hold in place.
