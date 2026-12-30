# Studio Runtime Phase 3 · finding evidence and returning to work

December 30, 2026 · RTX 4060 8 GB · Windows · 32 GB system RAM

[Open the offline explorer](studio-engine-kit/runtime-phase3/index.html) · [Study kit](studio-engine-kit/runtime-phase3/README.md) · [Methods and sources](studio-engine-kit/runtime-phase3/research.md)

## Decision

Installed the shared research and scoped recall changes in Studio Local. Preserve the installed Qwen and Inkling engines. Qwen stays at its native baseline with 128K, Inkling at 64K. The research engine can now recover a substantially larger working set. General gains from changing either model's weights remain open.

## How much did returning cost?

The isolated Inkling 1.9.1 worker received the same five requests on a 27,060-position register. Two independent model calls interrupted work on the register. Both trials returned the correct pier, account and amended seal, plus both unrelated review tags. The rendered request fingerprints and output lengths agree. The host's private recovery tag is outside the request fingerprint.

| Timed work | Earlier ceiling | Expanded ceiling |
|---|---:|---:|
| Initial model request | 126.778 s | 125.734 s |
| Two unrelated calls combined | 20.282 s | 20.248 s |
| First return | 116.260 s | 9.488 s |
| Second return | 118.218 s | 8.660 s |
| Input processing within those returns | 218.857 s | 2.592 s |
| Total from the five request clocks | **381.538 s** | **164.130 s** |
| Returned positions on the two continuations | 0 and 0 | 27,060 and 27,086 |

For this job, request time fell **57.0%**. From the first interruption onward the measured reduction was **84.9%**. The earlier 24,576-position limit forced two complete input reads. Both runs used the same binary, model, seed, settings and scripted inputs. Worker launch and model validation are outside this clock. The first compilation and startup took 152.67 seconds. The two measured launches after validation took 5.50 and 4.92 seconds. The initial pilot with a 128-token output allowance restored both states but all five replies were blank. It failed the delivery check. Both main trials used the same 1,536 allowance.

This is one matched sequence on a development engine. The expanded arm ran first. CPU tasks overlapped the experiment. During the control, local build work overlapped two low-RAM samples. The minimum was 299 MiB. We did not measure how much of that pressure was caused by the build. Input reads otherwise measured 107.7, 108.3 and 110.5 seconds there. Treat the exact elapsed ratio as descriptive. The reuse counts show the mechanism directly. The earlier comparison in [Phase 1](studio-runtime-phase1.md) illustrates why a daily timing claim still needs an installed reference.

On a separate museum record, the expanded worker recovered 41,883 and 41,905 positions. The largest observed payload was 822,613,901 bytes. All five calls were correct in 261.808 seconds. This crosses the old 640 MiB cap. The configurable 49,152-position ceiling remains untested at the boundary. One edited prefix and one owner mismatch each rejected a valid saved image and reread the request correctly. None of this expands the context allocation itself.

## What reached the model?

The passage experiments used 20 original documents and 15 additional documents, with opposite-action pairs grouped. Every page included a plausible distracting passage. Before the short-page optimization, the keyword reader, sentence model and joint scorer returned the answer on 15, 19 and 20 of the initial 20, then 12, 13 and 14 of the next 15. In the initial 20 the joint ranking still put the distractor ahead 15 times. A separate hand-written ranking rule improved first position but lost an existing delivery. It was withdrawn.

The final reader first checks whether a short source can fit intact. For longer prose it combines keyword matching, an optional local English sentence encoder and a question-passage reranker. Explicit pagination, fragments and technical lookups retain their own paths. This is within-page location after a source is available. Discovery and denied-page access are separate issues.

| Relevant passage delivered | Earlier | Phase 3 | Gained | Lost |
|---|---:|---:|---:|---:|
| Original short documents | 27/35 | 35/35 | 8 | 0 |
| Longer variants | 25/35 | 32/35 | 7 | 0 |
| Per-page budget for a two-page comparison, longer variants | 22/35 | 32/35 | 10 | 0 |
| Per-page budget for a three-page comparison, longer variants | 22/35 | 31/35 | 9 | 0 |

The single-page return on all long variants rose from 104,292 to 104,408 characters. Median reader time rose from 2.34 ms to 1,091 ms on the desktop during concurrent work. Short returns used 76,945 vs 62,923 characters. Longer variants reuse the same questions and add distractors. The counts are neither independent trials nor measures of answer accuracy. Three long-page misses remain. The competing passage was present in all 35 new long-page packets.

## When to stop

A new version, a different field, a manual and a first useful secondary source can each justify another action. Reordered subsets, an identical mirror and a second appearance of a stale paragraph should not reset a failed search. Studio now treats mixed comparisons, changes to a final destination behind a redirect, absent editions and truncated excerpts differently. A current lookup cannot use an old alias for a superseded numerical claim in the checked case.

