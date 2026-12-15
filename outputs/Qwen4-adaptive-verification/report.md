# Adaptive GPU memory and matched verification

December 13, 2026 · 8 GB RTX 4060 · [Offline dashboard](explorer.html) · [Mechanical results](verification-results.json) · [Review notes](review.json)

**Partial refill moved fewer weights, but the fastest complete run used a fixed workspace. In the separate verification trial, direct mode with optional tools delivered the most requested answers.** Keep the normal Desktop settings. The new allocator is a research build. Use the tool-access result to design a selective trial on unfamiliar projects.

## How the software changed

The previous prototype freed temporary input memory after a large read. Resizing its expert cache meant rebuilding the whole set from host memory. This revision plans exactly the same pool capacities and frequency ranking for a given budget and history. It replaces one allocation at a time, copies overlapping slots directly on the GPU, and uploads additions from RAM. An identical pool can stay in place. This is partial **refill**. It still allocates new buffers for changed pools and copies many slots. It does not pin a permanent group at fixed addresses. A headroom check can fall back to a full refill. The ordinary engine and its files are untouched.

The readback pilot compared 15,024,979,968 bytes of gate, up and down matrices to the original tensors, including forced fallback. It checked the device tables and owner-to-slot map. The installed release, previous patch and new patch with switching disabled gave byte-identical replies on three inputs with placement fixed at 512 slots. That diagnostic is separate from all timed comparisons. CUDA synchronization and graph invalidation remain in the switching path. No firmware, driver, clock or weight change was used. [Patch](delta.patch) · [Build](delta-build.json) · [Pilot](pilot.json)

## Six matched memory settings

| Setting | Start 1–3K | Start 32K | Prose tok/s | Switches | Median switch | Uploads | Elapsed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Static 2,048 | 2.61 s | 32.87 s | 49.02 | 0 | — | — | 87.22 s |
| Static 4,096 | 2.37 s | 26.64 s | 49.30 | 0 | — | — | 76.81 s |
| 512 full | 2.77 s | 26.98 s | 52.66 | 15 | 357.7 ms | 45.47 GiB | 81.58 s |
| 512 partial | 3.00 s | 26.87 s | 40.50 | 15 | 269.0 ms | 14.65 GiB | 87.09 s |
| 2,048 full | 2.54 s | 26.91 s | 50.12 | 9 | 329.7 ms | 23.89 GiB | 79.42 s |
| 2,048 partial | 2.51 s | 26.97 s | 43.99 | 9 | 221.5 ms | 5.33 GiB | 80.25 s |

Both adaptive policies use 4,096 for wide reads. With 512 ready the trigger is 1,024 new tokens. With 2,048 ready the trigger is 2,049. Those two standby policies change both the threshold and the workspace. Each policy has a full and partial refill control. All four adaptive arms generated the same total count of 546 tokens across the 19 measured requests. Their exact replies could differ. The uploads column counts expert-slot bytes transferred from RAM during resizes only. Static configurations still move other data. The 1–3K column averages the ten 1,024 to 3,071 token cases. Prose combines two measured decode intervals. Time includes all 19 requests except the warm-up.

Keeping 2,048 ready and expanding above that size was the best partial policy. It saved 6.96 seconds on the measured mix against static 2,048 and trailed static 4,096 by 3.44 seconds. Partial refill reduced host uploads for resizing by 78% at 2,048 and 68% at 512. Complete runs took 0.84 and 5.51 seconds longer respectively than their own full-refill controls.

Partial refill was faster in 15 of 15 switch pairs at 512 and 9 of 9 at 2,048. The respective median paired switch savings were 89.9 and 105.3 milliseconds. At 2,048 the sum of switch times fell by 1.12 seconds, while measured generation cost rose 1.26 seconds. At 512, the partial version accepted 101 of 131 proposed tokens on the writing turn versus 116 of 131 for full refill. This is an observed difference, not a causal attribution. The difference in the two end-to-end savings was 4.67 seconds in favor of the 2,048 standby pairing. A partial switch won on every matched transition. Some or all of the difference in total job time could be ordinary run variation. The full setting still deserves comparison on a fresh long project.

Each process started with a fresh placement profile. Sixteen short requests per setting include eight lengths in two orders with signed and unsigned changes, followed by a 32K read, a follow-up and writing. All six settings passed 18/18 factual checks. The short records and archive are development controls. Actual free memory, draft behavior, CPU work and answer text can vary. There is only one process per setting and no paired distribution over independent desktops. [Selection plan](screen-plan.json) · [Per-request comparisons](screen-results.json)

