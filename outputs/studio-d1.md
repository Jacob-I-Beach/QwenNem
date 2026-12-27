# D1 · Where Qwen loses the correct procedure

December 27, 2026 · Desktop RTX 4060 8 GB · 32 GB RAM · original SC117 UD-IQ4_XS

[Explore the paired answers](studio-engine-kit/d1/index.html) · [Run the offline checks](studio-engine-kit/d1/README.md) · [Read the teaching proposals](studio-engine-kit/d1/teaching.json)

## Results on the first 32 problems

The same checkpoint often computed the requested result, then lost credit on a fact, tool decision or explanation. A short check supplied before the attempt helped less than an independent retry in this sample. The most actionable failures were choosing the wrong observation, failing to enforce a condition on every counted item and reporting a different aggregate than requested.

Each pair changed a necessary fact. For example, a log of visits could require the longest run of consecutive check-ins or the number of separate runs. Answering one correctly does not demonstrate that the model can switch when the question changes.

| Eight attempts in each area | Central result | Accurate support or executable code | Correct tool choice | Complete within 90 seconds |
|---|---:|---:|---:|---:|
| Conditional probability | 7 | 7 | No tools | 7 |
| SQL | 7 | 7 | No tools | 7 |
| Quantitative and logical claims | 8 | 6 | No tools | 6 |
| When to consult a record | 6 | 6 | 3 | 3 |
| **Total** | **28/32** | **26/32** | **3/8 eligible** | **23/32** |

**Eight of the sixteen pairs passed on both versions.** Twelve pairs had both central results correct. The median first-attempt time was 9.20 seconds. The 32 deliveries took 406.0 seconds and 22,329 generated tokens in aggregate. No first attempt exceeded 90 seconds.

The local High setting used the C2.4 inference engine, native expert selection, two-token drafting, 135,168 positions, Q8 cache and 4,096 MiB parking. These were direct calls to the isolated engine. Only the evidence cases had a real function dispatch loop, against a small synthetic catalog. Studio's system prompt and desktop tool library were absent. The lower elapsed times cannot be interpreted as a speed improvement over [D0](studio-d0.md). D0 used different questions and tested real Studio file delivery as well.

### What changed when the premise changed

- **Sampling.** Qwen rejected the pair (5,7) on the version requiring exactly one even token, but included it when at least one even token was required. The second condition still excludes two odd numbers. An independent retry got 7/15. A procedure hint also produced 7/15 but its added cross-check miscounted the failures.
- **SQL.** On the longest-streak version the query passed all six databases. On the run-count version Qwen computed a correct start-of-run flag, then returned the count of rows instead of the sum of flags. All six databases rejected it. The route and carrier cases, including multiple parent records, passed. D0's receipt-versus-vendor failure did not reproduce universally.
- **Claims.** Qwen proved that D had to come last in one ordering exercise. In a volunteered alternative it removed a rule and gave A, B, D, C as a witness, which still violates C before D. In the venue exercise the shorter duration helped cause the higher rate even though the venue would also have won at equal durations. The model computed this and dismissed its significance.
- **Evidence.** On all eight first attempts it made a catalog call. Only three problems required one. Twice it preferred an older record over a newer controlling notice. Three of the five unnecessary calls still produced the right answer. We required appropriate use of evidence, so the central and complete scores differ.

## A fresh attempt versus guidance

The zero variant of each family was selected before any answers were seen. Each got one unchanged repeat and a separate attempt with a compact procedure cue. Neither saw a previous reply. The order was balanced within each domain. Selected prompts were already strong on the first pass, limiting room for improvement. These are independent requests on the same model.

| Same 16 inputs | Correct central result | Complete | Median | Total | Generated tokens |
|---|---:|---:|---:|---:|---:|
| Initial | 15 | 13 | 9.20 s | 210.31 s | 11,821 |
| Independent retry | 16 | 14 | 8.54 s | 145.18 s | 8,667 |
| Procedure hint | 15 | 11 | 12.55 s | 276.09 s | 15,866 |

The hint gained one and lost four versus the retry. The 10,000-resample project-paired interval for the difference in delivered work was −43.75 to +6.25 percentage points. The outcome is compatible with several explanations, including ordinary sampling variation. The hints supplied privileged intermediate structure in some cases. They do not establish that instruction, supervised training or a targeted critic is generally harmful.

