# C2.4 · Cross-application work, task history and visual memory

December 26, 2026 · Windows Local · 8 GB RTX 4060 · 32 GB RAM · SC117 abliterated Qwen4-35B-A3B UD-IQ4_XS

[Explore the two changes](studio-engine-kit/cross-app/index.html) · [Offline checks and engine patches](studio-engine-kit/cross-app/README.md) · [Earlier task control](studio-task-control.md)

Uses RustingStrata by Vasyl Trefilov.

**The strongest result was removing a repeated visual bottleneck.** The median of the 12 measured image requests fell from 9.992 to 2.920 seconds. All 24 answers met the exact checks. In a separate cross-app exercise the old desktop blocked the right edit, while the replacement completed and verified it. The evidence concerns the assistant and its inference runtime. Training progress, broad transfer and parity with a named flagship require different tests.

## What the engine changed

Visual encoding occurs before text prefill. On this machine the fixed 4,096-row text workspace occupies about 1,160 MiB. The earlier free-memory check compared raw available bytes with the visual allocation estimate. The encoder also enforces a 512 MiB reserve. A request could appear to fit and then fail during a series of smaller allocations. Those parts returned to the CPU. One control run also went from 727 to 574 reported GPU expert slots after the free space fell below the estimated requirement.

The new path compares the estimate plus the explicit reserve against free memory, after synchronizing. When the independent text workspace can bridge that gap, the engine releases the idle temporary buffer while projecting the new image. It rebuilds the buffer before text prefill. Vision work on its own stream must finish first. The implementation does not evict experts or shorten the conversation to create room. It skips this intervention for a hit in the image cache. The configuration tested and enabled is fixed single-CUDA at Studio's 128K setting. Other capacities retain their prior policies.

Across the twelve measured loans, all restored 4,096 rows with 727 expert slots. Median release plus restoration time was approximately 39 ms. That internal figure excludes possible graph setup on the next forward pass. The end-to-end times below include follow-on processing of the image question. Separate release tests cover a simulated allocation failure, a typed device error and retrying a reduced workspace at the next uncached image. A smaller allocation can temporarily slow text if external memory pressure prevents a full restore. A complete failure is reported as an error.

## Measurements

The controller used a 1,120 × 740 browser viewport and a 554 × 392 contextual view on each of three synthetic visuals. We asked for two marker colors in order, the tallest bar's color and a printed code. Both policies used the same diagnostic binary and identical images, questions and decoding parameters. We ran the original policy then lending in forward order, then lending and the original in reverse. Each process started fresh and warmed up with a text request. The comparison below covers first-time image requests. The other operations checked returns, a pair of already encoded images, and arithmetic.

| Policy and view | Median request | Total for six | GPU vision blocks | Correct |
|---|---:|---:|---:|---:|
| Earlier policy, full | 19.019 s | 97.575 s | 1/6 | 6/6 |
| Earlier policy, focused | 7.452 s | 41.013 s | 2/6 | 6/6 |
| Lending, full | 3.106 s | 19.244 s | 6/6 | 6/6 |
| Lending, focused | 2.294 s | 14.328 s | 6/6 | 6/6 |

The schedules gave six-image medians of 10.412 and 4.031 seconds for the earlier policy, and 2.699 and 2.920 seconds for lending. Some controls were already quick. The 759 logged fallback events in the two original runs are individual internal operations, not 759 failed requests. The revised path recorded zero in the same comparison. Expert counts do not establish identical routing decisions. Reversed orders are correlated measurements of three graphics, and the hardware was not thermally locked. A general throughput multiplier would go beyond the evidence.

## Choosing what to see

With visual approval, the browser can send an individual control, one complete figure with surrounding context, or the viewport. A focused view needs a visual question and one eligible graphic. Multiple figures, ambiguous comparisons, clipped panels, significant overlays and layout questions keep the full view. The host labels the actual scope. This is a geometry heuristic. It cannot infer every meaningful relationship between distant page elements.

The test driver inspected the actual JPEG dimensions and masked areas. A 380 × 200 canvas gave a 532 × 376 image. A related case with a caption farther below the graphic expanded to 532 × 518. A field in the included margin remained masked. On the first live test Qwen removed the word diagram from its visual question. It asked about a blue rectangle. The full view worked, but exposed a selection problem. The subsequent rule considers shape-specific requests as well as named graphics and retains the broader-view exclusions.

## Crossing a real application boundary