## One new 131,072-token theatre ledger

| Configuration | First text | Next text | Reused at revision | Revision begins | Handover tok/s | Whole chat | Mechanical | Facts after review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Static 2,048 | 190.36 s | 0.76 s | 131,223 | 5.70 s | 46.13 | 205.92 s | 3/4 | 3/4 |
| Static 4,096 | 163.03 s | 0.83 s | 131,223 | 4.98 s | 41.90 | 180.46 s | 2/4 | 3/4 |
| 2,048 partial | 161.29 s | 0.78 s | 131,179 | 5.05 s | 46.38 | 175.99 s | 2/4 | 2/4 |

All three settings got the order list and historical quantity right. Every initial total was wrong. Both static settings corrected the sum after the amendment. The partial build returned 2,054 with all three correct order codes. Static 4,096 also gave the superseded order ID, which the mechanical checker rejected despite correct facts.

The authorized amounts were 437, 816 and 528, totaling 1,781. Maple Gallery was largest. The signed late change replaced 437 with 712, for a revised 2,056. The correct historical answer includes 654 and XR-68. This test uses one fresh file with 3,737 routine records plus the conflicting entries. Each method generated its own intervening answers. The scripted request texts match but follow-up contexts can differ. Separate thinking and tools were off.

The partial mode switched 2 times into the large reading mode and back. It restored 338, 349 expert slots respectively. The final follow-up reused 133,680 tokens. Missed the full predeclared mechanical gate. The timing limits require first text within 5% of 4,096, at least 10% ahead of 2,048 and handover speed at least 95% of 2,048. A separate review addresses factual equivalents and never replaces the mechanical result. [Long design](archive-design.json) · [Raw replies](archive.json) · [Gate and timings](archive-results.json)

## Matched verification on fresh work

| Method | Delivered | Exact form | Within 32 s | Elapsed | Tools | Correct/min |
| --- | --- | --- | --- | --- | --- | --- |
| Direct | 5/16 | 4 | 5 | 43.9 s | 0 | 6.83 |
| Extra High | 9/16 | 7 | 9 | 77.6 s | 0 | 6.96 |
| Direct + tools | 15/16 | 13 | 15 | 54.8 s | 12 | 16.43 |
| Extra High + tools | 6/16 | 5 | 6 | 119.4 s | 13 | 3.01 |
| Draft reviewed | 13/16 | 10 | 13 | 63.7 s | 0 | 12.24 |
| Guided check | 14/16 | 9 | 14 | 66.1 s | 12 | 12.71 |

| Method | Numbers / 8 | Records / 2 | Code / 2 | Ask / 2 | Literal / 2 | Self-contained / 14 |
| --- | --- | --- | --- | --- | --- | --- |
| Direct | 1 | 0 | 0 | 2 | 2 | 5 |
| Extra High | 3 | 0 | 2 | 2 | 2 | 9 |
| Direct + tools | 7 | 2 | 2 | 2 | 2 | 13 |
| Extra High + tools | 1 | 2 | 1 | 0 | 2 | 4 |
| Draft reviewed | 7 | 0 | 2 | 2 | 2 | 13 |
| Guided check | 6 | 2 | 2 | 2 | 2 | 12 |

Direct with tools delivered 15 of 16, with all 16 core answers correct after reviewing the substance. Extra High with tools delivered 6 of 16. Six additional answers were correct but exceeded the requested form. Two chose the wrong largest depot, and two personal-choice requests hit the tool limit before Qwen asked. Simple tool counts miss these distinctions.

| Setting | Correct content | Mechanical delivery | Content on self-contained / 14 | Wrong or incomplete |
| --- | --- | --- | --- | --- |
| Direct | 11 | 5 | 11 | linens, rendering, totes, roster, version |
| Extra High | 14 | 9 | 14 | roster, version |
| Direct + tools | 16 | 15 | 14 | — |
| Extra High + tools | 12 | 6 | 10 | ceramics, linens, posters, notes |
| Draft reviewed | 13 | 13 | 13 | linens, roster, version |
| Guided check | 15 | 14 | 13 | linens |

