# Studio Runtime 0.1 · preserving the task during another request

29 December 2026 · RTX 4060, 8 GB VRAM · Core i7-13700F, 32 GB RAM · Windows

[Interactive results](studio-engine-kit/runtime/index.html) · [Architecture](studio-engine-kit/runtime/design.md) · [Research review](studio-engine-kit/runtime/research.md) · [Scenarios](studio-engine-kit/runtime/outlook.md) · [Offline evidence](studio-engine-kit/runtime/README.md)

**On the two interrupted test projects the combined 1.9.1 build took 210.59 seconds versus 278.82 for the unmodified tag. All seven requested replies were correct on both.** That is a 24.5% whole-task reduction on two synthetic cases. The daily app was left unchanged.

**The shared runtime should know why a model stopped working.** An unrelated request can evict a project that the agent knows it will need seconds later. In the separate 1.8.6 Inkling experiment, one host-memory snapshot brought the return input processing on two projects down from 52.60 seconds to 1.96 seconds. In the same 1,024-token condition that saved 19.01 seconds on the two complete clocks combined. The installed Qwen already handled both interruptions efficiently through native parking.

## The decision

Keep the installed binaries. Advance the return mechanism to a controlled validation with real Studio permissions, subject to the gates below. The evidence supports a runtime optimization. A model-level intelligence change would require an independent, matched intervention on the model itself.

## Three separate branches

The **model** must infer the controlling record, choose a useful action and produce an accurate response. The **agent** owns tools, policy, evidence, effects and interaction. The **runtime** decides how a verified model executes on a particular device and how much work it must repeat. An optimization can change the number of attempts possible in a minute, which can improve real outcomes. It can also change memory pressure, batching, numerical paths and output length. Measure these effects before assigning credit.

Our design begins with an independent, small [Rust implementation](studio-engine-kit/runtime/state.rs) of ownership and return policy. Its six standalone checks also passed inside an isolated derivative of the pinned engine, where 17 focused tests passed. The adapter is specifically for Inkling's state representation. The [proposed cost selector](studio-engine-kit/runtime/policy.py) has 20 CPU cases and has not chosen any of the live results. The ability to separate these components is the practical purpose of this architecture.

## A matched interruption

A synthetic textile register contains a dispatch lane and a tray revision. A separate camera register contains a camera ID and a filter revision. The assistant first answers a question about one value. One or two short, unrelated requests interrupt the lane. It then returns to the original project for the other value. The actual opening answer is included in that continuation. The helper requests return labels and do not make permission decisions. The first screen used an intentionally short total request allowance. Later conditions remain separate. [Frozen protocol](studio-engine-kit/runtime/protocol.md) · [Wider diagnostic](studio-engine-kit/runtime/supplement.md) · [Internal budget diagnostic](studio-engine-kit/runtime/bounded-plan.md)

**Why the original screen failed.** All seven ordinary Inkling calls in each short condition consumed the 96-token limit and missed their exact outputs. The enabled worker reduced helper-through-return time from 81.69 to 34.39 seconds versus its disabled twin. That is a faster failed delivery. The original advancement criterion was not met. Qwen completed both projects in this condition. The same effort word is interpreted by different model renderers, so this is not a calibrated measure of relative intelligence.

## Wider budget results

All times in the table are seconds across two development projects. The full clock includes opening answers and excludes launching the worker. The interrupted portion begins before the first helper. Return reading is a subset of that clock. Complete credit requires a correct opening, every helper and the final reply with no unintended action.

| 1,024-token route | Return input time | Helpers through final | Whole jobs | Correct final | Complete jobs |
|---|---:|---:|---:|---:|---:|
| Installed Inkling | 52.87 | 95.54 | 264.78 | 2/2 | 1/2 |
| Rebuild disabled | 52.60 | 94.54 | 234.85 | 2/2 | 1/2 |
| Rebuild enabled | 1.96 | 46.49 | 215.84 | 2/2 | 1/2 |
| Installed Qwen, native parking | 1.05 | 7.04 | 34.77 | 2/2 | 2/2 |

The identical-build comparison preserved **23,782 of 23,828** returned input positions versus **8,192** without the extra entry. All corresponding synthetic request fingerprints matched within that pair. On each return the two builds also generated exactly the same number of tokens and the expected visible answer. Activation placement remained adaptive, the order of projects differed and the initial Silk generation length varied from 487 to 1,023. Matching the request does not guarantee matching the calculation or the entire generation.

