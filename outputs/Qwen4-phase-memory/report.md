# One 8 GB GPU, two memory layouts

December 13, 2026 · Desktop RTX 4060 · [Explore the measured replies](explorer.html) · [Primary results](long-results.json) · [Initial plan](long-design.json)

**On two 128K documents the dynamic build matched the large batch’s start time within half a second and wrote 9–10% faster than that setting. It missed one calculation the large batch solved.** Keep the ordinary 2,048 setting. The memory mechanism worked, but the candidate failed the prespecified quality requirement. It also exposed a slowdown for medium inputs. These are results for a text-only research build on the desktop.

## The two long documents

| Archive | Batch | First text | Read tok/s | Prose tok/s | First follow-up | Record checks |
| --- | --- | --- | --- | --- | --- | --- |
| Clearances | 2,048 | 190.45 s | 689 | 45.39 | 0.524 s | 2 / 3 |
| Clearances | 4,096 | 161.60 s | 812 | 45.58 | 0.536 s | 3 / 3 |
| Clearances | 4,096 → 512 | 162.03 s | 810 | 49.67 | 0.549 s | 2 / 3 |
| Depot | 2,048 | 189.89 s | 691 | 51.31 | 0.560 s | 2 / 2 |
| Depot | 4,096 | 163.33 s | 803 | 44.30 | 0.656 s | 2 / 2 |
| Depot | 4,096 → 512 | 163.02 s | 805 | 48.77 | 0.573 s | 2 / 2 |

| Archive | Seconds saved vs 2,048 | Earlier vs 2,048 | Time vs 4,096 | Prose vs 2,048 | Prose vs 4,096 | Criteria |
| --- | --- | --- | --- | --- | --- | --- |
| A | 28.42 s | 14.9% | +0.27% | +9.4% | +9.0% | 5 / 6 |
| B | 26.87 s | 14.2% | -0.19% | -4.9% | +10.1% | 6 / 6 |

A positive time difference in the fourth column means the dynamic setting started later. Each row compares the switch with both static configurations on one archive. The target was first text within 5% of static 4,096 and at least 10% sooner than static 2,048, at least 95% of the smaller configuration’s prose speed, recovery of 250 or more slots, prefix reuse on every continuation and no missing factual check that either control got right. Both documents had to pass.

**A · Clearances.** All three configurations returned the signed codes in order and identified the bridge. Only static 4,096 got both the total and the site right. Static 2,048 gave 1,505 and Linden Ridge. Dynamic gave 1,595 and Linden Ridge, despite listing the correct operands. The signed codes were EMBER-714, TULIP-528 and KITE-963. The correct sum is 2,205. Hawthorn Pier held the largest suffix, 963. The model had no calculator and separate thinking was off. The check grades the facts. It does not award or require perfect formatting.

**B · Depot.** All three settings used the signed update and recovered the old value. Dynamic prose ran at 95.06% of static 2,048. Passing by 0.06 percentage points is weak evidence for a repeatable speed floor. A signed amendment replaced MEADOW-305 with MEADOW-716. STARLING-308 and RIDGE-419 remained in force. Drafts proposing STARLING-114 and RIDGE-771 were ineffective. I checked the initial site-to-code order and the retired value against the source separately from the automated substring checks.

First visible text is elapsed client time to nonblank streamed content. It includes the changes in allocation. The first follow-up continues the same slot. Prose speed divides the total generated tokens in the initial and longer writing requests by their total measured decode seconds. These requests stop at 160 and 384 generated tokens respectively or earlier if finished. The written reports can end mid-sentence. Their writing rate is measurable, their completeness is outside this grade. The five record checks cover two synthetic archives and include the calculation. They are not five independent projects.

## How the prototype works

Ordinary serving reserves temporary input space even during generation. The isolated build starts with a 512-token workspace, leaving room for more experts. For at least 3,072 **uncached** tokens, it synchronizes GPU work, clears captured graphs that could reference old addresses, shrinks the expert cache and expands the workspace to 4,096. After reading the prompt it reverses the changes before generation. On a small follow-up it skips both moves. The 512 number describes temporary reading space. It imposes no 512-token limit on the answer or the conversation.

| Archive | Setting | Expert slots, read → reply | Expert hits | Drafts accepted | Count tok/s | Timed requests |
| --- | --- | --- | --- | --- | --- | --- |
| A | 2,048 | 1,117 → 1,117 | 47.7% | 227 / 280 | 53.7 | 211.17 s |
| A | 4,096 | 779 → 779 | 38.0% | 222 / 276 | 50.4 | 182.80 s |
| A | 4,096 → 512 | 686 → 1,260 | 51.6% | 221 / 268 | 55.0 | 181.91 s |
| B | 2,048 | 1,117 → 1,117 | 48.0% | 247 / 287 | 53.4 | 208.31 s |
| B | 4,096 | 799 → 799 | 39.7% | 219 / 268 | 49.9 | 183.77 s |
| B | 4,096 → 512 | 666 → 1,240 | 51.0% | 235 / 282 | 54.4 | 181.59 s |