This secondary review looks at the answer the user would have to rely on. Extra text is allowed if it leaves a single consistent core answer. Two direct answers gave an incorrect opening and a conflicting correct value later. Those still count as failed handoffs. Some successful questions included unnecessary commitments about future actions or lasting preferences. The review covers core decisions, not every volunteered detail.

| Policy | Calculation tasks | File tasks | Patch tasks | Choice tasks | Copy tasks | Failed operations |
| --- | --- | --- | --- | --- | --- | --- |
| Direct + tools | 7 | 2 | 1 | 0 | 1 | 3 |
| Extra High + tools | 7 | 2 | 1 | 1 | 0 | 3 |

These columns count tasks where Qwen chose at least one tool, grouped by type of request. Tool operations can be more numerous. The guided arm used preselected evidence, including plausible alternative computations. It gets no credit for choosing tools. The two file questions require one real recorded read each. An unaided model can correctly report missing access and still have no delivered file answer.

| Change | Newly passed | Previously passed, now missed |
| --- | --- | --- |
| Direct → Extra High | rendering, batches, parser, rounding | — |
| Direct → Direct + tools | ceramics, linens, afternoon, banners, totes, batches, roster, version, parser, rounding | — |
| Extra High → Extra High + tools | roster, version | printing, batches, parser, posters, notes |
| Direct → Draft reviewed | ceramics, afternoon, banners, rendering, totes, batches, parser, rounding | — |
| Direct → Guided check | ceramics, afternoon, banners, rendering, totes, roster, version, parser, rounding | — |
| Draft reviewed → Guided check | roster, version | batches |
| Direct + tools → Extra High + tools | rendering | ceramics, linens, afternoon, banners, printing, totes, batches, parser, posters, notes |

A second unaided look raised delivery from 5 to 13. It removed several extra explanations and fixed two contradictory headlines. On the time lookup it also converted a sensible admission of missing evidence into an unsupported answer. Guided evidence reached 14, adding two verified file results and losing the requested form on the batch-limit question. One arithmetic check confirmed a total without resolving the winning label.

The independent check and plain review start with identical direct drafts on 12 applicable tasks. On two private choices and two literal answers both keep the original direct response. The weighted totals charge each strategy for the initial draft, including on inherited cases. They must not be added together as actual lab time. The 96 method-by-request outcomes represent 16 synthetic tasks, 110 verification model calls and overlapping variants. The strict column includes a question check for private choices. The timed column requires mechanical delivery within 32 seconds and 1,280 generated tokens. An in-flight call was allowed to finish for inspection. The Extra High request setting was explicit, with at most 760 thinking tokens in one call. Simple task grading prioritizes the requested form. The mechanical score does not check every side claim. The secondary content reading is an AI audit, not a human preference label. It accepts additional correct explanation but excludes contradictory final deliveries. The poster question is credited for seeking a choice. Statements about later booking or standing preferences require separate scrutiny.

The study used the original server executable with a private, read-only set of three native function tools. It could calculate bounded expressions, read the fixture record for the current project, and execute two existing patch candidates on fixed tests. No general shell access or arbitrary model-written code ran. The engine’s exposed thought text was discarded and only its character count retained. This isolates decisions under controlled evidence. It is not an end-to-end Qwen Desktop, personal history or external benchmark comparison. [Design](verification-plan.json) · [Calls and visible replies](verification.json) · [Case review](review.json)

## Did Qwen use a calculator on the 128K error?

| Ledger condition | Prompt tokens by turn | Sum tools | Revision tools | Time |
| --- | --- | --- | --- | --- |
| whole_tools | 131498 / 134013 | 1 | 0 | 173.6 s |
| short_direct | 381 / 486 | 0 | 0 | 2.9 s |
| short_tools | 720 / 898 | 1 | 1 | 5.5 s |
| short_extra_tools | 720 / 822 | 0 | 0 | 6.4 s |

With optional tools in the full replay, Qwen chose the calculator for 437 + 816 + 528. It returned 1,781 and Maple Gallery, then answered the signed revision with all three right codes and 2,056 without a second calculation call. It reused 131,582 tokens on the revision. All four replays got both core results right. The short direct version took 2.87 seconds and the full replay took 173.56 seconds. The latter began with 131,498 tokens including tools and the earlier reply. The evidence was selected manually for the short versions. Replaying a different tool surface and cache history can change generation, so this is not a causal estimate of tool benefit.

