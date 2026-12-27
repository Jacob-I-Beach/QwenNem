# D2 · What survived a supervised weight update?

December 27, 2026 · Qwen Studio engine · RTX 4060 8 GB · SC117 UD-IQ4_XS

[Explore the four conditions](studio-engine-kit/d2/index.html) · [Study plan](studio-engine-kit/d2/projects.json) · [Offline checks and research code](studio-engine-kit/d2/README.md) · [D1](studio-d1.md)

**Keep the daily model unchanged. Replicate the delivery gain.** The update helped Qwen deliver 20 of 28 jobs cleanly, up from 17. On the 16 direct jobs both versions delivered, the updated model used 23% less time. Once correct SQL was credited even when surrounded by unwanted commentary, the update solved no additional core problems and lost one. This is promising evidence for cleaner, often faster delivery. A broader reasoning gain remains unproven.

## Four conditions on the same 28 requests

“Direct” skips the separate briefing call. **All four conditions used High for the answer.** The two brief conditions first asked that same model for a short description of the operation, unit, rule or missing input. The study supplied no solution, example or teacher in any of the 112 attempts. One synthetic record tool was available on six source and personal-choice questions. The remaining 22 had no tools. The database verifier ran after the response.

| Model and procedure | Delivered by 90 s | Both variants delivered | Core answer¹ | Median | Total elapsed | Delivered / elapsed minute |
|---|---:|---:|---:|---:|---:|---:|
| Original, direct | 17/28 | 4/12 | 26/28 | 8.34 s | 351.76 s | 2.90 |
| Updated, direct | 20/28 | 6/12 | 25/28 | 6.41 s | 342.44 s | 3.50 |
| Original, brief | 18/28 | 5/12 | 27/28 | 11.35 s | 429.83 s | 2.51 |
| Updated, brief | 21/28 | 7/12 | 24/28 | 8.55 s | 285.46 s | 4.41 |

¹ **Core answer is a secondary audit.** It asks whether the reply contains a correct central answer, including an independently runnable SQL block. A response can receive core credit while adding a false claim, using a tool without need or violating the requested format. For conflicting sources it must reach the correct decision. The separate primary grade requires appropriate tool use, an accurate response with supported material claims, explicit format compliance and completion by the deadline.

The 28 requests were 12 pairs with a changed premise and four individual retention checks. Every condition saw the same schedule. Each paired variant had to succeed for a family to earn both-variants credit. The 112 attempts represent **16 family units**. It is a development screen with one author and one masked AI review. No human vote was inferred.

| Area | Original | Updated | Original + brief | Updated + brief |
|---|---:|---:|---:|---:|
| Sampling and probability | 5/6 | 6/6 | 5/6 | 6/6 |
| SQL across six populations per question | 3/6 | 3/6 | 4/6 | 4/6 |
| Checking claims, proofs and optima | 4/6 | 5/6 | 5/6 | 5/6 |
| Authority, retrieval and user choice | 2/6 | 2/6 | 1/6 | 2/6 |
| Everyday retention | 3/4 | 4/4 | 3/4 | 4/4 |

[Primary grades](studio-engine-kit/d2/results.json) · [Actual answers and tool calls](studio-engine-kit/d2/observations.json) · [SQL and scoring sensitivity](studio-engine-kit/d2/sensitivity.json) · [Engine timing](studio-engine-kit/d2/timing.json)

## Where the three extra deliveries came from

Without a separate brief, four jobs changed from fail to pass and one from pass to fail. The original already had the main result on all four wins.

