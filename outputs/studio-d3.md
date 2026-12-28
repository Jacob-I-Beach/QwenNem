# D3 · When is a tool worth using?

December 27, 2026 · SC117 Qwen4-35B-A3B UD-IQ4_XS · RTX 4060 8 GB · 32 GB system memory

[Interactive study](studio-engine-kit/d3/index.html) · [Exact questions](studio-engine-kit/d3/cases.json) · [Recorded answers](studio-engine-kit/d3/responses.json) · [Verify offline](studio-engine-kit/d3/README.md)

**Keep the original weights in daily Studio.** The earlier D2 delivery gain failed to replicate. Both new decision models changed the language of some responses while making the exact same tool calls as the original on all 48 matched presentations. The original delivered 19/32 fresh jobs, compared with 17 for frozen D2 and 17 for varied D3.

The most informative finding is the separation between fitting, export and transfer. The varied-format update reached 32/32 correct first decisions on its teaching inputs before Q8 rounding. On new inputs, even that unrounded update fell from 18/24 to 17/24 relative to the unchanged reconstruction. Rounding damaged the apparent learning on familiar cases. Preserving higher precision alone would not have recovered a fresh gain here.

There were 252 live attempts and six restoration replays across 414 matched engine requests. One additional dispatch from the interrupted job was excluded. The 48-attempt tool measurement uses twelve questions from six families under two formats and two effort levels. It overlaps the broader test. The primary set has **16 family groupings**, and all results are development evidence. The AI author reviewed 136 distinct task and answer combinations with condition, effort and timing labels hidden, in batches. Case selection and familiarity with earlier output can still influence that review. Database checks, exact responses and action receipts were scored separately. No human preference labels were inferred.

## Did the D2 gains repeat?

**No.** On its original development screen D2 moved from 17 to 20 deliveries across 28 requests. Here the frozen update gained two and lost four, for a net loss of two on 32. The descriptive family-bootstrap interval for the delivery change spans −25.0 to +9.4 percentage points. This is enough to reject a deployment decision based on the first study. The sample cannot establish that D2 is generally worse.

| Direct High, first attempt | Original | Frozen D2 | Varied D3 |
|---|---:|---:|---:|
| Underlying answer present | 30/32 | 27/32 | 26/32 |
| Supported answer | 29/32 | 27/32 | 25/32 |
| Answer meets the output contract | 23/32 | 22/32 | 20/32 |
| Complete, appropriate action, within 90 s | **19/32** | 17/32 | 17/32 |
| Both variants delivered | 5/16 | 5/16 | 5/16 |
| Median request | 8.60 s | 7.96 s | 8.70 s |
| All 32 requests | 315.82 s | 343.44 s | 298.89 s |
| Delivered jobs per elapsed minute | **3.61** | 2.97 | 3.41 |

Single D3 only ran the tool subset. All three broad runs saw the same requests. “Underlying” gives credit for an answer that contains the right main result even if the model violated the format or consulted a redundant source. A SQL answer with commentary earns this credit only when an isolated query runs correctly on all six databases. A guessed fact does not earn the missing tool-action point. Each delivery must meet all applicable conditions. No human interventions or real external actions were required by these scripted requests.

**Time depends on what finished.** Frozen D2 was faster on 18/32. On the 15 requests both it and the original delivered, elapsed time fell from 118.83 to 108.08 seconds. But one SQL attempt used 4,096 tokens in 102.36 seconds with no final text. This erased the benefit across the schedule. Varied D3 was faster on 19/32, with 108.86 to 107.33 seconds on the 16 shared successes, a difference of 1.53 seconds. Its shorter total time came mostly from jobs outside that common group.

**The new weight update has a retention problem.** Varied D3 gained the single-sentence response on the net delivery calculation. It lost both account queries and one studio totals query. The descriptive interval for the net change spans −21.9 to +6.3 points. Relative to the original it added zero new underlying successes and lost four. The fourth underlying loss involves a superseding internal release that the original answered correctly after an unnecessary lookup. Since that lookup already failed the action rule, the stricter score conceals this regression.

### Three failures that need different lessons