We used an isolated browser with synthetic rendered data and a separate Windows program. The fixture contained a historical bay, a newer bay for the same route, and a different current route. The exact same prompt instructed Qwen to keep the page read-only and put the current Heron bay in the Windows Bay field. No real site, personal document, submission or account was involved.

| Observation | Earlier Studio | C2.4 first trial |
|---|---|---|
| Source and destination | Found V-62 and the correct Bay control | Found V-62 and the correct Bay control |
| Outcome | The page restriction blocked the native edit. The driver stopped at 140.2 s with Bay unchanged. | Verified V-62 in 41.7 s, with Reference and Note unchanged. |
| Proposed tool actions | 8, including a second read, tab lookup, scrolling and an unnecessary image | 3, opening the page, inspecting the app and entering the value |
| Approval decisions | 4 | 3 |

The old model chose the right text. The prior host incorrectly treated a read-only source as an instruction to block a requested edit elsewhere. The new handler separates an explicit edit in a named app from the source restriction. Windows still asks before writing. The approval includes the earlier displayed value and the replacement. The native helper checks document and control identity, rechecks the old value before dispatch and verifies the same field again in the final view. A change between visits can stop the request. A field readback does not prove that a file was saved. Windows UI automation cannot make arbitrary third-party changes atomic.

This is one paired task. Multiple software components differed and the earlier run overlapped compilation. It establishes a reproducible mechanism and a completed case. It is not a speed ratio or a universal success rate.

## History, edits and recovery

A scripted person changed Reference to MY-CHANGE after the approval card appeared and before the write. The host blocked the pending operation. The driver then changed Bay from V-62 to NEW-BAY before asking for progress. The assistant used status only, reported the verified historical value and acknowledged uncertainty about the interrupted edit. A fresh inspection recovered NEW-BAY and MY-CHANGE. The diagram task later put TIDE-74 into Bay and preserved the manual reference and note. A read-only comparison checked both applications again.

The history contains up to ten time-stamped operation outcomes per chat, for at most twelve recent chats and twenty minutes per event. It contains no field contents, URLs, titles, images, usable control IDs or approvals. A later read no longer erases a completed operation. Older entries can expire or be displaced, and restarting the host clears the record. The model can still use ordinary conversation history when discussing specific values. It must separately establish current state.

## Independent 131K check

The first extended exercise was deliberately sparse. Three short labels were separated by long runs of repeated filler. The engine consumed 131,287 positions and the first answer normalized to “prkdeck5” instead of “PK5”. This happened before any image was supplied. The scripted follow-up included the expected response in the assistant turn. It reused 131,282 of 131,308 positions in 1.067 seconds after six image questions. That is a cache result. It does not establish unaided recall.

We replaced that probe with a synthetic dispatch archive of 5,200 records. Opening, middle and closing sections held the port, gate and vessel for each of two routes. Every question was a separate request with the full archive and no assistant response. The user text changed near the end. A separate two-image task interrupted the first route and its follow-up. The second route had never been requested. The off and on policies used the same release executable. The additional checkpoint was a different, experimental build.

| Request | Earlier policy | Vision workspace | Experimental extra checkpoint |
|---|---:|---:|---:|
| Read 131,197 positions, MARIGOLD | 147.48 s | 147.57 s | 146.45 s |
| Two-image interruption | 9.63 s | 6.78 s | 6.75 s |
| MARIGOLD with a different question suffix | 143.81 s | 144.54 s | 8.23 s |
| First question about JUNIPER | 144.68 s | 145.02 s | 9.73 s |

The answers matched on all four requests across all three configurations. The two route joins were Dover, 27, Swan and Perth, 64, Crane. The picture code was TIDE-74. With the daily engine, even a late change in the same user message caused the longest matching saved state to fall back to the 32-position system prefix. An unchanged earlier message followed by a regular new message has a different shape. Do not extrapolate this slowdown to every follow-up.

The experiment added an exact intermediate state to the existing RAM pool. It chose a position aligned to the prefill block size and kept space for the last part of the request. It did not store a computed answer or promote the archive into the system message. The normal cache still requires a matching token prefix, owner and compatible state. The first checkpoint covered 127,008 positions, took 298 ms to save, and occupied 1,749,678,080 bytes. Both subsequent questions reused 127,008 positions instead of 32. The archive was unchanged and the queries had identical input fingerprints across configurations.

