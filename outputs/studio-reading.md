# Live reading and checkpoint comparison

**Later release.** [One Studio with per-chat context](studio-chat-context.md) supersedes the workspace-switching instructions below. The original measurements are unchanged.

20–21 December 2026 · Windows • RTX 4060 8 GB • 32 GB RAM
[Interactive timings](studio-engine-kit/live/index.html) · [Anonymous engine receipts](studio-engine-kit/live/measurements.json) · [Idle writer](studio-engine-kit/idle/README.md) · [Earlier engine trial](studio-engines.md)

**The isolated 1.8.6 build kept nearly the same foreground speed as the RAM-only control and recovered a real 256K prefix after a process restart.** Everyday remains the default. The separate reading library is an opt-in experiment. Nothing here changes the language weights, trains an adapter or establishes general model parity.

## Timed results

One full input and two short follow-ups per project. Each engine had one slot and a clean computational history. The two 1.8.6 builds used the same batch and draft settings. All used the same SC117 abliterated UD-IQ4_XS pair, Q8 projector, initial expert profile, 8 workers and 4,096 MiB for parking conversations. The dispatch ran in direct mode. The concert ran on High throughout, avoiding a deliberate reasoning-mode change. The first measurements had a background application open. A second complete dispatch run followed in reverse order after the app closed. The projects are synthetic and exposed to development. Startup and later idle saves are separate.

| Three-turn time | Everyday 1.8.0 | 1.8.6 RAM only | 1.8.6 idle save |
|---|---:|---:|---:|
| 128K dispatch, first pass | 271.52 s | 164.95 s | 162.41 s |
| 128K dispatch, quieter repeat | 205.88 s | 162.09 s | 161.12 s |
| 128K concert, High | 397.34 s | 176.23 s | 180.57 s |

Each row passed the five required primary facts and both follow-ups on all three engines. Exact instructions and incidental claims are separate. The dispatch's hypothetical number was emphasized on some runs. The idle build saved 21.7% of repeat dispatch time and 54.6% of concert time against Everyday. The two 1.8.6 builds differed by under 3% on each task. The app-close comparison changes more than one variable, including launch order, filesystem caching and the time of measurement. It cannot isolate a background app effect.

| Quieter dispatch | Read tok/s | Generate tok/s | First visible text | Recalculate | Undo |
|---|---:|---:|---:|---:|---:|
| Everyday | 673 | 46.2 | 194.95 s | 2.29 s | 2.93 s |
| RAM only | 847 | 52.5 | 154.99 s | 0.70 s | 1.12 s |
| Reading, Q8 cache | 854 | 49.7 | 153.68 s | 0.70 s | 1.18 s |
| Archive, Q4 cache, 256K | 658 | 42.6 | 399.02 s | 0.95 s | 1.30 s |

The Archive row uses twice the input, 7,168-token batches, short threshold 64 and two drafts. It is a capacity test. Prompt throughputs do not predict total speed at another length. These engines loaded identical language weights. The Q4 option is for temporary attention state.

## What the writer fixed

The most revealing concert reply reused 131,490 positions and required only 53 new input tokens on Everyday. It still took 157.82 seconds. The engine issued 14,364 MiB of process writes across the three requests after loading. The idle build finished the same question in 2.18 seconds and recorded less than 1 MiB of writes during the three calls. After a quiet interval, the process wrote roughly 1,727 MiB. The file became usable 9.51 seconds after the final reply, including the eight-second delay. Windows process write counters include non-disk operations and do not measure physical flash wear. This supports the mechanism. A single stall cannot establish its frequency.

The two controlled failures used a synthetic 16K ledger. One stopped the isolated process after a partial replacement had reached disk. The earlier checkpoint's SHA-256 still matched, the new process discarded the staged file, reused 16,323 tokens and answered 65 correctly. A second incoming request cancelled a real active write, finished in 0.48 seconds versus a 0.58-second uninterrupted control, and received 77. A fresh checkpoint later replaced the original. After relaunch it recovered the corrected 81 and LYNX-38. An unrelated conversation did not overwrite that assignment. A change to High had zero reusable positions and cost 15.36 seconds. Returning to direct mode used 16,476 cached positions and took 0.65 seconds.

These trials interrupt the disk writer, not the initial synchronous GPU-to-host copy. There was no power-loss test and no sustained concurrent-session stress test. A quick exit before the idle timer can leave the last recent exchange out of computational history. The ordinary transcript is separate.

## Capacity and correctness