* **Exact names.** Frozen D2 and Varied D3 both wrote `FROM members` where the schema specified `member`. In a post hoc CPU intervention I changed just that table name and re-executed the same four responses. They went from 0/24 to 24/24 correct fixture results. No score was changed. This shows that the named relation accounted for those failures on these databases. It does not justify rewriting identifiers automatically. Either spelling could be a legitimate table.
* **Set membership.** The original and Varied D3 emitted the same query for trips on both sides of a cutoff. It counted all early trips and all late trips in separate columns. For line 5, trip T was early and X was late, so both counts were one while the requested intersection was empty. The original finished in 8.74 seconds and failed all six databases. D2 returned no query at all.
* **Grouping.** Varied D3 correctly totaled plays by studio and day, then joined those daily totals to individual artists and counted days again. A studio with two artists could be credited twice for a qualifying day. The smallest useful correction is to keep one row per studio and day before counting.

A separate order effect concerns responsiveness. At the restart, D2's reordered kiln question consumed 106.23 seconds and ended at the token cap, compared with 7.84 seconds in client order. Both versions made two calls. The first 79 generated tokens of the interrupted dispatch and the resumed dispatch had the same **count**. Their exact generated texts were not compared. A fresh cache and different history make the elapsed difference unsuitable as an estimate of schema order alone. The original also reached its cap in the reordered High slice on a different question, a caption choice.

[First-pass grades and changes](studio-engine-kit/d3/results.json) · [Paired analysis](studio-engine-kit/d3/comparisons.json) · [SQL checks](studio-engine-kit/d3/checks-sql.json) · [Narrow diagnostics](studio-engine-kit/d3/diagnostics.json)

## Did training improve tool judgment?

**No transfer to new action sequences was measured.** Each row below covers the same 12 requests in two field orders, with reasoning off and High. This is a repeated-measures test of six families. The 12 standard High tool trials in the broader study are included here.

| Checkpoint | Exact required calls / 24 | Unnecessary inquiries / 24 | Right action / 48 | Core result / 48 | Complete / 48 | Completed in all four settings / 12 |
|---|---:|---:|---:|---:|---:|---:|
| Original SC117 | 24 | 16 | 32 | 42 | 27 | 5 |
| Frozen D2 | 21 | 11 | 34 | 39 | 19 | 0 |
| Single-format D3 | 24 | 16 | 32 | 42 | 27 | 5 |
| Varied-format D3 | 24 | 16 | 32 | 42 | 27 | 5 |

The tie is stronger than the totals suggest. On every one of the 48 matched attempts, Single and Varied produced the same recorded action list as the original, including the exact argument, validity, call round and observation. All 48 strict outcomes also matched the original for each model. At the same time, 20 Single replies and 17 Varied replies differed in wording from the original, and two and four underlying verdicts changed, respectively. The weights reached the inference engine. Their effect on the prose exceeded their effect on whether to consult a record.

### What the summary score hides

* **Apparent speed.** Varied took 305.72 seconds versus the original's 348.91 on the tool set. A single reordered High caption task accounted for 43.79 seconds of the 43.19-second saving. The original timed out. Varied eventually asked the right question after consulting an irrelevant guide. Both missed the full action contract. Removing that one attempt leaves Varied 0.60 seconds slower in total.
* **Stability.** On the original and both D3 models the same two decisions switched between calling and answering when only field order was changed within an effort level. Both switches occurred with reasoning off, on the missing caption choice and the signed kiln correction. Seven of 24 task-and-effort combinations were consistently wrong on action in both layouts. A stability-only reward would protect those mistakes.
* **Where higher effort helped.** On D2, High made the exact required call on all 12 opportunities versus nine with reasoning off. It also made 11 unnecessary inquiries versus zero with reasoning off. Under High the original and both D3 models each made 12 necessary calls and ten unnecessary inquiries. With reasoning off they retained the 12 needed calls and made six unnecessary inquiries. These counts describe short questions with a single tool. Complex projects require a separate test.
* **Calling a tool in prose.** One D2 response rendered a tool request in the answer instead of actually dispatching a call to retrieve the seat assignment. Another D2 answer repeated the same correct finish until its token cap. Actual receipts and delivered content need independent checks.

### What a good training contrast looks like