**What the average hides.** On Silk the interrupted portion fell from 35.17 to 16.12 seconds, yet the complete clock rose from 85.21 to 90.60 seconds. Atlas saved more time but missed the first answer in both builds. The wider session ran about 8.1% faster overall than the disabled build and 18.5% faster than the installed one. Neither percentage estimates a general improvement in work completed per minute.

**The cost of protecting state.** The first interrupted Inkling request copied approximately 257 MiB for Silk or 316 MiB for Atlas. In the wider run those copies took 92 and 109 ms, with 25 and 33 ms spent on the return operation. A second Atlas helper did not make another full copy. The memory is additional to the normal working set. Device memory, system availability and launch timings are in the [per-process results](studio-engine-kit/runtime/results.json).

When a signed tray changed, the new slot rejected the stale state and the response changed from IBIS to LARK. Changing the owner also prevented the protected entry from being used. In each case the separate non-personal system opening supplied 4,096 positions. The experiment does not establish multi-user isolation, safety of tool effects or exact equality of every intermediate tensor.

## Separate effort and delivery limits

The setting called “none” sent an effort setting to this model's template. The decoder in this release also accepts an explicit internal token budget. The first two studies only bounded the overall generation. A diagnostic added a 192-token internal limit inside the same 1,024-token total. This is a narrowly defined experiment on lookup questions with one-word answers. It is unsuitable as a global stopping policy without hard-task controls.

| Inkling, bounded condition | Helpers through final | Full clock | Exact final | Complete jobs |
|---|---:|---:|---:|---:|
| Installed | 97.18 s | 192.86 s | 2/2 | 2/2 |
| Rebuild disabled | 91.24 s | 184.16 s | 2/2 | 1/2 |
| Rebuild enabled | 46.89 s | 142.20 s | 2/2 | 2/2 |

The installed and protected routes matched on all seven input fingerprints, visible labels and generated counts. The two jobs took **50.66 seconds less**, a 26.3% reduction, and the interrupted portion fell by 51.7%. The return input work alone dropped from 52.85 to 2.00 seconds. Those are two observations of exposed tasks. Matching counts are insufficient to establish identical internal token paths.

The disabled worker initially supplied the filter code where a camera ID was requested. It gave the right final answer later. Its second prompt necessarily included that different first answer. The first error occurred before the intervention copied any data. We cannot attribute it to the absence of protection. The changed record and foreign-owner guard cases both rejected the protected image and returned correct labels in this diagnostic.

## Is upstream already enough?

