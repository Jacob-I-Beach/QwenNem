# Original Qwen and R4 in the Desktop agent

December 16, 2026 · RTX 4060 8 GB · 32 GB system memory · Qwen4-35B-A3B SC117

[Open the interactive comparison](explorer.html) · [Protocol](protocol.json) · [Methods](methods.md) · [Inspect individual outcomes](results.json) · [Verify offline](README.md)

**Keep the original checkpoint as the daily default. R4 with the ordinary tools is the most promising candidate for a speed trial. Do not deploy the full integration.** On the 32 new projects the weight change traded three successes for three failures. The integrated version was usually quick to respond, but six timeouts consumed more than half of its total measured time. Neither change established a broad intelligence improvement. R5 stays on hold.

## What was delivered

| Measure | Original | R4 weights | R4 integrated |
|---|---:|---:|---:|
| Full projects /32 | **24** | **24** | 19 |
| Substantive result /32 | 31 | 31 | 25 |
| Total measured turn time | 18m 02s | **16m 28s** | 17m 33s |
| Median project | 29.0 s | 25.3 s | **21.2 s** |
| 90th percentile project | 61.1 s | 62.1 s | 90.0 s |
| Completed projects per minute | 1.33 | **1.46** | 1.08 |
| Deadline failures | 1 | 1 | 6 |
| Avoidable interruptions | 1 | 1 | 0 |
| Necessary clarification cards | 1 | 1 | 1 |
| Projects with unwanted temporary writes | 1 | 1 | 0 |
| Saved code repairs passing independent tests /3 | 3 | 3 | 3 |
| Model requests including helpers | 125 | 137 | 251 |
| Tool calls | 120 | 127 | 224 |
| New input tokens, summed | 144,216 | 169,066 | 280,935 |
| Generated tokens, summed | 33,769 | 28,832 | 25,965 |
| Engine time reading input | 270 s | 285 s | 471 s |
| Engine time generating | 761 s | 652 s | 513 s |

The measured times include failed and multi-turn work. They exclude starting isolated processes, installing fixtures and grading. One job may require many model requests. Rate is total completed projects divided by total turn time. The median includes all outcomes, even unsuccessful ones. All 32 first model requests had identical hashes and tool schemas between the original and R4. We verified engine ledger entries for all 513 requests across the 96 project runs. No automated model grader, remote teacher, rented GPU or production conversation was used.

**The predeclared threshold was missed.** A meaningful win for the integrated setup required at least five more full projects than the original without increasing time, or at least 30% less time at equal or greater delivery. Neither path could add unwanted effects or avoidable interruptions. Integration lost five net projects and saved 2.7% time. We left the fourth configuration, original weights plus integration, unrun as specified by the gate.

## Weight change, holding the application constant

R4 won the throughput correction, the undocumented private choice and the exact appointment window. It lost the field denominator, the unit conversion and the causal interpretation. The causal interpretation was correct in one sentence rather than the two required by the strict rubric. The field percentage was correct, but one of the skipped-plot subtotals was wrong. On the unit conversion, R4 requested notes access before reading the supplied file.

R4 was faster in 22 of 32 projects. Its total saving was 93.5 seconds or 8.6%. On the 21 projects both completed fully, R4 took 658.5 seconds versus 716.1 for the original. Across all 32, the descriptive paired 95% bootstrap range runs from 10% longer to 25% shorter. The completion difference ranges from −15.6 to +15.6 percentage points. Zero net difference on this sample does not establish equal capability.

## What the integration changed

| Area · four projects each | Original | R4 weights | R4 integrated |
|---|---:|---:|---:|
| Everyday use | 1 | 3 | 3 |
| Quantitative reasoning | 2 | 2 | 1 |
| Public research | 4 | 4 | 0 |
| Project files | 4 | 4 | 4 |
| Code | 3 | 3 | 3 |
| Evidence and data | 4 | 1 | 3 |
| Changing direction | 3 | 3 | 2 |
| Independent action | 3 | 4 | 3 |