| Archive | Expand | Shrink | Pool work | Scratch work | Sync and clear | Scratch released | Expert storage gained |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 149.5 ms | 217.8 ms | 315.9 ms | 38.9 ms | 12.6 ms | 928.0 MiB | 938.9 MiB |
| B | 147.4 ms | 214.9 ms | 311.1 ms | 38.2 ms | 13.1 ms | 928.0 MiB | 938.9 MiB |

Expansion plus contraction is the total transition time. Pool work, workspace changes and synchronization partition it. The cost of any subsequent graph capture remains in the end-to-end timing. The workspace shrank by 928 MiB. Expert allocation also uses available headroom and rounded pool sizes, so the two byte changes can differ. Expert slots store frequently used weights. The router still selects eight experts plus a shared expert. The table shows measured GPU hits and speculative draft acceptance across both prose requests. Counting is listed separately as a predictable control. Timed requests sum all foreground turns except the primer, including the count. Actual outputs and lengths varied.

The switch preserves the same full context allocation, KV and recurrent state, draft head and token history. Identity checks cover selected pointers and positions. The functional tests check reused tokens, answers and revisions. They cannot establish bitwise equality of every internal value. The implementation targets one CUDA text slot with the pinned model, no external draft model, no adapters, no visual input, and no parked sessions. On a device error during reallocation the worker refuses further prefills until a fresh load. We tested a forced retry and forced margin failure, not actual memory exhaustion. The 512 MiB target for reserve is used to budget a change. It is not a guarantee of free memory after allocation or during other activity.

## Why this candidate was selected

| Setting | First text | Write tok/s | Smallest slot recovery | Estimated time | Checks |
| --- | --- | --- | --- | --- | --- |
| 2,048 | 34.39 s | 59.13 | — | 51.66 s | 10/10 |
| 4,096 | 26.53 s | 51.86 | — | 46.24 s | 10/10 |
| 4,096 → 2,048 | 26.90 s | 57.73 | 318 | 44.59 s | 10/10 |
| 4,096 → 512 | 26.88 s | 60.59 | 584 | 43.73 s | 10/10 |

The screen used the median of two 32,768-token reads, a cached continuation and shorter revision checks. The estimated time adds the median prefill time to 1,024 divided by the measured median answer rate. The actual initial replies were capped at 160 tokens. The two dynamic candidates each passed five transitions and all ten task checks. A fixed 512-slot control compared the installed release, an unmodified rebuild and the experimental build with switching disabled. Their three request and reply hashes matched. That limited control does not imply identical replies under adaptive placement.

The first prototype fell back on two of five eligible switches. After shrinking the pool it saw less free VRAM than required. It preserved the short path and both raw records. The revised version budgets another 64 MiB before the resize, measures the result, permits one more cut for a measured shortage plus 96 MiB and falls back if needed. All four screen settings were rerun on that revision. The long comparison used the same revised executable with switching on or off, adaptive placement and fresh process profiles.

## Where shorter reads could get slower

| Setting | 1,024–3,071 mean | 3,071 | 3,072 | Right ID | Exact reply | Switches |
| --- | --- | --- | --- | --- | --- | --- |
| 2,048 | 2.604 s | 3.575 s | 4.011 s | 16/16 | 16/16 | 0 |
| 4,096 | 2.328 s | 2.758 s | 3.144 s | 16/16 | 16/16 | 0 |
| Switch at 3,072 | 4.585 s | 6.618 s | 3.675 s | 16/16 | 16/16 | 4 |
| Switch at 1,024 | 2.670 s | 3.110 s | 3.459 s | 16/16 | 16/16 | 14 |

Moving the switch to 1,024 cut the mean first-text time from 4.59 to 2.67 seconds on the affected sizes, a 42% reduction. Static 2,048 took 2.60 seconds and static 4,096 took 2.33. The earlier switch cost time against 2,048 at 1,024–2,048 and saved time at 2,560–3,071. The short test measured seven-token answers. It cannot tell us which rule wins on much longer replies.

This diagnostic ran two synthetic kiosk updates per length in opposite orders, with eight lengths. The mean covers ten requests, while the two accuracy columns cover all sixteen. Within a pass, the 3,071 and 3,072 inputs differed by one neutral token. Dynamic settings here both use a 512-token workspace between reads. [Size design](threshold-design.json) · [Per-request measurements](threshold-results.json)

## Can Qwen switch again with a full conversation?