On 40 mock operations, the aggressive rule cut search dispatches from 28 to 20. It also skipped attempts for new source types, so it was withdrawn. The narrower implementation preserved 28/28 dispatches on that workload. An additional packaged-process test suppressed three redundant requests while allowing a manual, specification, correction, new edition and fresh turn. The one-step client intervention requires two complete matching stalled batches, with no productive sibling. That branch has controlled tests. No general search-volume or autonomous stopping improvement is inferred. In a later refinement, repeated reductions of the same unsuccessful query received an advisory that preserves specific new leads.

## Real Studio behavior

Across fourteen High attempts there were 116 recorded worker calls. Nine replies were supported, three had correct central results with material issues, and two attempts were stopped. These manual grades span five prompt families, including multiple passes with the same materials. Treat them as diagnostic cases. Some client builds and sampling paths differed. Answer quality was assessed from the delivered text and the actual receipts. These are engineering reviews, with zero human preference votes.

- **Rehearsal handbook.** The earlier workbench retrieved block 90 on read three in 77.833 seconds. The first integration took two reads and 42.291 seconds. A flag shared with Study had disabled the optional encoder there. Correcting that guard took the next run to three reads and 83.724 seconds. A score threshold had discarded the correct runner-up. Preserving one second candidate when independently near the top recovered it on two failed focus queries. The final Qwen attempt used one read in 54.558 seconds and cited the right block. The first query varied. Replay of 17 requests on the same handbook surfaced the target 5, 9 and 11 times with the prior, joint and revised joint approaches. The prior reader missed even the final query. These are repeated exposures on one source.
- **Authority and attribution.** Qwen followed the linked council correction to 21:15, separate from 21:30 and a rejected 23:00 proposal. It correctly left the feature narrator unidentified but volunteered an unsupported guess about a festival guide. The available passage said the festival catalogue used credits from the English production.
- **Unresolved public search.** In the earlier trial the system used ten tools, considered search-engine pages and finished in 87.343 seconds. Adding a local advisory after shrinking related empty queries led to three searches and an accurate unresolved answer in 69.358 seconds on repeat. A separate browser call was attempted in the earlier turn. There is no successful browser evidence in that result. The later search did not require the stronger client pause. The specific warning was present on the third receipt. No matched causal generalization is implied.
- **Ambiguous catalog.** On the first attempt the assistant withheld the date but overstated what an empty search could exclude. During the rerun, the assistant inspected an unrelated application file in the disposable environment. The driver stopped it after 13 tool results at the 92-second check. The threshold was checked periodically. The agent still needs to distinguish an ambiguous source from a missing web field.
- **Live documentation.** Both questions about [Python 3.13 Path.glob](https://docs.python.org/3.13/library/pathlib.html#pathlib.Path.glob) returned the correct default, keyword and version. A provenance check rejected a mismatched quote in the first draft. The correction included unnecessary discussion of the draft. The later answer had no rejected quote and ran slightly longer, 56.843 vs 52.376 seconds. That run cannot confirm the effect of the revised repair wording.
- **Inkling.** The initial attempt recovered eight times, returned the correct instruction on reads seven and eight, and still had no completed reply at the 360-second limit. The later attempt opened the overview, asked the complete question, received block 90 and returned the correct control and source. Its turn took 152.505 seconds in the native ledger or 154.94 seconds from the driver. Two successful state returns recovered 14,139 and 16,005 positions. The controlled direct test carried the larger states. The two chat attempts cannot isolate how much came from sampling, the new hint or the revised ranker.

These development conversations used the disposable Windows service and a browser-driven composer. The public documentation question is separate from the synthetic website fixtures. Response time includes model preparation during a turn and excludes initial package verification and model selection. [Recorded observations](studio-engine-kit/runtime-phase3/live.json) · [Actual focus replays](studio-engine-kit/runtime-phase3/paired-reads.json)

A local recall query surfaced its own active request. Replay of the exact synthetic session showed the original and alternate prompt IDs both retrieved that question. The correction hid it for both IDs and made it available again on the next turn. Separate tests retained earlier turns, another chat, and notes. The full index remains intact.

## Next decision

Require transfer on multi-source tasks where a follow-up either supplies a decisive exception or repeats a settled answer. Include denial, changing source and no-source controls. Compare the installed engine, same-build old limit and expanded worker in reverse order without a concurrent build. Count interruptions, actual readbacks and first usable results. Keep a separate test for handling ambiguous catalog requests and evidence visible before an unnecessary operation. Leave D4 independent, R5 paused and release families closed. No training, rental, hosted inference or GPU driver change.

Uses RustingStrata by Vasyl Trefilov.