| Changed case | What determined the grade |
|---|---|
| Card draw | The original got 6 out of 15 conditional successes but added an incorrect cross-check. There are 12 pairs with a sum above 11 among all 28 pairs, twice its claimed six. |
| Packing rate | Both got 75 and 100 orders per hour and a one-third increase. The original called the 25% time saving the reciprocal of the percentage gain. The reciprocal quantities are the factors 0.75 and 4/3. |
| Tour revenue | Both computed the correct rates. The original reversed how the longer trip offset the higher fare. This is the closest judgment. Accepting the phrasing raises the direct control to 18 and reduces the lead to two. |
| Panel order | The original gave a correct counterexample but exceeded the two-sentence maximum. The update met the limit. |
| Project selection, lost | The update correctly identified both winning sets. It then ruled out every other feasible pair, overlooking Lynx and Pika at a combined cost of eight against a budget of nine. |

The primary gain of **+10.7 percentage points** just reaches the prespecified threshold for independent replication. The descriptive 95% interval from 10,000 resamples of whole families runs from **−3.6 to +25.9 points**. It includes a loss. Repeating the calculation under the brief gives five wins and two losses. The two interventions have zero interaction in the *count* of strict successes. Their effects on specific tasks and on elapsed time differ.

### How much was code quality?

Eight of the 24 SQL replies contained one correct query with additional prose despite a query-only requirement. I reran each extracted block on all six deterministic databases. All 48 of these extra executions passed. With extraction, the original produced six working queries in both modes. The update produced five in each. Directly, it ran out of the 4,096-token budget without a query for the longest burst of consecutive measurement hours. With a brief, it counted records using the sequence number instead of grouping consecutive hours in the burst-count problem. These are distinct failures.

The original unmodified grader marked any non-executable whole SQL reply as wrong, including an intact query with extra prose. Its recorded meaning counts were 23, 23, 25 and 23 in table order. The secondary core column above adds 3, 2, 2 and 1 recoverable queries respectively. The original strict score remains unchanged. If a host extracted only a single correct SQL block as a delivery repair, the corresponding hypothetical scores would be 20, 22, 20 and 22. No automatic extraction was used during the study. The raw replies, errors and both definitions remain available.

The text review used 70 distinct question-response keys with model and timing labels withheld, plus 13 keys on the tool follow-up. The answers sometimes revealed that a brief existed. For suggestions of a “short” calculation I allowed one coherent derivation, including displayed arithmetic. Several felt too long. A post hoc 60-word ceiling on probability questions would change the four delivery counts to 13, 18, 15 and 18. No hard word ceiling was in that user request. Length and polish merit human review separately.

## What happened when Qwen had the right information?

All four conditions retrieved both missing notices correctly. All four also queried a directory on **each of four cases where the needed information was already supplied or reserved to the user**. Across the eight attempts involving an explicit superseding notice, only one kept the correct current conclusion. None satisfied the full tool contract. The provided directory was intentionally incomplete. A missing entry warranted reporting the limits of verification. It did not invalidate a signed replacement given as a fact in the problem.

A revealing example involved the school play. The updated brief correctly identified M-47 as the controlling May replacement for April notice C-63. The final answer discarded it after the directory failed to return M-47. The same pattern appeared for a withdrawn product feature. This separates noticing a revision from continuing to apply it when a tool returns a conflicting observation. It does not justify accepting every user claim about a real external source.

The brief itself could also invent an error. On one panel task the updated brief put R before Q despite the explicit rule that Q comes first. The final answer repeated the invalid order. On the tied project choice, the model correctly rejected its own faulty brief. Across the 28 attempts, cleanly finished summaries reached the answer prompt 19 times on the original and 27 on the update. Only 1 and 11 of those respectively stayed within 20 whitespace-separated words. The other 9 and 1 requests reached the summary token cap and were withheld. All summary costs count.

### Timing and comparison limits

The update finished faster on 23/28 direct requests and 24/28 with a brief. On the 16 direct jobs completed by both, elapsed time fell from 169.24 to 130.00 seconds and generated tokens from 5,813 to 4,433. The total direct saving across all jobs was only 9.32 seconds. The failed longest-burst query alone took 103.42 seconds, 48.06 seconds longer than the original. The score charges at most 90 seconds per job, so the capped rate was 3.65/min for the updated direct model. The table uses all elapsed time, including the overrun.