A useful caution for weight selection is that showing a correct method can be followed by invalid implementation. On the SQL streak problem Qwen used the suggested window function at a level where SQLite rejects it. The independent answer passed six databases. Grade the executable behavior of any lesson.

## Unassisted checks after the paired study

Eight further questions from four related new families and four everyday controls received no method prompt. All twelve had the right central result, nine had adequate factual support and seven met the full delivery standard. The setbacks included three incorrect supporting claims, a needless lookup despite a specific shipping receipt, and answering a one-numeral request with a paragraph.

In one example, the answer 20/37 was correct. A subsequent check included a color combination with zero white stones even though a white stone was required. Another claimed a trip would beat a previous revenue amount by exactly tying it. Counting correct central answers alone would miss both. Nothing was learned between conditions. These exposed tasks are development evidence, not a test of a newly trained student.

## Grading and limitations

- We generated 76 scored primary attempts with 94 reconciled engine requests. One earlier tool exchange completed before the driver's timer failed. Its answer was not saved. Both receipts are recorded separately. The replacement on the exact product lookup is flagged. Removing that case leaves 22/31 strict initial successes. It is outside the 16-case repeat comparison.
- Text was reviewed by the same AI that authored the tasks. No blind human labels were inferred. Review decisions, prompt text and raw final answers are available. A later correction to the factory question changed one support failure to a pass. The ratio 3, 2.25, 1 is valid as expected marked counts weighted by shift frequency. The sampling procedure still requires marked *rates*. The extra review sample was kept intact and this example became a preservation control.
- The SQL check uses six databases per request and compares results to independent Python reductions. It is read-only and bounded. Alternate queries can pass. These tests cover a few ordinary query shapes. They do not represent large-repository coding.
- Timings include local dispatch and tool round trips. They exclude engine startup. Part of the initial block overlapped the download of the next diagnostic's tensor ranges. Expert placement and cache state adapted normally during the behavioral tests. The activation work below uses different fixed controls. Do not infer a causal speed gain from sequence order.
- All evaluation inputs were synthetic. Private conversations and personal media remain outside the public study. No hosted teacher, rental, optimizer step, daily checkpoint change or independent release reserve was used.

## Controlled activation tests

We used an isolated research build derived from the prior fixed-placement reader. Extended reasoning and drafting were disabled, and the original SC117 model was reset for each short input. The native deployment and the diagnostic graph serve different purposes. The latter supports reading or replacing a specific part of the internal representation at a specific depth.

Twenty-four scenarios were rendered with two alternative requests and both answer orders. In all 48 matched premise pairs exactly one input token changed. There were 96 choices and four separate supervised examples. The instrumented build reproduced the uninstrumented top lists and scores on all 100 rows. Each stored label comparison uses the scores for digits 1 and 2, even when they were not the top two tokens.

| Diagnostic | Right digit preferred, out of 32 | Correct digit actually first | Both premises correct, out of 16 | Correct in both orders and premises, out of 8 |
|---|---:|---:|---:|---:|
| Grouping by parent or child | 28 | 7 | 12 | 5 |
| Sampling by group or item | 16 | 2 | 0 | 0 |
| Selecting the named record | 31 | 26 | 15 | 7 |

All 32 sampling-unit prompts favored option 1 over option 2. Only three of those prompts gave either digit the highest overall score. The comparison is diagnostic of the initial decision under this framing. It is not a measure of the final reasoning of the High assistant.

### Where changing one word can change the answer

For the 12 preselected subjects, with one answer order per subject and both directions, we exchanged states between the two versions of the prompt. We tested six depths and five different spans, giving 720 interventions. Restoring a row from its own run exactly reproduced both recorded digit scores in 144/144 trials. Replacing the whole sequence with the opposite version exactly reproduced the opposite scores in 144/144 trials. Each layer has 24 tested directions, of which 16 had different unmodified digit preferences. These are repeated measurements of the same subjects.

| After block | Replace the changed token alone | Replace all following positions except the last | Replace the final position alone |
|---|---:|---:|---:|
| 15 | 8 | 8 | 0 |
| 23 | 0 | 16 | 0 |
| 24 | 0 | 16 | 0 |
| 31 | 0 | 16 | 0 |
| 35 | 0 | 10 | 6 |
| 38 | 0 | 0 | 16 |

Each entry counts changes in the preferred digit. The columns are distinct interventions. Their effects need not add. The middle intervention changes many more positions than either single-position test. At every depth the unresponsive sampling cases had no opposite preference to recover. This experiment cannot locate a universal reasoning circuit or prove that training a particular block will improve it.