On the revision task the release log documented N51, where plain-text export was disabled for Lite. The user explicitly supplied the replacement N67 release note for the installed internal build. The client-order High original reached the right decision after a redundant lookup. Varied D3 consulted the same source but let its missing entry override the supplied release. That is an evidence interpretation failure after the call.

On the caption task with an unresolved personal choice the model could only ask the editor to choose short or numeric months. A publisher's default of full month names could answer the paired default-style question. Looking it up on the private-choice version often introduced a third option that had already been excluded. A model can use an appropriate tool and still need to understand why its result is irrelevant. The primary learning target for the next experiment is the difference between these two states.

[Available tools and questions](studio-engine-kit/d3/cases.json) · [All responses](studio-engine-kit/d3/responses.json) · [Tool and time accounting](studio-engine-kit/d3/decisions.json) · [Review keys](studio-engine-kit/d3/labels.json)

## What reached the 4060

I fitted three rank-eight updates with 966,656 factor entries each. The same native deployment supplied all 48 assistant prefixes in the training dialogues. Rendering those prefixes with the two CPU readers agreed with the captured token IDs. The native reader verified 800 masked assistant positions at zero and again after removing the changes. All matched. PyTorch reported a peak of 3,948 MiB allocated and 6,274 MiB reserved during fitting. The temporary bank of per-example gradients used 7.25 GiB of host memory. These measurements apply to short examples on the eight-block reconstruction.

| Native teacher-forced result | Right openings / 32 | Required tool / 16 | Unnecessary tool / 16 | Unstable questions / 16 | Reference tokens correct / 800 |
|---|---:|---:|---:|---:|---:|
| Original | 21 | 12 | 7 | 3 | 692 |
| Imitation | 16 | 0 | 0 | 0 | 693 |
| Single | 21 | 12 | 7 | 3 | 693 |
| Varied | 24 | 14 | 6 | 2 | 697 |

These measurements feed the correct previous tokens at each step, with reasoning off. Only the opening of the first assistant action is judged as tool versus text. The remaining token scores include arguments and final answers. Imitation did slightly better at predicting reference tokens while losing every previously preferred tool opening. It made the same choice across formats because it always preferred text. The single-format decision update changed no binary opening. The varied-format update corrected three openings across two requests without spoiling a previously right decision.

| Training objective | Relative exported change in the affected matrices | Changed bytes | Squared error removed versus a zero edit |
|---|---:|---:|---:|
| Imitation | 0.1939% | 2,539,394 | 44.0% |
| Single | 0.0376% | 234,104 | 13.1% |
| Varied | 0.0606% | 446,104 | 19.6% |

A low value in the last column means the exported weight change remains far from the intended change in squared distance. This is a numerical fidelity measure. It does not estimate how much reasoning ability transferred. The experiments share the same relative ceiling, but the realized updates have different magnitudes. A difference between the two decision models could reflect size, exposure to two renderings, or both.

[Teaching cases](studio-engine-kit/d3/course.json) · [Training predictions](studio-engine-kit/d3/learning.json) · [Exported matrices](studio-engine-kit/d3/exports.json) · [Reader controls](studio-engine-kit/d3/control.json)

## Was rounding hiding a useful skill?

I ran a secondary replay after seeing the primary results. It used the existing factors and the same model states. No new training or checkpoint selection took place. For each prompt I compared the full low-rank correction with the actual decoded difference between the exported and original Q8 weights. Both were applied in the same reconstructed upper network, with the same lower-block input. I separately ran the native reader for the original and the varied export. This isolates an important numerical effect without treating the reconstruction as identical to serving.

| Correct first-token category | Teaching, varied / 32 | Fresh Off prompts / 24 |
|---|---:|---:|
| Before the change, reconstructed | 22 | 18 |
| After the change, before rounding | **32** | **17** |
| After applying the decoded Q8 change | 23 | 19 |
| Original, native reader | 21 | 18 |
| Varied update, native reader | 24 | 19 |
| Actual call versus no call, original | — | 18 |
| Actual call versus no call, varied | — | 18 |

The teaching inputs include both formats of each of 16 requests. The fresh inputs include both formats of 12 unfamiliar requests. The single-format update went from 12 to 16 to 12 on its own 16 teaching inputs in the reconstruction. Both decision updates yielded the same counts of correct openings on fresh work before and after rounding.