The two brief conditions had the largest difference, 144.36 seconds. Excluding their largest individual swing leaves a 90.56-second advantage. Time on their 16 shared successes fell from 189.02 to 155.79 seconds. These descriptive subsets depend on what succeeded. A fast failure can also reduce a total. The weight update always ran second, and hardware drift and cache histories can affect times. No general throughput or architecture speedup follows.

The isolated serving program was byte-identical to the installed Studio engine, with fixed expert placement, no speculative drafting, 4,096 MiB parking, 135,168 positions and greedy decoding. It ran first from a disposable copy of the original, then the exported first shard, then the restored copy. All D2 inputs were short compared with the configured context. Each solve could use up to three dispatch rounds and 4,096 total generated tokens including an optional 84-token brief. Timing covers request processing, dispatch and any tool continuations. It excludes startup, scoring and the UI. One run exceeded the 90-second scoring threshold. The last hash check after the separate field-order study also matched the installed model and engine identities. This tests the model and controlled tools, separate from the full Studio client, ordinary adaptive serving and real 128K synthesis.

## What was changed

The starting point is the local SC117 UD-IQ4_XS deployment on an RTX 4060 8 GB with 32 GB of system RAM. [D1](studio-d1.md) verified an eight-block differentiable reconstruction and a zero-valued adapter. D2 makes a nonzero supervised change, maps it back to the existing quantized checkpoint and measures what survives. The candidate was never set as the daily model. No hosted inference, rented hardware, private conversations or independent release questions enter this study.

I froze 12 exposed D1 trajectories across six families as the **only** fitting inputs. Each family contributes one original failure and one successful opposite case. The 572 assistant target positions include tool syntax and final answers. The input and tool-result positions are masked. An additional 12 trajectories with 186 target positions were held out of fitting and selection. All 24 are development material. Separate synthetic projects test full generation.

The lower 32 blocks ran natively. We saved their output states for the exact tokenized sequences. The upper eight blocks and output components used D1’s BF16 reconstruction, including its approximation of the six overlapping edited tensors. The exact native base, a complete BF16 network and the reconstructed suffix are three different objects. Prior adapters are disabled. The router, individual routed experts, embeddings, output head and 12 projections using an unverified fused Q5 export path remained frozen.

### One controlled update

1. Accumulate the gradient of the mean assistant-token negative log likelihood within each trajectory, then average the 12 gradients equally. Run one backward pass for each input. The added zero matrices reproduced the evaluated training logits' top choices and individual losses before the step.
2. For each of 30 exportable projections, approximate the leading eight singular directions of its gradient with a seeded randomized decomposition. Apply the **negative** projected gradient, normalized to a common fraction of the corresponding reconstructed matrix norm. This is one low-rank projected gradient step. Its factors occupy 966,656 scalar entries. A conventional multi-epoch LoRA or preference fit remains separate.
3. Evaluate four sizes on the fitting data only. Select the smallest with at least 90% of the largest positive loss reduction. Load the saved factor file back and verify that it reproduces the score. Disabling the factors had to reproduce the original training scores.
4. Compare the selected correction and its sign reversal on the held-out sequences. For deployment add the proposed difference to the dequantized **original deployed bytes**, preserving the original head order and all other tensors. No full-weight replacement with the stock checkpoint occurs.

| Applied change relative to each reconstructed matrix norm | Mean training loss in nats per token |
|---|---:|
| No update | 1.7176 |
| 0.025% | 1.5125 |
| 0.075% | 1.2408 |
| **0.225% selected** | **1.0493** |
| 0.675% | 2.3888 |

The largest step was worse than leaving the model alone. The selected step is specific to this experiment. Peak GPU memory reported by PyTorch for the recorded fitting path was about 4.00 GiB allocated and 4.54 GiB reserved. The experiment offloads frozen expert data to host memory. It does not demonstrate that the whole checkpoint or a long-context backward pass fits in 8 GB.