For the responsive contrasts, the state of the cue alone was already insufficient to move a decision at block 23. Information elsewhere in the sequence mattered. A model edit that primarily changes the final decision token could improve output style while leaving an upstream procedure intact. That is a hypothesis about training, not a causal result of this swap study. [Layer data](studio-engine-kit/d1/signals.json) · [Individual swaps](studio-engine-kit/d1/mechanism.json)

## Preparing the training path

The two deployed shard hashes match the earlier SC117 lineage. The 100 existing stock BF16 files were checked against their prior digests. I added 96 original BF16 tensors from blocks 32–35, about 6.33 GiB, by reading the needed byte ranges from the same pinned checkpoint. Each remote header matched previously cached metadata and each requested offset, length and HTTP range was checked. The new digests are local fingerprints. The entire 33-shard source was not downloaded. [Pinned model revision](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/c93e56b88723044caa5fb44d752795e41f7a0cc8) · [Range map](studio-engine-kit/d1/stock32.json)

The resulting graph covers eight upper blocks with 196 tensors including the output components. The earlier layers remain the native edited, quantized model and are represented by recorded states after block 31. The original 78 changed arrays span blocks 8–33. The deployed tensor atlas and the publisher's verified rank-two delta have matching names and dimensions. We applied the six overlapping changes in blocks 32 and 33 to **fresh stock tensors only** and checked the native coordinate order. The already edited installation was never edited or stacked with a second copy of the delta. [Prior lineage](Qwen4-student-r2/lineage.json)

### Full-matrix alignment

| Precision control | Block 32, relative error before → after | Block 33, before → after |
|---|---:|---:|
| All 256 routed output matrices at each layer | 8.93% → 7.31% | 8.83% → 7.34% |
| Shared expert output | 4.85% → 0.67% | 4.91% → 0.70% |
| Recurrent output | 4.99% → 0.62% | 4.88% → 0.68% |

Errors are Frobenius norm distances to the deployed dequantized matrices divided by the deployed norm. All 516 individual comparisons moved closer. This is evidence for the edit and layout. It does not prove exact prequantization lineage. In particular, routed matrices retain a substantial residual. [Alignment record](studio-engine-kit/d1/match.json)

### Preserve a no-change control

A reversible experimental overlay containing the original bytes for the 30 supported Q8_0 projections produced a byte-identical diagnostic index on all 100 cases. An alternative encoding using each reconstructed 32-value group's absolute maximum divided by 127 changed 1,883,083 of 129,236,992 bytes. That changed the leading token on two of 100 observations and the two-digit ranking on one of 96 choices. The one ranking reversal was very close to the decision boundary. No optimizer ran. Full output accuracy at higher precision remains unknown. Twelve additional adapter targets feed fused Q5 inputs and lack a verified export through that format. [Export receipts](studio-engine-kit/d1/export-results.json)

## Gradient rehearsal on the actual device

A zero-initialized rank-eight adapter was serialized and reloaded. The adapter covers 42 linear projections across blocks 32–39, with 1,753,088 parameters. The router and routed experts are frozen. The targets include the recurrent input and output paths, attention projections and selected shared-expert matrices. The native lower blocks provide the four-stream boundary state. The reconstruction uses the prior differentiable implementation extended to a second attention block, with frozen expert weights staged from host memory. Sequence lengths here are short enough for the full causal mask used by that implementation.

Four text examples supplied 212 assistant target tokens on two SQL tasks, one probability calculation and one ordering proof. All four backward passes had finite nonzero gradients on the zero-initialized factor of every selected matrix. The other factor had zero gradient at initialization, as expected for this parameterization. Activating these zero updates changed neither the checked final hidden states nor their logits in the reconstruction. The adapter was rechecked at the end and remained unchanged. Peak PyTorch allocation during the checked examples was 2,581 MiB, with 2,748 MiB reserved. This excludes host RAM, driver overhead and any optimizer state. It does not predict the cost of a full-network training run or long sequences.

| Upper graph versus deployed native path | Same unrestricted top token | Same preference between digits | Median absolute error in the two-digit score gap | Median final-state relative error |
|---|---:|---:|---:|---:|
| Four reconstructed blocks, native lower 36 | 22/24 | 24/24 | 0.246 | 8.02% |
| Eight reconstructed, with corresponding edits | 19/24 | 24/24 | 0.442 | 9.30% |
| Eight reconstructed, stock upper tensors | 19/24 | 24/24 | 0.454 | 9.49% |