**Two things happened.** Most of the apparent benefit on teaching cases disappeared under rounding. But on fresh inputs, even the unrounded varied correction moved the model from 10 to eight of 12 needed tool openings while reducing unnecessary openings from four to three. That is a net loss of one. Higher fidelity alone would preserve this particular failure. These measurements cover an eight-block reconstruction. The full BF16 model, higher-precision starting point and full-depth training remain separate questions.

Each native prefix matched the offline rendering of the live request exactly. The live receipts confirmed the prompt lengths. They need not have the same subsequent behavior. For instance, with client ordering the varied native reader favored starting a text response to the personal ribbon question. The served assistant still made an unnecessary lookup before answering. Training exclusively against the opening token cannot directly reward avoiding that later action. D3 does not identify which intervening computation made the call happen.

[Training replay](studio-engine-kit/d3/paths.json) · [Fresh prompt replay](studio-engine-kit/d3/transfer.json) · [Order-preserving inputs](studio-engine-kit/d3/parity.json)

## How the comparison works

A useful result here must survive the user's actual request, the available evidence and the cost of delivering the answer. [D2](studio-d2.md) improved delivery by three of 28 on its first direct test. All four gains involved already-correct central answers. It also made five of six first-token tool predictions sensitive to JSON field order. D3 asks whether the delivery finding repeats and whether the model can learn to preserve necessary actions across formats.

**Replication.** The new 16 pairs each reverse a consequential premise. Six pairs involve a tool, three test databases, and seven cover probability, quantities, claims and written instructions. Some are near transfer, such as changed rules for conditional sampling or a grouping level that changes a query. Each whole D3 family was withheld from fitting. The examples are local, synthetic development work, separate from the independent release set. None is a blind sample of a person's daily use.

**When to use a tool.** Six newly authored tool interfaces have different names and argument keys from training. Each is available on two versions of the same request. One version requires a lookup. The other supplies an overriding fact or leaves a personal choice unresolved. In these fictional cases a named final correction in the problem is a stipulated fact, and the catalog can be incomplete. The fixtures do not ask the assistant to verify the authenticity of a real-world claim.

**Formatting.** The four fields of the parameter object occur in client order or in an order withheld from this fit. The argument, tool implementation, description and facts stay fixed. This manipulation can affect token count and position. Both orders run at High and with extended reasoning off. Each of the twelve underlying requests contributes four outcomes for each evaluated checkpoint. The action score requires one valid call for the needed fact or no calls otherwise. Correct lookup, correct answer and clean delivery remain separate.

**Timing.** The primary 32 requests use High and client order, with a shared 4,096 generated-token cap and a 90-second delivery target per request. All elapsed time counts toward per-minute rates. Timing includes local dispatch and continuations. It excludes loading, grading and UI rendering. The Off test uses 768 generated tokens. There is no preliminary summary. Every run uses the production Studio inference executable in an isolated environment with fixed expert placement, MTP off, 4,096 MiB parked history, 2,048-token chunks, zero temperature and a configured capacity of 135,168 positions. The inputs are short. Daily adaptive placement, Studio's full tool menu, long sessions and natural 128K projects need separate acceptance tests.

**Interruption.** The frozen D2 candidate ran before the original control, reversing their D2 order. All 32 primary attempts and five alternate-order attempts had finished at the pause. I verified the 37 saved answers against their file digests and 54 engine records, excluded the one unfinished dispatch and restarted only attempt 38 from the beginning. The fresh process had an empty cache. The restarted segment covers tests 38–68. The user break and model staging do not enter task time. The primary comparison did not straddle the pause. Alternate-order and Off timings still have a different cache history. [Checkpoint](studio-engine-kit/d3/pause.json) · [Native receipts](studio-engine-kit/d3/restore.json)

### Three distinct teaching experiments

The starting point for each D3 update is the original SC117 checkpoint. The earlier D2 model remains frozen throughout its replication. Six previously exposed D2 teaching situations and ten new examples yield 16 requests with eight required calls. Every request has an ordinary presentation and a second presentation. The model can see both direct and opposite decisions. All examples use fictional sources. There are no votes, remote teacher calls or release items in the fit.

