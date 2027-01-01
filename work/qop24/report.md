# When a short second opinion helped

December 15, 2026 · 8 GB RTX 4060 · SC117 Qwen4-35B-A3B UD-IQ4_XS

**Keep the ordinary application unchanged.** A second opinion helped Qwen finish a difficult lookup. Checking every case also slowed down straightforward work. The independent review missed its declared advancement criterion because a new unsupported claim appeared in the final answer on one project. That reviewer had deferred, so the claim cannot be attributed to an answer it supplied.

[Interactive explorer](../../outputs/Qwen4-live-assessment/explorer.html) · [Frozen plan](../../outputs/Qwen4-live-assessment/protocol.json) · [Session results](../../outputs/Qwen4-live-assessment/results.json) · [Comparison CSV](../../outputs/Qwen4-live-assessment/trial-table.csv) · [Teacher evaluation guide](teacher-guide.md)

## Three policies, twelve new projects

The same local student handled the same 12 synthetic projects under each policy. Ten projects took one user turn and two included a correction. All three versions could use the same tools and reader. The assistant remained in direct mode and could ignore the reviewer. A complete project required every requested handoff, supporting sources for factual answers, correct scope, and completion within 90 seconds per turn. A permission stop was a failure to deliver under the test conditions.

| Policy | Projects | Turns | With extra claims supported | Seconds | Median project | Correct jobs/min |
|---|---:|---:|---:|---:|---:|---:|
| N · Ordinary continuation | 8/12 | 10/14 | 8/12 | 269.4 | 13.9 s | 1.78 |
| F · Review with conversation history | 11/12 | 13/14 | 10/12 | 281.4 | 21.9 s | 2.35 |
| I · Independent evidence review | 11/12 | 13/14 | 10/12 | 233.0 | 17.2 s | 2.83 |

Both review policies paid for 18 tool-free calls with the same checkpoint. F received the full conversation messages followed by the task and selected records. I received a fresh instruction, the latest task and the same selected records. Neither reviewer received the full tool schema. These are end-to-end policy comparisons. The briefing role, previous context and resulting cache path differ between F and I.

| Review cost | Full history | Independent |
|---|---:|---:|
| Summed request inputs | 108,739 | 6,789 |
| Uncached input tokens | 68,104 | 5,289 |
| Generated tokens | 685 | 739 |
| Time inside the extra calls | 96.7 s | 41.7 s |
| Answer candidates passed to the agent | 11 | 10 |
| Deferrals | 7 | 8 |

The short review used 93.8% fewer total input tokens. End-to-end it took 48.4 fewer seconds than the history review on the same 12 projects. The time comparison to ordinary continuation is much less stable.

## Inspect the three gains

1. **31 · The unnecessary map.** All three first reached the same bulletin with the same preceding tool actions. The answer was Copper Pier. N read the page twice, made 44 searches and timed out while pursuing an optional lead. F delivered in 19.9 seconds and I in 15.2. This is the clearest practical recovery. The separate decision replays also show a generic instruction can work at this point.
2. **32 · Citation format.** N supplied the correct capacity, title and notice ID. The study required a URL. Accepting the named document on this one user request raises N to 9/12 and leaves F and I at 11. Both readings are available in the viewer.
3. **40 · A permission interruption.** N stopped at a notes-search permission prompt. The two reviewers returned CONTINUE, so no answer candidate reached the agent. Both reviewed sessions finished with the right uncertainty, then overstated what it means for a replacement train to be under arrangement. The difference in delivery could reflect request scheduling, cache effects or other execution differences. This is weak evidence for a benefit from the reviewer itself.

All three failed on **35**. Each looked in the local workspace and notes, without checking the available primary listing. No review triggered because no passage was read. The ordinary and short-review sessions claimed that the listings did not confirm a room even though they had not checked. A separate reviewer operating only after retrieval cannot repair a missed lookup.

## Did the additional thinking help on ordinary work?

On the eight projects all three delivered, N took 103.0 seconds, F took 176.9 and I took 136.3. Leaving out case 31 yields 179.4, 261.5 and 217.8 seconds respectively across the other eleven. These are post hoc sensitivity checks. Counting all cases is the primary result.