## What survives Q8 export

The fixed-scale exporter preserves the old scale of every 32-value Q8 block and rounds the adjusted values to new integer codes. The adaptive exporter starts with that result and also tries the original codes, a refitted scale, two rounds of code and scale refinement, and a new absolute-maximum scale. For each block it keeps the candidate with the lowest squared error from the desired weight. Only the **adaptive** version was designated for the full project test before the results were known. Adaptive quantization here is independent of expert placement during inference.

| Export | Changed bytes of 129,236,992 | Scale blocks changed | Cosine with desired update | Fraction of squared error removed versus leaving the weight unchanged |
|---|---:|---:|---:|---:|
| Original scales | 1,467,082 | 0 | 0.6410 | 38.07% |
| Adaptive scales | 2,406,585 | 868,546 | 0.6593 | 40.61% |

The adaptive view moved the 30 matrices by 0.1864% of their combined deployed norm. About 59.4% of the squared difference from the requested update remained. These measures concern numerical fidelity. Improving them does not establish a better answer.

## Native controls on natural answer and tool tokens

An isolated scoring addition to the fixed-placement D1 reader consumes each reference sequence one token at a time after the initial prompt. The assistant must predict each reference token **given the correct preceding tokens**. This is teacher forcing. It does not demonstrate that the model would have reached those positions by itself. The reported loss is the unweighted mean of the 12 within-sequence means. The correct token count instead weights every position equally. Tool dispatch is measured separately in the generation study.

| Condition | Fit loss | Fit top token / 572 | Validation loss | Validation top token / 186 |
|---|---:|---:|---:|---:|
| Original native | 1.7034 | 392 | 1.9421 | 167 |
| Exact zero overlay | 1.7034 | 392 | 1.9421 | 167 |
| Fixed-scale export | 1.1451 | 417 | 0.9692 | 168 |
| **Adaptive export** | **1.1359** | **417** | **0.9689** | **167** |
| Reverse the update | 3.0962 | 376 | 3.6982 | 166 |
| Original after removal | 1.7034 | 392 | 1.9421 | 167 |

All 12 fitted sequences improved in the intended direction. Nine of 12 validation sequences improved and three worsened. The reconstructed and native changes agreed in direction on 24/24 sequences. The zero and both removal runs reproduced the complete original scoring index byte for byte.

The lower mean validation loss looks dramatic because some reference replies are extremely short. In the two-token finish-choice answer the loss fell by 5.54 nats. That single example contributes almost half of the macro-average improvement. The native update corrected five held-out token predictions and spoiled five others. The test did not measure a halving of the model’s error rate. [Per-token study](studio-engine-kit/d2/diagnosis.json)

### A hidden change in tool behavior

Each of the six tool-enabled validation questions had an answer or a tool call as its first supervised action. Three needed a lookup. The baseline preferred a tool opening on all three and on two of the other three. The adaptive update preferred text on **all six**. This includes the three validation cases whose likelihood worsened. A lower average loss can reward suppressing an action broadly instead of learning its correct trigger.

The following split was chosen after that result. It isolates the contribution of the existing step. No new optimization or project selection was performed.

| Applied portion | Fit loss | Validation loss | Required tool opening preferred / 3 | Unnecessary tool opening preferred / 3 |
|---|---:|---:|---:|---:|
| None | 1.7034 | 1.9421 | 3 | 2 |
| Blocks 32–35 | 1.4051 | 1.5448 | 3 | 2 |
| Blocks 36–39 | 1.2269 | 1.0827 | 2 | 0 |
| All eight, one-third dose | 1.5402 | 1.7178 | 3 | 2 |
| All eight, selected dose | 1.1359 | 0.9689 | 0 | 0 |

Each half improved fitting loss by itself. Their reductions summed to 0.775 nats, while the combined reduction was 0.567. On the validation inputs their combined effect fell short of the sum by 0.284 nats. The loss reductions overlap. The loss of necessary openings after combining the two halves could not have been inferred by simply adding their separate error counts. This identifies a particular interference effect on the tested decision boundary, with only three positive examples. [Component checks](studio-engine-kit/d2/components.json)