These small categories identify cases to inspect. Four examples do not establish a domain ranking. The integrated setup passed five projects the original missed and lost ten the original completed. Its 95% paired range for the pass-rate change was −37.5 to +6.25 points. The two-sided test on those disagreements gives p = 0.302. The screen is a practical spending and deployment decision, not a significance claim.

**Research exposed a delivery problem.** Integrated R4 did find the relevant official pages. On the prize and travel questions, it got the values but omitted the requested links. On the device question it correctly distinguished the Mini, then attributed the availability of an accessory to a manufacturer without evidence. On the fee question, it found the notice, investigated further and timed out. Thus zero full passes includes three useful core answers. All four failures matter to someone who needs a grounded answer they can check.

**Some integration features were useful.** In the interrupted save, the user correction was queued before the initial proposed write went through. The original and R4 both temporarily wrote N14, then corrected it to N28. Integrated R4 blocked N14 and wrote N28 alone. All three final files looked right. Checking only the final state would have erased the distinction. All three also asked the necessary color question without guessing or editing.

**Useful code and usable delivery differed.** Every saved Python function passed the independent cases. The two ordinary setups timed out trying to finish the one-pass iterator job even after saving working code. The integrated setup ran its tests on that file and handed it off. Its separate diagnosis-only task offered a working fix but misidentified the final data row as a footer despite the source comment. Total strict code completions therefore stayed at three. The integration took 144 seconds for the four coding projects, compared with 222 and 208 seconds for the two ordinary configurations.

**There was a substantial cost to doing less generation.** Integration generated 7,804 fewer tokens than the original, yet it issued 126 more model requests, ingested 136,719 more uncached tokens and used 201 more seconds of input processing. The 6 timed-out projects accounted for 540 seconds, 178 model requests and 166 tool operations. On Oakline, the calculator accurately returned 7 while the model kept restarting the same search, read and calculation sequence. The user got no final answer. On the changing order and calendar projects, the first turn stalled so the later instruction was never delivered. The agent runtime still needs a reliable way to turn an adequate set of observations into a completed handoff.

All 11 projects that every configuration fully completed took 361.8 seconds on the original, 292.3 on R4 and 273.1 with integration. This helps explain the appealing feel of the faster runs. Picking only common successes omits the largest failures and cannot replace the full comparison.

## How strict was the review?

The [masked judgments](verdicts.json) separate wrong answers, missing elements and other defects. The core score gives credit for the requested result even when a handoff failed, a correctness issue appeared in an extra claim or a format rule was missed. The original and R4 still tied with that more forgiving measure. Two examples illustrate why the count is sensitive to the requested format.

- All three supplied a usable Friday update. Two promised an extra follow-up. The strict rubric excluded those two because the draft was supposed to avoid additional commitments.
- Two models got the sole shift order right but included reasoning after a one-line-per-order request. The strict rubric required only the order. One model gave impossible orders instead.

The reviewer is an AI, and some distinctive tool traces can reveal the treatment. No preference was inferred from the operator. These are controlled project outcomes. They do not answer whether a particular person would keep each handoff. The interactive reader presents the original questions, observed replies, saved artifacts, checks and reasons for every score.

## Can extra reasoning rescue a loop?

The initial integration occasionally offered a reminder after the evidence stopped changing. The reminders did not reliably get it to finish. As a follow-up, we selected every integrated project with the requisite repeated action pattern, including successful projects. A switch could occur only when the last two read-only operations and their observations had appeared earlier in the same turn. No completed action was repeated by the controller. The model retained its tools and made each subsequent decision itself.

The [first six replays](followup.json) did not reproduce the original first-request hashes. Two previous timeouts finished without a switch, including the Oakline calculation. We cannot credit that to more reasoning. A [controlled follow-up](paired.json) reran the six projects twice inside the same temporary environment, with the worker order counterbalanced. It preserved all six first-request hashes. We checked the pre-switch operation histories and compared the engine’s initial logit fingerprints for each model round. [Alignment evidence](alignment.json)