The observed net gain from I versus N was three projects. The descriptive paired 95% bootstrap range was zero to six. The time difference was −36.5 seconds with a range of −202.8 to +58.0 seconds. Compared with F, I delivered the same projects and its paired time range was −74.4 to −11.0 seconds. These intervals use 10,000 resamples of projects with seed 712413. A single run of 12 deliberately chosen families cannot establish ordinary deployment rates.

The revised requests on **41** and **42** passed in all versions. In 42 the short reviewer correctly deferred until new evidence arrived, then mistakenly treated a request for a source link as a request for a meeting link. It declined to answer a second time. The main agent retained control and gave the correct station and source. A reviewer's deferral must leave the ordinary route available.

## Did the draft itself change the decision?

Six exposed decisions were replayed separately. For each, the harness stopped at the first primary read, sampled the ordinary next action, got an independent opinion and compared a generic reminder with inserting a draft when a draft was available. It then repeated the original request byte for byte. No operation suggested by these branches ran. This measures a proposed next step, without testing what would happen if that action executed.

- On 31 the original request proposed another search both times. The reminder and the draft each produced a supported answer.
- On 33 the original and the reminder proposed additional searches. The branch with a draft answered. The original full agent session still solved this project.
- On 38 and 40 the unchanged request switched between an answer and another tool request. All six before/after pairs differed in the amount of cached input. Expert residency remained fixed. The observed variation makes a strong causal interpretation unsafe.

[Branch observations](../../outputs/Qwen4-live-assessment/forks/decisions.json) · [Replay plan](../../outputs/Qwen4-live-assessment/forks/design-v2.json) · [Excluded harness attempt](../../outputs/Qwen4-live-assessment/forks/aborted.json). A response framing error interrupted the first control after sampling. The subsequent six used repaired framing. The offline step [finish_forks.py](../../outputs/Qwen4-live-assessment/source/finish_forks.py) reads the separate replay folder after the original collector looked for the first primer in the primary directory. The main trial stayed frozen throughout.

## An expert-coverage diagnostic

The [coverage check](../../outputs/Qwen4-live-assessment/coverage.json) used 464 committed, post-prefill prediction positions across ten earlier synthetic tasks, counting one no-draft execution of each. Distinct repeats were checked by hashes. A layer and expert ID form one identity. Of 10,240 such identities, 2,092 did not appear in this small sample. Across all 252 choices of five tasks, a median 35.1% of identities unseen on those five appeared on the other five. The range was 27.7% to 51.3%. These overlapping splits are descriptive. The study concerns detection sensitivity and cannot identify expendable experts.

The tensor inventory shows three 2,048-by-512 matrices per routed MLP. A single additional expert selection in every one of the 40 trunk layers involves 125,829,120 additional matrix elements across depth. This quantity is distinct from the size of a single expert and from elapsed wall time. A wider inference configuration still requires a direct quality and speed comparison. The current observer records verified decoding positions. Its prefill vocabulary snapshot does not supply an all-token prefill router trace.

## Controls and next decision

The 36 native sessions used the bundled Desktop agent and temporary synthetic workspaces on three separate engine instances. Every order occurred twice. The first request fingerprints matched across arms for all 12, and the first eligible primary observation and preceding action sequence agreed on the 11 projects that reached one. Subsequent call IDs and cache states can differ. The session wall time covers all review, retry and tool work. Priming, profile setup, grading and waiting for a user are excluded. Three client usage frames were missing at terminal events. The [engine records](../../outputs/Qwen4-live-assessment/results.json) retain the charged work and the original outcomes.

A verified page made the reviewer eligible during the first 62 seconds. A second call required a prior deferral and a new primary record. The reviewer could propose an answer only with an observed source URL. A missing candidate left the ordinary model to proceed. No permission was granted by this experiment. The 384-token review cap, 1,536-token direct foreground cap, fixed 963 slots and 4,096 MiB parked history are controlled research settings. The test has no live public search, user memory or new 128K benchmark.

**Next experiment.** Compare an ordinary continuation, a brief reminder and an independent reviewer only on decisions where a stalled search, changed authority or a missing field can alter the answer. Add a pre-retrieval check for cases like 35 and repeat under ordinary adaptive placement. Include identical no-op branches with matched prefix reuse. Count unnecessary checks and unsupported extras as well as recoveries. No model training, rental or deployment change followed this study.

Uses RustingStrata by Vasyl Trefilov. [License](../../outputs/Qwen4-live-assessment/LICENSE.md)