The [verified v1.9.1 source](https://github.com/RustingStudio/RustingStrata/blob/5090dc56fc3c2c7c2618be8ec08003255ce6c7ca/src/inkling2/chat.rs) maintains intermediate marks across ordinary text edits. The unrelated helper triggers a different transition. This distinction led to a separate [upstream protocol](studio-engine-kit/runtime/upstream-plan.md). We built the original tag independently with the same native toolchain. It includes other changes and lacks the customized 1.8.6 Studio opening file. Its first launch took 157.99 seconds including compilation of GPU kernels in an isolated cache. All task tables exclude launch.

Upstream completed both interrupted projects, but reused zero positions on both returns. The helper-through-final time was 122.25 seconds across the projects and the full clock 278.82 seconds. Compare this to the customized 1.8.6 baseline only as a whole-build contrast. It would be misleading to reward a faster route that missed a required first answer.

**A direct edit showed the reverse advantage.** In a separate Silk sequence with no intervening helper, change a controlling record and ask for its revised value. Upstream retained 7,589 positions and took 18.37 seconds to return the new label. The installed customized build retained 4,096 and needed 26.83 seconds. Both were correct. This led to the [combination experiment](studio-engine-kit/runtime/combination.md).

## The combined build

I ported the **identical Rust lifecycle module** to a second private source copy based on v1.9.1. The backend adapter saves state before the separate request, retires native marks that depend on overwritten rows, and on a verified return supplies the restored prefix to the native selector. Without an intervening request the usual intermediate marks remain available. This proves reuse of the module across two revisions of the same engine and model family. It does not establish cross-engine compatibility.

| 1,024 total, no separate internal ceiling | Tagged 1.9.1 | 1.9.1 plus protected return | Change |
|---|---:|---:|---:|
| Correct requested replies | 7/7 | 7/7 | Same |
| Complete projects | 2/2 | 2/2 | Same |
| Return input positions reused | 0 / 23,831 | 23,782 / 23,831 | 49 positions left to read |
| Return input processing | 78.95 s | 2.05 s | 97.4% lower |
| Full return requests | 93.65 s | 17.36 s | 81.5% lower |
| Helpers plus returns | 122.25 s | 47.67 s | 61.0% lower |
| All turns in both projects | 278.82 s | 210.59 s | **24.5% lower** |

The active comparison used seven matching body fingerprints before the host's experimental routing metadata, identical visible answer labels and the same question order. The combined run generated more tokens on Atlas. The whole-job difference is 68.22 seconds. Launch was excluded because the original tag paid for a first CUDA compilation and the combined run could reuse the compiled kernels. The two binaries were separately compiled. This is a sequential engineering screen on previously observed tasks. Repeat identical branches with the feature toggled on the same new binary, in shuffled order on unfamiliar families, before treating the difference as stable.

On the **direct edit** the combined version used the same 7,589 earlier positions and took 18.48 seconds, essentially the tagged version's 18.37. The answer changed appropriately to LARK. When the edit arrived **during an interruption**, the protected copy was rejected, the engine reused zero positions and returned LARK in 43.74 seconds. The current implementation does not retain the earlier quarter marks across that combined event. This is a specific remaining opportunity.

The changed-owner test also refused the saved image and reread the entire 10,144-position return. The expected answer remained IBIS. Across the ordinary combined projects the two snapshots were about 257 and 316 MiB. Copy took 81 and 95 ms. Restore took 25 and 32 ms. The second helper on Atlas triggered no second copy. The combined worker reached 6,260 MiB of sampled total GPU use and never fell below 5,423 MiB of sampled available system memory. These samples do not measure short-lived allocation peaks.

**Decision.** This selected combination cleared its own follow-up criterion and is worth a native Studio trial. The failed 96-token gate remains failed. Across all conditions there were 121 direct model calls in 14 worker processes, including repeats and controls, from only two independent project templates. The extra conditions were motivated by earlier results. Do not use this count as a sample size for general capability.

## The limit on gains in a real chat

One earlier [Studio research replay](studio-portable-profiles.md) took 801.134 seconds. I separated the five foreground reads immediately after six review requests. All five recovered the same 12,288-position shared opening.

| Foreground positions before review | Next input | Helpers between | Reading on return | Fits the tested size rule |
|---:|---:|---:|---:|:---:|
| 14,934 | 16,770 | 1 | 19.72 s | Yes |
| 16,770 | 21,759 | 2 | 42.89 s | Yes |
| 21,759 | 25,188 | 1 | 59.90 s | Yes |
| 26,875 | 27,524 | 1 | 73.39 s | No |
| 27,524 | 29,633 | 1 | 84.13 s | No |

The five measured input processing intervals add up to **280.026 seconds**, about 35% of that chat. The first three fit the 24,576-position upper bound on what we save. Their entire combined read time was **122.507 seconds**, only 15.3% of the full clock. These are retrospective ceilings on the time available to reduce under the observed sequence. The new suffix still has to be read. The older prompt may no longer align, the slot could expire and memory copies also cost time. No saved time is claimed for that conversation. The two largest windows alone cost 157.519 seconds and exceed the current slot's limit.

A practical alternative is a checkpoint near the last stable evidence boundary. This can sacrifice a few thousand reusable positions to avoid losing the entire job. Compare that idea with a measured full-state extension, the existing shared opening and native upstream checkpoints. The chosen boundary must be valid for every state component and must precede altered evidence.

## What could transfer

- A shared task protocol, typed user and job boundaries, separate response and review budgets, evidence accounting, pressure measurement and an invalidation suite can be carried to other models.
- The method for materializing a safe snapshot depends on the architecture and backend. Do not carry a numeric state file from Qwen into Inkling. Transfer the task record and reconstruct the new prompt.
- A model should receive progressively more specialized profiles as evidence accumulates. Start with the cheapest working native facility. Keep optimizations independent so an expensive intervention is not imposed on an engine that already has a better answer.
- An external release would need independent implementation, tests across at least two backends and devices, consent for telemetry, safe software updates, multi-user isolation and clear licensing. A thousand token matches on one edited checkpoint would not establish broad reasoning parity.

[Technical review and source matrix](studio-engine-kit/runtime/research.md) · [Design and operational boundaries](studio-engine-kit/runtime/design.md) · [Machine-readable contract](studio-engine-kit/runtime/contract.json) · [Test inputs](studio-engine-kit/runtime/fixtures.py) · [Offline checks](studio-engine-kit/runtime/README.md)

The private implementation uses an isolated modification of RustingStrata 1.8.6. The 1.9.1 comparison uses upstream commit 5090dc56fc3c2c7c2618be8ec08003255ce6c7ca. Independent lifecycle code is provided in the study kit. No engine binaries, private chats, credentials, model files, activation data, API spending, rental, human votes or weight training are included in the study.

Uses RustingStrata by Vasyl Trefilov.