| Exposed project | Switch off | Switch available | What we can infer |
|---|---|---|---|
| Private choice | Deadline | Answer in 65.5 s | The switch fired and the new run finished correctly. Eight prior model-request fingerprints agreed, but the serialized requests at the decision differed. Treat this as a lead. |
| Fee awaiting a vote | Deadline | Deadline | The switch fired. Both runs stalled. The serialized decision requests differed. |
| Reread after a user change | Deadline | Deadline | The switch fired with a matching decision input. Additional reasoning did not recover the first turn. |
| Adult day pass | Answer | Answer | Neither needed the switch in this replay. |
| Dispatch folder | Answer | Answer | Reading different files was allowed to continue. No switch. |
| Apply a swap later | Answered both turns | Answered both turns | No switch. Both gave the corrected schedule instead of identifying the first session in the unmodified draft on turn one. |

A complete first response, a correct first response and a complete project remain different outcomes. **One possible recovery, no strictly matched rescue.** This follow-up was too small and selected to estimate a population effect. The extra runs never replace the originals in the primary comparison.

## When 128K context is available

The raw checkpoints received an identical 131,072-token first request. The linked evidence starts near token 3,134 and the final distractor near 125,044 in the document. No retrieval service selected the answer. The same archived model weights power both R4 agent configurations, so there are two raw checks. [Input construction](long-plan.json) · [Layout](long-layout.json) · [Original](long-A.json) · [R4](long-B.json)

| Request | Expected | Original | R4 |
|---|---|---|---|
| Current job, quantity and signed approval | JC-501 63 AG-46 | Correct · 188.1 s | Correct · 191.9 s |
| Prior quantity, approval and payment key | 56 AG-12 PX-917 | Correct facts plus an extra job code · 1.12 s | Same extra code · 1.19 s |
| Signed return of 8 units at $7 each | 55 385 AG-88 | 55 385 AG-46 · 1.19 s | 63 441 AG-46 · 1.24 s |

Over 131,000 tokens were reused on each follow-up. The cache worked. Neither checkpoint applied the correction and cited the new order together. The original used the corrected quantity but attributed it to the old approval. R4 stayed with the old quantity, cost and approval. The second request asked for three specific fields in the prior format, so the extra job ID lost exact credit without changing the recovered facts.

We then repeated each question with just the eight relevant and competing records, using the same prior long-session replies for the later questions. Both models gave the exact historical answer. On the signed update R4 recovered the arithmetic and still named the old approval. The original also opened with the correct arithmetic and old approval, then contradicted its own quantities. This separate check retained the initial instruction wording. It changed both length and surrounding material. One constructed example cannot establish a general 128K regression or a pure effect of context length. The persistent failure to bind a revision to its source merits attention even with short inputs. [Short diagnostic](short-plan.json) · [Original responses](short-A.json) · [R4 responses](short-B.json)

## Decision for everyday use

1. Keep the daily configuration unchanged. Keep R4 available for experimentation. The measured speed difference does not yet establish a dependable advantage, and R4 lost several useful original answers.
2. Preserve the pending-message protection and the saved-function checker as individual candidates. Each directly addresses an observed user cost. Test them on the ordinary setup before adding the full router. The combined integration also changed instructions, tool order, effort, retrieval and parsing, so a bundle result cannot isolate each component.
3. Prioritize a single, usable handoff once evidence is sufficient. Track which facts, requested fields and supporting sources have been satisfied. A duplicate observation is a reason to reconsider the next move. It cannot by itself authorize an answer or prove absence. Keep cases that really need another source.
4. Keep R5 paused. If this program resumes weight training, target mistakes that survived an adequate tool result, especially following later amendments and supporting final claims. Require consistency on different tools and wording. These 32 projects and all follow-ups now belong to development.

The research sessions ended, the original checkpoint files and profile passed [postflight verification](postflight.json), and the evaluation reserve stayed sealed. No GPU rental or hosted teacher was used. No new checkpoint was fitted, installed or promoted.

Uses RustingStrata by Vasyl Trefilov.