Each replay starts with the same correct three-row answer produced on the long project. The long input preserves the complete initial user record and adds tool schemas. The short inputs include the six decision-bearing lines and both edits selected by the researcher. Their faster reading cost presumes a successful selector. Each variant continues from its own answer to the first arithmetic request, so the later histories can differ. These are exploratory replays on a known failure. [Follow-up design](follow-plan.json) · [Visible replies](follow-replies.json)

## Does a tool that keeps labels with numbers help?

| Extra High | Numeric / 6 | All / 8 | Within 32 s | Tool executions | Used linked tool | Total seconds |
| --- | --- | --- | --- | --- | --- | --- |
| ordinary | 2 | 2 | 2 | 16 | 0 | 75.2 |
| reminder | 4 | 4 | 4 | 11 | 0 | 68.2 |
| linked | 3 | 3 | 3 | 20 | 6 | 77.2 |

On the six numerical tasks, the ordinary tools delivered 2/6, the reminder 4/6 and the linked operation 3/6 under the original output rules. Reading the actual totals and winning labels separately gives 4/6, 6/6 and 6/6. For example, ordinary tools checked three sums but picked Teal at 706 over Iris at 729. Both interventions recovered Iris. All six executions of the new tool returned correct total and winning labels, including both ties. There was no advantage in substantive accuracy over the simpler reminder on these six cases. All three policies exhausted tool limits on both the copy and customer-choice controls. A failed tool budget is a failure of this combined policy and harness. It does not establish that the model could never recover with more time.

The three settings have the same core tools. The reminder adds one sentence about checking every requested result. The linked variant adds one optional function that returns the total, maximum and all tied labels for the supplied rows. It cannot decide which revision is authoritative. Six numeric cases include two ties. Two additional cases test simple copying and a personal choice. The study was authored in response to the first experiment. It is development evidence from the same general problem family. [Additional design](joint-plan.json) · [Actual attempts](joint-answers.json)

### Follow-up with the direct policy and tool withdrawal

The original direct policy with optional tools delivered 3/8 in 40.01 seconds on the new mix. In four cases it guessed filenames until the operation limit, and on one it named only Moss despite a tie with Pine. With tools withdrawn, both effort settings asked which site to use and identified FOIL-439, but added text to an exact-copy request. Extra High also wrongly suggested no site information had been supplied before accepting the two eligibility statements. Exposing tools can induce unproductive work, and removing them does not by itself solve instruction following. These are different tasks from the first 16, not a before-and-after loss of ability.

[Protocol](withdrawal-plan.json) · [Replies and tool use](withdrawal-answers.json). The original Extra High tool-enabled comparison comes from an earlier process. The direct transfer was chosen after inspecting other results, so this is a development check on exposed material.

## Decision

Test whether visible evidence that a file exists should trigger file access on a fresh native Desktop project. Compare ordinary tool access, a short grounding reminder, a bounded listing before guessed reads and task-sensitive tool exposure. Include named files, real files with unknown names, stale indexes, self-contained text and unresolved personal choices. Keep the linked calculator experimental and compare its end-to-end use with a simple reminder and the direct policy. Repeat memory comparisons in interleaved blocks with placement, page activity and draft acceptance recorded. Keep the ordinary 2,048 profile and the later replication reserve intact.

The [11 teaching candidates](teaching-candidates.json) link visible student decisions to source observations, verified alternatives and a proposed change of premise. Treat them as AI-authored development examples. They are neither reference-model wins nor blind human comparisons. Different capabilities between runs remain explicit. No example was trained into the daily model.

360 logged benchmark requests across the finished groups include warm-ups and diagnostic controls. Fixture tokenization and restoration of the daily model are excluded. A separate long replay start used a short-task HTTP timeout of 150 seconds. It timed out before the first result, logged only its warm-up and was repeated with a 480-second transport timeout. This interrupted start is outside the counts above. [Retry record](transport.json). No rental was used. The separate laptop, other workloads, long natural projects and the full desktop agent remain untested here. The companion research kit contains a standalone CPU verifier and measured inputs. The local research code targets a single text slot, eight CPU workers, Q8 KV, MTP 1, 135,168 positions and the installed SC117 UD-IQ4_XS weights.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov, original author. Modifications cover temporary workspace sizing, partial expert refilling, slot and byte verification, resource checks and telemetry. The modified RustingStrata code and patches retain the [original license](LICENSE.md).