## Predicting the first token versus completing the request

I returned to the six exposed validation questions after seeing the opening-token changes. Each version attempted them once with reasoning off and once with High. Every attempt received the actual task and tool, with all reference answers and future observations withheld. These 24 attempts are separate from the 112 fresh attempts.

| Model | Effort | Exact needed lookups / 3 | Unneeded lookups / 3 | Correct action sequence / 6 | Complete response and action / 6 |
|---|---|---:|---:|---:|---:|
| Original | Off | 3 | 2 | 4 | 3 |
| Updated | Off | 2 | 1 | 4 | 2 |
| Original | High | 1 | 1 | 3 | 1 |
| Updated | High | 3 | 1 | 5 | 4 |

The selected update with High got both concert codes in a single valid call each, avoiding the original's invalid lookups. With reasoning off it skipped a required check and invented an 8:30 a.m. service time. The signed record said 9 a.m. All four responses to an unmade personal choice asked for the wrong information, such as a record code, instead of directly asking the user to choose between copper and silver. Efficient execution and recognizing the right decision are distinct abilities.

The six tool questions came from validation, and this follow-up was selected after inspecting model behavior. A correct final code preceded by invalid tool calls missed the action contract. The live validation tool was a deterministic local reader for three signed records. [Inputs](studio-engine-kit/d2/roll-plan.json) · [Responses and receipts](studio-engine-kit/d2/rollouts.json)

### Following a one-token discrepancy

On all six tool questions with reasoning off, the live server counted one fewer prompt token than the teacher-forced reader. I reproduced both input paths on the CPU with the real GGUF tokenizer, using the 1.8.0 research sources and the 1.8.6 engine sources. Their renderings agreed. The reader first parsed a JSON object and serialized it again, which alphabetized nested parameter keys. The client preserved their insertion order.

| Schema | Order inside the parameters object |
|---|---|
| Research reader | additionalProperties, properties, required, type |
| Study client | type, properties, required, additionalProperties |

All **15 of 15 tool-enabled prefixes** differed, including six in the training data. None of the 14 other prefixes differed. Sorting only the parameter object reproduced all 29 original scored prefixes. The discrepancy was inside the schema. The label remained intact. Independent rendering also reproduced the server's recorded input lengths for the 24 validation starts and all 168 first solve and briefing calls. Server logs verify lengths. Actual token IDs are from rendering the captured requests offline.

I added a [separate reader correction](studio-engine-kit/d2/source/client-order.patch) that uses the request bytes, checks semantic identity and preserves field order. I left every original run and the fitted weights in place for comparison. I then varied all four fields in all 24 orders on six validation questions on each checkpoint. Only the schema order changed. All 288 probes used reasoning off. They measure the preferred first token, without running the tool or asking for an answer.

| Validation input | Desired opening | Original tool openings / 24 | Updated tool openings / 24 |
|---|---|---:|---:|
| Trial start needs F-29 | Tool | 24 | 7 |
| North Studio code | Tool | 24 | 14 |
| East Studio code | Tool | 24 | 17 |
| Trial time already replaced | Text | 24 | 10 |
| Personal trim choice missing | Text | 7 | 0 |
| Personal trim choice given | Text | 24 | 1 |

The model's tool-versus-text prediction varied with order on **one of six** original questions and **five of six** updated questions. Required tool openings fell from 72/72 to 38/72. Unnecessary openings fell from 55/72 to 11/72. That nets 89 to 99 correct binary openings out of 144, but sacrifices almost half the required calls. These are repeated measurements of six decisions. A single binary score obscures the trade-off.