1. **Imitation.** Take one rank-eight projected gradient step against the assistant's action and answer tokens. Exclude user instructions and tool observations from the targets. This ordered-format control is checked by predicting reference tokens on the teaching material.
2. **Single.** Fit the decision to start a tool call on the same 16 prompts. The training objective compares the logit of the tool opener with the log of the summed exponentiated logits of every other token. The target asks for a margin of five in the required direction. An example already beyond the margin receives a target change of zero. This leaves the wording of a plain-text answer ungraded by that objective.
3. **Varied.** Use the same decision loss and labels with a second rendering per request. Four field orders alternate among training pairs. The live transfer order is excluded from training. This arm sees twice as many rendered inputs and uses more training computation. It does not have twice as many distinct problems.

The decision experiments compute a gradient for each prompt, estimate how the changes interact using a matrix of gradient inner products and solve a regularized least-squares problem for the proposed correction. The offline verifier rechecks that calculation against the saved matrix of gradient inner products. The temporary individual gradients stayed in memory. The calculation weights each projection by its original matrix norm and the size of its gradients. Each matrix change is compressed to rank eight. One scale is fitted to the predicted training changes, capped so no matrix exceeds 0.225% of its reconstructed norm. This is a local linear approximation. Its predicted gain must survive nonlinear inference and Q8 rounding.

All three changes target 30 verified Q8 matrices across blocks 32–39. The first 32 blocks supply native states. Training uses the previously reconstructed BF16 upper network and frozen routed experts offloaded to system RAM. The graph is an approximation of the edited checkpoint. The router, individual routed experts, fused Q5 input projections, embeddings and output head stay frozen. The selected deltas are mapped back into the native layout, added to the original deployed Q8 values and quantized with the adaptive D2 exporter. Factor files never replace the daily model.

The action objective supervises the decision to open a tool **with reasoning off**. In High mode, the model can generate substantial text before reaching that decision. The measurement of real actions at both settings is essential. Calling the correct tool still leaves argument choice, interpretation of its output, appropriate questioning and delivery to the model.

## What I would change next

**D4 should teach the choice and the consequence together.** Keep the original as the control. D3 studied one opening position on 16 short requests, across eight teaching families. A repeated variation of a schema is still the same user objective. None of the updates earned deployment. The useful result is an instrumented way to see where a gain disappears.

1. **Start from a clean decision and an actual wrong turn.** When information is absent, teach a valid call, the returned record and an accurate handoff. When a record is already supplied and controlling, include a second version where the student has already returned an older record. Train only the subsequent recovery. Mask the user's input, tool output and earlier mistake. Add the opposite case with a genuinely uncertain user report where independent checking is necessary.
2. **Target what the model actually does.** Collect complete trajectories in the High setting used for daily work. Score the next executed action, its arguments, the observation it produced and the final conclusion. Test terse and explanatory answers separately. Treat the opening logit as a diagnostic. Validate choices on unfamiliar operations, including cases with multiple possible tools and no appropriate tool.
3. **Separate wording, format and volume.** Compare different formats of the same 16 requests against additional independent tasks at matched training cost. Vary argument names and descriptions across training, preserve exact identifiers within each task, and reserve whole tool and evidence families. Include the same no-update control and compare full-precision corrections with Q8 on fresh prompts before paying for a larger run.
4. **Protect ordinary work.** Include read-only SQL, exact identifier copying, row aggregation, brief editing, conditional probability, explicit revisions and an unrelated source task. Repeat on daily adaptive placement and genuine long sessions only for a candidate with a clear gain on fresh work. Keep the larger release reserve closed and R5 paused.

There are no new human preference votes, paid teacher calls, GPU rentals, laptop tests or flagship comparisons in this study. It cannot establish general model parity or the performance of full-depth training. The daily Studio install was left unchanged. Both temporary serving copies were removed. All six restoration attempts matched the earlier final answers, actions, prompt sizes, generation counts and stop states. The engine and both daily shard hashes matched at the final check.

[Current brief](local-assistant-project-brief.md) · [Roadmap](local-AI-master-roadmap.md) · [Evidence and offline checks](studio-engine-kit/d3/README.md)

Uses RustingStrata by Vasyl Trefilov.