The full 262,144-token input plus 4,096 extra positions loaded. The initial dispatch finished in 405.00 seconds. Both revisions completed in a combined 2.25 seconds. The measured 256K checkpoint was 1,971 MiB, just under the 2,048 MiB admission ceiling. A new process needed 6.92 seconds to become ready and 3.99 seconds to answer a further question, reusing 262,476 of 262,560 input tokens. The question was answered correctly. A workspace containing another large parked project may not have enough free RAM history to admit a new checkpoint.

The 128K restart restored 131,428 of 131,509 positions in the idle build. The new reply took 4.10 seconds versus 157.68 seconds on RAM-only and 5.54 seconds on Everyday, excluding startup. **All three missed a separate buried fact.** Every engine also missed the compound question in uninterrupted 128K replays. The 256K success used more filler, a different relative record location and a different runtime configuration. It does not show that increasing the window improves reasoning.

The diagnostic asked for an office and a parcel count from a previously unmentioned row plus the actual earlier dispatch count. The idle build's original answer was wrong. Adding the unique source line recovered it. Six new questions then requested four other records each, using two document structures. Both arms recovered all 24 places with the right counts, across six paired questions. The quoted condition took longer on each. The data support a separate retrieval study for coupled questions. They do not support automatically repeating source text on every turn. Ambiguous names, amendments, compaction summaries, token headroom and whether the material is truly from the user need independent guards.

## Studio delivery

The local Windows release adds **Settings → Studio → Workspace and performance**. Select a workspace and confirm **Switch when I close Studio**. The switch can be cancelled and applies only after a clean, user-initiated shutdown. It does not change the default shortcut. Everyday keeps the previous local engine, phone service, accounts and image generation. Reading and Archive use their own workspace and share chats with each other. Their engine state, restart files and cache reservations are separate. No conversations are copied from Everyday.

The Reading pill shows the latest engine request across that workspace, including the actual number of reused positions, new input and the separate prompt and generation rates. A chat-level average can also include time spent waiting or preparing the prompt. The two measures answer different questions. An engine capacity of 135,168 or 266,240 positions is not an uninterrupted chat guarantee. The current default summary thresholds before other overhead are approximately 102,168 and 226,304 respectively. The app can summarize earlier. Both workspace sizes passed a native Windows prompt test, while the exact 128K and 256K timing runs used the local engine API.

An instrumented, isolated WebView2 build exercised each profile through the real model, confirmed the provider's limits and compared the display with the engine. It retained the selected destination through a page reload and permitted cancellation. A repeated Archive prompt restored 15,017 of 15,021 input positions. A separate no-model harness confirmed that a clean close started the sibling in the selected mode and that a failed service shutdown did not. The locally built kernels were retained for this GPU. The first compilation cost about 150 seconds for Q8 and 163 seconds for Q4, reported separately from the read. A driver or hardware change can require recompilation.

## Other quality checks

- Both 1.8.6 setups completed an explicit lookup where the 1.8.0 answer said no tool existed. The older one got the present inventory of 19 right. Both newer ones subtracted the earlier removal and returned 12. Both problems are still appropriate retention cases.
- All three identified a synthetic blue circle and red square in the right order and used the signed tool output instead of the draft. All three missed the same function-writing problem. They added boundaries on both ends of the list and passed only the empty case among 1,093 inputs. The inputs test one function. A separate tracing question hit its original cap and recovered with a wider allowance.
- In an independent interactive test, the locally served Studio agent created a playable tic-tac-toe board. An operator click placed X at lower right. The continue action transmitted that position. Qwen played O at middle right and the revised board displayed a win on the middle row. There were no unsolicited strategy suggestions. The first turn took 245.8 seconds and the reply 135.3. It used the right revision target but rewrote the complete document. The main revision call generated 6,666 tokens, 4,488 marked as reasoning, and reused 30,918 of 31,340 input positions. This is a separate decision and generation problem. A correct tool call did not meet the desired response time.
- Additional direct prompts about the diagnostic record failed even with a single requested record and explicit formatting. A second chosen record was recovered under both styles. Its count happened to equal the project's remaining count, making it a weak control for separating totals. A larger paired study should vary identifier similarity, number collisions, record order and whether the question combines records.

## What to do with these findings

Keep the daily profile available for rollback. Use Reading to trial the improved serving policy and Archive only when a larger input justifies its cold read. A real mixed-workload replication should include a second large parked project, a changed first page, an interrupted device copy and measured handoff from a local image job. Verify disk writes and the first actual reused prefix after a restart. Continue the action and computer-use development track with compact state updates, checking completed outcomes and preventing repeated actions. The missing-record and code failures are particularly useful tests for later verified training. Keep the release reserve untouched.

These are development measurements on one computer, one edited checkpoint and two related project templates. No rate establishes equivalence to a commercial model. No GPU unlock, weight modification, cloud inference or rental was used.

Uses RustingStrata by Vasyl Trefilov.