| Start | Reused | Added | Peak tokens | Update first text | Switch pairs | Record checks | First sum and site | Revised sum and site |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 131,072 | 131,347 | 3,173 | 134,650 | 6.09 s | 2 | 3/4 | Site only | Site only |
| 4,096 | 4,364 | 3,173 | 7,662 | 3.04 s | 2 | 4/4 | Site only | Both missed |

Both runs adopted the correct new code and ignored the unsigned proposal. The long repeat reused 131,347 tokens, read 3,173 new tokens, then reached 134,650 positions. It correctly recalled TULIP-528 but named Linden Ridge instead of Hawthorn Pier for the separate lighting question. The shorter version got both historical fields. Neither run got either sum right. The new signed amendment V18 replaced TULIP-528 with FROST-982. The other codes remained in force. The correct revised sum is 2,659 and the largest code belongs to Linden Ridge. This exploratory test uses a separate run on each length. Its replies do not change the primary grade. [Append design](carry-design.json) · [Append evidence](carry.json)

## Why the arithmetic miss needs a separate test

| Exact shared input | Tokens | 4,096 → 512 | 4,096 |
| --- | --- | --- | --- |
| Full failed history | 131,331 | Sum only | Sum only |
| Same history, 4K archive | 4,355 | Site only | Site only |
| Alternative history, 4K archive | 4,355 | Site only | Site only |
| Three signed lines alone | 156 | Sum only | Sum only |

All four paired replays produced byte-identical answers across settings. The full history produced 2,205 and the wrong site. Both 4K histories produced 1,605 and the right site. The source-only replies showed the right total but hit the 64-token limit before naming a site. Those are incomplete answers. The same errors can occur under both memory layouts. These replays do not prove why a particular earlier generation differed. The two primary runs started from the same document but wrote different intermediate replies. In the replay both builds receive the same saved bytes within a row. The first row reconstructs the entire request from the dynamic miss, verified by SHA-256. Each replay reads its full input from an empty slot. That changes the computation relative to a cached conversation. The small versions keep prior replies while replacing the source with its 4K version. The last row contains only the three signed lines and the same arithmetic question. [Replay design](fork-design.json) · [Actual answers](fork-results.json)

**A separate CPU check localized an error.** In three A trials and the two repeat sessions before and after the update, Qwen gave the correct sum and largest site together once in seven attempts. An offline routine extracted the three codes from the model’s prior site list or the explicitly ordered reply, added the suffixes and selected the associated site. The resulting seven pairs agreed with the independently checked source keys. This is a post-hoc diagnostic on two related operations. The checker knows the expected structure and site order, and cannot establish that an arbitrary record was authoritative. It gave no information back to Qwen. A live test needs unrelated tasks, missing and ambiguous inputs, and a way to recognize when calculation is warranted. [Independent calculation check](calculation-check.json)

## Decision and limits

First compare a 2,048 standby workspace that expands above 2,048 uncached tokens with the earlier 512-based rule. Most measured switch time was spent rebuilding expert storage. A candidate optimization is to preserve a fixed subset of the most-used experts and resize just the remaining pool. Charge for all changed addresses, graph capture and cache refill. Separately test an independent calculation check on fresh long-document tasks, including cases where the original answer is already right. Require preserved evidence, no extra unnecessary checks and correct handoffs under normal Desktop settings before changing the default.

This was a live, server-level engineering test on the local desktop. It used the original SC117 abliterated UD-IQ4_XS language weights, 135,168 positions, Q8 KV, eight CPU workers, MTP 1, temperature zero, a fixed seed and no separate thinking. Cold refers to an erased prompt slot with an already loaded model. The two long documents were run in opposing static orders with the candidate in the middle. A is the previous synthetic control. B uses 3,401 new inventory entries plus signed records and drafts. Both initial inputs rendered to exactly 131,072 tokens. Startup, tokenization during fixture construction, test resets and restoration of the daily model are outside the reported request times.

One run per primary cell leaves substantial uncertainty from changes in placement, free VRAM, draft acceptance, numerical differences, temperature and generated text. The unmodified 2,048 setting in this comparison uses the same benchmark launch conditions as the others. The full Desktop app, images, concurrent work, normal parked slots and the laptop need their own tests. No weights, drivers, clocks, firmware or ordinary app settings changed. No paid inference or training was used.

**Evidence.** 231 measured calls include primers, controls, diagnostics and the superseded prototype. Ordinary model reload calls and fixture tokenization are outside this number. [Counts](all-usage.json) · [Main request table](comparison.csv) · [Phase memory and draft measurements](mechanism.json) · [Primary records](long.json) · [Revised screen](revised.json) · [Earlier partial screen](screen.json) · [Source changes](flex.patch) · [Build](flex-build.json). For the offline check use the research kit alongside this report.

Uses RustingStrata by Vasyl Trefilov. The original author is Vasyl Trefilov. The experimental changes add switching, timing, state checks and pressure fallback. The patches remain under the [original license and copyright](LICENSE.md).