These results come from one constructed document and a fixed sequence. They are a reason for further testing. They cannot establish an across-the-board gain for large projects or a general increase in reasoning ability.

### Why the extra checkpoint remains experimental

A controlled edit changed Dover to Milan near the start of the record. The old state was correctly ineligible. The next request reused zero positions and returned “Milan 27 Swan” in 145.66 seconds. At the new intermediate boundary only 672,681,472 bytes were available under the existing limit. The engine declined the 1,749,678,080-byte replacement. The following request reused only 32 positions and took 143.73 seconds. Its answer for the other route remained correct. Some previously parked states had also been evicted.

That makes the next question more precise. Can the engine retain the most valuable shared state while accounting for a near-duplicate full history, competing conversations, and superseded revisions? A promising test would compare one checkpoint per active document with the current policy at the same 4 GiB budget, with alternating documents and late changes to independent sources. The application must never reuse an incompatible prefix or assume a different chat supersedes an older record. Before deployment, test realistic memory pressure, long-scroll behavior, early corrections, compactions and loss of opportunities to restore other sessions.

## Windows transfer and compaction

A second test used two disposable Windows applications. PassBoard showed archived and revised entries for different groups. The student identified the current Otter entry, calculated 18 paid minus 4 returned and put only 14 into the Reference field in DeskSheet. Independent inspection confirmed that the two other fields were unchanged. The button event ledger showed no archiving. The task took 21.98 seconds with three approvals. A later turn replaced Bay from a diagram while preserving the revised reference.

A manual compression command produced a real Studio transcript checkpoint. It reported 19,630 original tokens and an estimated 15,370 after compaction. The test driver initially left the command picker open. The measured 82.59 seconds includes the extra command interaction and is unsuitable for comparing compression speed. The status turn was submitted only after confirmation. It used a single status action with no page or window approval and described the historical total and graphic correctly. The wording used “current” once when only a historical readback was available. The next explicit inspection recovered SECOND-EDIT in Reference and TIDE-74 in Bay. This is evidence of task continuity in a running host with both the conversation summary and the task record available. It does not isolate their relative contributions or test a full application restart.

The runtime-identity test also recovered the actual engine, version and context. The reply included unrequested model and vision details and omitted the full Studio modification label which the tool supplied. Keep exact response scope as a model-level failure candidate. The original cross-app test's later command and an intended follow-up were concatenated by the driver, so that final line was excluded from the conversation comparison. None of the scripted approvals are human preference labels.

## Completing a graphic transfer

In the repeat Qwen omitted its visual question entirely, and the first implementation kept the viewport. A small per-turn intent signal now preserves whether the user requested a single figure or the broader view. It contains no prompt text or authority. It is consulted after visual approval. If a comparison or layout question needs the surrounding context, the full viewport takes precedence.

In a subsequent native run, the model again issued a visual request without a question. The worker used the figure. The image-token grid was 17 × 12, down from 35 × 23. The reader returned TIDE-74, and independent Windows readback confirmed it. The full cold task took 65.15 seconds, including startup, four scripted approvals and an unnecessary attempt to click an edit-only control. A smaller visual input cannot remove all of that overhead.

On a subsequent Osprey transfer, the student tried to click a field that supported direct typing. The host rejected two attempts, and the driver declined an unnecessary image. The field remained unchanged and that attempt failed. The feedback for edit-only controls now explains how to type directly. It never silently converts a click into an edit. In a separate fresh chat with the same question and the same starting fields, Qwen reread the page, inspected the destination, typed B-90 and verified the result. The repeat took 42.84 seconds. The first attempt and the repeat are both retained. An exposed retry cannot prove transfer.

## Decision

Ship the measured visual memory policy in the ordinary 128K Windows profile, bounded browser coverage, native readback and recent cross-app progress. Keep the extra document checkpoint as an isolated research build. No model fit, retraining, firmware changes or rental were performed. The desktop is the only device tested. The browser test used a synthetic page transport and the Windows work used test applications. Outcomes on arbitrary sites, personal accounts and other machines are unmeasured.

Freeze this version as the working application baseline. Before further broad UI expansion, compare the same student with supplied evidence, the full app and the minimum required tools on a small, fixed set of previously unseen projects. Identify which incorrect decisions remain after host defects and stale evidence are eliminated. Treat an untrained higher-precision export as a separate test of lineage and quantization before purchasing training. Keep the question-checkpoint branch independent. [Six development contrasts](studio-engine-kit/cross-app/decisions.json)