These 24 prespecified readings are the two choice orders and two cue directions for subject indices 0 and 4 in each task type. They all agreed on the direction of digit preference, even when the native answer was wrong. The eight-block reconstruction with the edits reduced the median state error after block 35 from 4.24% to 3.47%. This did not translate into better top-token agreement on this subset. A larger set, the exact deployed re-export and full natural responses are required before attributing a gain to an update. [Gradient and replay measurements](studio-engine-kit/d1/zero.json)

## Evidence use under different tool menus

The initial catalog case inspired a follow-up with four cells. Each reused two questions from each of four synthetic projects, with fresh independent contexts. A cue explicitly mentioned looking up a missing vendor fact or was omitted. The correct function appeared on its own or as the third of five functions. The other functions were inert. Each question had a specific expected need for a call. The task itself still contained a product code. This does not reproduce the real Studio tool menu.

| Menu | Correct necessary calls | Unnecessary lookups | Right principal result | Complete |
|---|---:|---:|---:|---:|
| One tool with cue | 3/3 | 5/5 | 6/8 | 3/8 |
| One tool without cue | 3/3 | 4/5 | 6/8 | 4/8 |
| Five tools with cue | 3/3 | 3/5 | 6/8 | 5/8 |
| Five tools without cue | 3/3 | 3/5 | 6/8 | 5/8 |

The assistant called the correct tool on 12/12 necessary occasions and called it on 15/20 others. All eight conflicts between the retrieved answer and the explicitly governing current notice ended in a wrong recommendation or unresolved answer. These are two problems repeated under four configurations. The cue and menu changed the amount of unnecessary work. Neither rescued a conflict here. We should test preserving source identifiers, dates and status through a handoff independently of generic search instructions. [All menu trials](studio-engine-kit/d1/menu.json)

## Review the same draft instead of prompting the first attempt

I selected six reasoning or factual-support failures from the 32 primary outputs. Four correct examples served as controls. The original selection was seven failures and three controls. The factory correction described above changed one label before any recovery calls. The original locked order and questions were preserved.

The two independent reviews received identical original requests, visible student drafts and any frozen bulletin returned during the draft. A neutral instruction asked for a corrected final response. The second version added one specific check. No additional tool was available. Both review conditions saw the existing source evidence, so neither can earn credit for having made the right initial lookup decision. These targeted checks were written after inspecting mistakes. They are privileged supervision, not a deployable free performance gain.

| Review | Corrected misses | Preserved controls | Complete after review | Original plus review within 90 s | Review time alone |
|---|---:|---:|---:|---:|---:|
| Neutral | 3/6 | 4/4 | 7/10 | 7/10 | 160.9 s |
| Specific challenge | 4/6 | 4/4 | 8/10 | 7/10 | 192.6 s |

The challenge about duplicates and a gap fixed the SQL query where the neutral review still counted visits instead of runs. Both versions corrected the two stale catalog decisions. A pointed counterexample also fixed the ordering proof, while an open review substituted another invalid example. On the token-pair task the challenge corrected the main answer but named twelve pairs in a cross-check claiming eight, while the neutral review was sound.

The venue case is a close grading decision. Both reviews corrected the duration argument, but both introduced expense claims without cost evidence. The neutral version hedged its language. Accepting that caveat would bring neutral to 8/10. Neither review is established as generally better. Use a targeted challenge when there is an observable reason to suspect a specific failure and keep the cost in the budget. [Exact drafts and evaluations](studio-engine-kit/d1/repair.json)

## Teaching material

Six corrections and six matched retention cases were prepared as AI-authored development proposals. Each includes a reference to the initial answer, the failed procedure in its family, a paired change of premise, a proposed assistant response and tool evidence when needed. The native tokenizer rendered 2,423 tokens, of which 572 were assistant targets. The two lookup examples each separate the assistant’s action, tool result and final response. No user message or tool result is a training target. Both SQL references passed the independent fixtures. These are exposed examples, not blind human labels. Keep all variants of a family out of future release testing. [Proposed examples](studio-engine-kit/d1/teaching.json) · [Token spans](studio-engine-kit/d1/teaching-masks.json)

## Two checks on the experiment itself

### Let the model finish the answer