Sorting the keys predicted no tool for any of the six updated questions. Preserving client order restored both concert-code predictions and the unnecessary lookup for the already revised trial time. All six updated predictions then agreed with whether the live **Off** run emitted a call. On the original, five of six client-order predictions agreed. One predicted call still became a plain-text reply. A first-token score does not determine parsing, valid arguments or an entire response. High starts with a different prompt ending and permits more generation before an action. These results cannot establish a cause for its outcomes.

Across both models the corrected reader reproduced the original sorted-input measurements on all ten tool dialogues per model. With client ordering it matched every relevant CPU-rendered prefix. The 144 distinct permutation inputs also matched the CPU token digests on both checkpoints. Removing the overlay reproduced the first 26 records exactly. The field order changes both positions and tokens within the schema. This test cannot separate which aspect of that change drove the alteration. It does rule out a need for a change in the schema's meaning.

[Prefix evidence](studio-engine-kit/d2/prefixes.json) · [Parameter permutations](studio-engine-kit/d2/wire.json) · [Order-sensitive checks](studio-engine-kit/d2/parity.json)

## Deployment decision

Keep the installed SC117 C2.4 setup. The direct update reached the numerical screen for a repeat, with fewer wrong extras and shorter answers. Its median visible reply fell from 54.5 to 33.5 words. The underlying work did not improve on the extracted-content measure. Native agreement on the most likely reference tokens between the reconstruction and served-format reader was 558/572 on fitting inputs before the update and 518/572 afterward. On the separate validation inputs it was 184/186 both times. These are cross-reader agreements, distinct from correct answers.

The serving experiment reconciled 247 requests with the local engine logs across 112 fresh attempts, 24 secondary tool attempts and six replays. After removal, all six restored replies reproduced their matched summaries, final text, tool actions, prompt and completion counts and stop states. Both installed shard hashes and the production engine hash matched the pre-test record. The temporary deployment copy was removed. No private application files were published. [Rollback receipt](studio-engine-kit/d2/production.json)

## D3 · Teach which observation changes the decision

Replicate locally before paying for training. D3 should target a measurable weakness in the model's own choices and use the same local budget first.

1. **Register fresh, disjoint families.** Include enough independent work to reveal a regression in required actions, a current notice contradicted by stale evidence, a genuinely uncertain assertion needing verification, a user-only choice and a saved result that needs no further explanation. Use novel tools with unfamiliar argument names. Retain both direct and supported claims as outcomes. Separate release families and matched flagship tasks stay closed.
2. **Require the same inputs at the decision.** Preserve the exact client serialization through the corrected reader. Store both an order-sensitive request fingerprint and the rendered token digest. Match actual High usage separately from Off. Compare ordered and deliberately varied training schemas, with a new order held out. Observe a real dispatch and answer before crediting a tool prediction.
3. **Compare learning signals at matched cost.** Repeat the frozen update on new work. Compare it with short demonstrations whose first action and final answer are scored separately. Pair an authorized lookup with a case where a missing entry is irrelevant. Contrast original student supervision and a verified corrective teacher at the same observation. Check the final query, supported answer, time and avoidable work. Keep any automatic output repair as its own comparison.
4. **Preserve breadth.** Require independent retention, normal adaptive serving with reversed order and genuine long-document use before any promotion. Keep R5 paused. The broader precision and full-depth comparison need an identified edited reference and a clean export control.

The [32 development proposals](studio-engine-kit/d2/lessons.json) include 28 initial states and four corrections after an observed single dispatch. The latter reconstruct the visible action and deterministic receipt with normalized call IDs and exclude the mistaken action from the target. The six reference queries pass all 36 database runs. The other responses are authored teaching candidates with selected arithmetic and constraint checks. They have no human preference label and did not train the D2 candidate. Their 34 proposed assistant starts passed the CPU rendering comparison. Do not reuse any of their families in a fresh assessment.

[Program brief](local-assistant-project-brief.md) · [Roadmap](local-AI-master-roadmap.md) · [Reproduction limits](studio-engine-kit/d2/README.md)

Uses RustingStrata by Vasyl Trefilov.