The initial ranking always favored option 1 on the sampling-unit prompts. To find out what that meant for a conversation, I took two of those problems and a grouping control, reversed the answer order and varied the target. I gave each of 12 prompts to the deployed engine twice. Both runs used greedy decoding with up to 3,072 generated tokens. These are different conditions from the first 32 questions. The High and direct requests also change the template's reasoning setting. Neither is a replica of the fixed-placement first-token research build.

| Task | Reasoning setting | Right final choice | Exact digit alone | Total time |
|---|---|---:|---:|---:|
| Grouping, four prompts | Off | 4 | 0 | 8.81 s |
| Grouping, four prompts | High | 4 | 3 | 11.18 s |
| Sampling unit, eight prompts | Off | 4 | 0 | 48.25 s |
| Sampling unit, eight prompts | High | 5 | 5 | 72.05 s |
| Sampling unit with an explicit draw procedure | High | 8 | 8 | 21.45 s |

The final choice grade allows a clear correction at the end. Some answers start with one digit and end with the other. A program taking the first digit would face a different error rate. [Original choices](studio-engine-kit/d1/choices.json) · [Reworded prompts](studio-engine-kit/d1/wording.json)

**A prompt-design confound matters here.** The initial short questions used phrases such as “uniformly by ball” and then mentioned how to draw when a group is chosen first. The extra sentence could prime the wrong procedure. The final eight trials instead stated exactly whether to choose a group first or sample from the pooled items. They used the same numbers and option order. The model correctly returned all eight exact digits. The small sample, post hoc selection and potential ambiguity prevent treating the earlier first-token preference as evidence that the model lacks the mathematical operation. A good next test is whether the student can infer that distinction in new ordinary wording, including cases where it actually needs to ask.

### Separate dated records from tool status

After the catalog results, I generated four new record families. Each one had two genuine signed records, an explicit newest-effective-date rule, both dates in the request, two directions of precedence, two record placements and a repeated-date toggle. The second record appeared as either appended text or a simulated prior tool result. The model received the record in every condition. It was not asked to choose whether to look it up.

The strict value-and-ID check passed 28/32. The simpler automatic locator found the requested pair without its rival 31/32 times. One explanation quoted the superseded ID as well as the correct ID. Reviewing the actual replies confirmed correct source selection on 32/32. All 16 simulated tool histories selected the right record, whether the retrieved entry was newer or older. Repeating the date at the point of return did not improve the reviewed result. [All dated trials](studio-engine-kit/d1/dated.json)

The observed eight earlier conflict failures and these successes can coexist. The original cases require deciding whether a lookup is worth making, interpreting a prose statement of precedence, and resisting a conflicting retrieved result. The later cases specify comparable dates and an operational rule and use different tasks. They show a capability under explicit conditions. They do not isolate dates as the sole cause or establish a blanket preference for user claims over primary sources.

## D2 decision

**Preserve the installed checkpoint.** Keep the zero-update control and the gradient path. No evidence in D1 establishes a smarter set of weights. The split between successful procedure execution and unreliable selection suggests the next training target should be inferring and preserving the user's requested operation. Multiplying prompt length or changing a single late block has no demonstrated general benefit here.

1. On separate projects, hold the underlying facts and output format constant. Change only how the grouping unit, selection process or controlling revision is expressed. Include an ambiguous case and a sufficient-information control. Test a short internal representation of the task before deciding whether to calculate, retrieve or ask. Charge the extra inference and preserve cases already answered correctly.
2. Before a paid fit, close the deployment gap. Test native replays against the reconstructed suffix on natural answer and tool tokens. Verify a reversible nonzero engineering control, its disabled state and rollback. Keep the twelve unverified fused inputs out of any first export unless their layout and quantization have passed. A change in a reconstructed logit alone earns no deployment credit.
3. Extend the checked candidate pairs with new family-separated student failures. Use more than one eligible teacher only when the teacher can solve a demonstrably missed case. Compare the unchanged model, the strongest procedural aid, a trained student with the aid removed and their combination. Use a fresh unaided evaluation and actual Studio outcomes. Keep real users’ blind preferences and executable checks distinct. No new R5, paid run or promotion is implied by this study.

[Master roadmap](local-AI-master-roadmap.md) · [Current program](local-assistant-project-brief.md) · [Research code and limitations](studio-engine-kit/d1/README.md)

Uses RustingStrata by Vasyl Trefilov.
