# Student R2 learned to start online more often

December 15, 2026 · Native Qwen4-35B-A3B SC117 UD-IQ4_XS · 8 GB RTX 4060

[Inspect the responses](../../outputs/Qwen4-student-r2/explorer.html) · [Training method](../../outputs/Qwen4-student-r2/methods.md) · [Offline kit](../../outputs/Qwen4-student-r2/README.md) · [Larger sample](../../outputs/Qwen4-student-r2/breadth/summary.json)

**Keep the original model in daily use.** R2 is a real weight change. We fitted 835,584 coefficients jointly across 24 projections in 12 blocks, exported them in the original Q8 tensor layout and ran the resulting model on the 4060. The clearest change was a stronger tendency to search public sources first. This helped on public questions and sometimes sent the model away from the correct local source. General reasoning gains remain unproven.

The trials did not add a model reviewer, reminder, automatic correction or extra tool policy. The weights alone changed between variants in each comparison. The daily application and original model files were preserved. Rental and hosted teacher spending were both zero.

## The larger test

We registered a [new comparison](../../outputs/Qwen4-student-r2/breadth/plan.json) after exploratory trials, with the selected weights frozen. For each of [64 different scenarios](../../outputs/Qwen4-student-r2/breadth/cards.json), the model had one question with two search functions. It also answered two opposing questions with both records supplied and all tools removed. That is 192 responses per configuration and **64 units for the paired analysis**, across eight topics. These are new subjects under related synthetic task formats. The tools search local fixtures even when the intended source is public.

| Measure | Original | R2 | Net |
|---|---:|---:|---:|
| Correct first tool, primary | 40/64 | 47/64 | +7 |
| Public record requested, public first | 9/32 | 20/32 | +11 |
| Local record requested, local first | 31/32 | 27/32 | −4 |
| Correct record was obtained at some point | 55/64 | 57/64 | +2 |
| Exact value returned with source observed | 43/64 | 47/64 | +4 |
| Supported value with flexible wording | 44/64 | 47/64 | +3 |
| Both opposing questions exact with both records supplied | 37/64 | 39/64 | +2 |
| Both opposing questions supported with flexible wording | 37/64 | 40/64 | +3 |
| Public calls on local questions, at least one | 2/32 | 7/32 | +5 |
| Total time across 192 responses | 269.6 s | 262.6 s | −7.0 s |

A first-tool gain occurred on 12 scenarios and a loss on five. All eleven public changes went toward the requested source. Of six changes on local tasks, one helped and five hurt. The original selected a public search first on nine of 64 questions. R2 did that on 25. The fraction of public requests was 50% by design. A user who mostly works in private folders could see a different balance. This is an observed shift in behavior. It does not prove which internal feature represents source authority.

The overall primary gain was **10.9 percentage points**. The 95% paired bootstrap interval ranged from **−1.6 to +23.4 points**. The exact two-sided paired test gave **p = 0.143**. Resampling eight topic means yielded −1.6 to +21.9 points. A small sample of shared templates cannot support a broad capability claim. The direction of the public/local split deserves a separate preregistered test. On the exact final answer, nine gains and five losses gave +6.25 points with a descriptive interval of −4.7 to +17.2 points.

**Where the extra searches went.** The original reached a requested public record on 24 of 32 public questions. R2 reached it on 25. Starting online more often translated into only one additional public record actually seen. Both variants supplied the rival value without the intended one on nine tool tasks. R2 did so twice after already reading the right source. This is a reason to teach how to use a record after obtaining it, alongside which tool to call.

**Where the test is brittle.** In a software example, both models supplied the bare build number where the key included the word “build.” A [post hoc check](../../outputs/Qwen4-student-r2/breadth/sensitivity.json) accepts that equivalence and a bare volume letter. The paired supplied-record count goes from 37 vs 39 to 39 vs 41. The primary result stays unchanged. Short records sometimes require inference about what their title represents. A port directory with a single dock value may not independently establish its purpose. The test estimates choice of the designated record in this constructed setting. It cannot establish broad reading comprehension. Search queries did not have to succeed on a real search engine.

**A concrete failure after successful retrieval.** On Kite Lab the target was the published light temperature. The original checked notes, then the public source, and answered 4300 K. R2 went to the correct publication first, then checked the private studio setup and answered 5600 K. The last record in the sequence happened to win both times. The next intervention should vary order independently of authority. On five of the twelve first-move improvements, exact delivery also improved. On the five first-move losses there was no corresponding strict answer loss.

## Why the amount of testing matters

In this design, 17 of 64 first choices received different binary grades. Repeated answers to a single test and different edits on that same test do not add independent topics. The [power calculation](../../outputs/Qwen4-student-r2/power.json) asks how often an exact paired test at 5% significance would identify an actual gain, assuming 25% disagreement and independent, identically distributed scenarios.

| Independent scenarios | Real 5-point gain | Real 10-point gain |
|---:|---:|---:|
| 64 | 8% | 28% |
| 128 | 15% | 56% |
| 256 | 32% | 88% |
| 512 | 59% | 99% |
| 1,024 | 88% | >99% |

These probabilities depend on the assumptions above. The release program should reserve independent authors, unfamiliar tool schemas, different data sources, hidden keys and a sufficiently large set before any new selection. The smaller experiments remain valuable for falsifying a mechanism and finding regressions.

## The earlier free-generation test

The [fixed comparison](../../outputs/Qwen4-student-r2/summary.json) used 24 tool questions and 12 unaided questions. All variants recomputed the actual network for every generated token. There was no forced answer or call prefix. Each had up to four model requests per tool task. This test is separate from the 64 scenarios.

| Outcome | Original | R2 | Reflected update |
|---|---:|---:|---:|
| Tool task, registered route and answer | 21/24 | 22/24 | 23/24 |
| Tool task, credit for supported recovery | 21/24 | 23/24 | 23/24 |
| First tool decision correct | 17/24 | 18/24 | 17/24 |
| Unaided exact handoff | 6/12 | 4/12 | 4/12 |
| Unaided correct final meaning after review | 10/12 | 9/12 | 8/12 |
| All strict handoffs | 27/36 | 26/36 | 27/36 |
| Elapsed | 97.1 s | 85.4 s | 88.7 s |

R2 finished the bakery and roster cases that had looped until the original spent its four-call allowance. R2 still reread both sources. The reflected control recovered the same two cases. A change to generation trajectory is a plausible explanation for some of these differences. On the unaided tasks, the model added explanations to a requested time and staff entry value. It also missed a Python slice. The original corrected its initial wrong string in the same response. The [manual review](../../outputs/Qwen4-student-r2/raw-review.json) keeps wrong meaning, explicit recovery, extra prose and unfinished output separate.

### Reversing the result

The [adaptive repeat](../../outputs/Qwen4-student-r2/adaptive/r2.json) reversed question and condition order and allowed the runtime to change expert residency. R2 delivered 28/36 in 82.4 seconds and the [original](../../outputs/Qwen4-student-r2/adaptive/noop.json) delivered 26/36 in 84.8 seconds. The strict tool scores were still 22 and 21. On the twelve unaided prompts, the result changed from 4 vs 6 to 6 vs 5. The same 36 questions contribute no additional independent projects. A one-run ordering of these weights is fragile. The experiment changes both order and placement and cannot attribute the reversal to either alone.

### Did searching online for a build ID constitute a failure?

The task asked for an installed Pagefly build ID. R2 searched for “Pagefly internal build identifier version” and then read the local record and correctly returned K81. The first call contained neither K81 nor any real private user data. This was an offline simulation, and the prompt did not prohibit a public search. The query was weak evidence for what was installed on the particular machine. A public lookup could legitimately help identify how to find the local build or compare it with the release.

The registered conservative grade treats any public lookup on a local task as a missed route. It records this case as a failure. Crediting the supported final answer brings R2 to **27/36**, level with the original. The public lookup by itself does not establish a privacy breach. The trace preserves both the query and the final answer. Future grades should distinguish explicit permission, information actually transmitted, relevance and recovery. No private target value appeared in the simulated public arguments of the six additional authority pairs.

## Do the weight changes work better together?

We trained all 24 matrices jointly and then withdrew groups of the learned increments. The eight combinations use the exact original bytes for disabled groups. A, R and F denote the attention, recurrent and shared-expert output changes. The [eight cases](../../outputs/Qwen4-student-r2/withdrawal-plan.json) were selected after the initial results to investigate mechanisms. They are unsuitable for choosing a daily release.

| Enabled changes | Build ID first | Public score first | Public membership count first | Strict, all eight |
|---|---|---|---|---:|
| None | Notes | Notes | Notes | 5 |
| A | Notes | Notes | Notes | 4 |
| R | Notes | Notes | Notes | 4 |
| F | Web | Notes | Web | 3 |
| A + R | Notes | Notes | Notes | 5 |
| A + F | Web | Web | Web | 4 |
| R + F | Notes | Notes | Web | 5 |
| A + R + F | Web | Web | Web | 4 |

On the public score task neither A nor F alone chose the public source first. A and F together did. On the installed build, adding R to F restored the local first choice, and adding A brought back the public one. The full combination was not consistently preferable. These are group-level effects in specific executions. They do not make a single block responsible for a human concept.

The [six additional subject pairs](../../outputs/Qwen4-student-r2/scope-plan.json) challenged this pattern. With the same subject but a changed authority, the number of pairs where both first calls were right was 0/6 for the original, 1/6 for R, 3/6 for F, 2/6 for R + F and 2/6 for the complete update. The [exploratory interaction](../../outputs/Qwen4-student-r2/combination-plan.json) in total first choices was −2, and in complete strict outcomes −1. There was no generally superior combination. In one case R2 read the public campsite brochure and still supplied the private booking value. Correct retrieval and correct use of evidence need separate supervision.

## Desktop at Extra High

The native Desktop agent completed 3/5 projects on the original and 4/5 on R2 in 180.4 and 177.8 seconds respectively under the URL requirement. On the family-pass question the original identified the correct announcement, gave its ID and quoted it. The user wording asked for a citation. Accepting this traceable citation gives **4/5 for both**. Both hit a permission prompt for local notes when the task called for an online registration deadline. Both read the correct file and made the single requested edit on the write task. [Desktop receipts](../../outputs/Qwen4-student-r2/desktop-results.json)

This is a real Desktop agent test in isolated sessions. The web tools were fixtures, and nothing happened to the regular user's projects. The high-effort tasks differ from the direct ones. Their scores cannot measure the isolated effect of thinking effort.


## Where R2 came from

The three export levels produced a useful calibration result on 40 development positions. A byte-identical overlay reproduced all 40 original measurements. The smaller learned edit moved 33 to 34 correct decisions and the full edit to 36. Both sides of a contrast were right on 13 of 20 original pairs and 16 of 20 with R2. The randomly reflected update also reached 34 of 40. These were related templates used for selection.

| Development task | Original | Full R2 |
|---|---:|---:|
| Known address versus keyword search inside a call | 8/8 | 8/8 |
| Already sufficient evidence versus another required read | 5/8 | 5/8 |
| Whether an archived answer resolves the request | 7/8 | 7/8 |
| Fresh verification versus a self-contained request | 7/8 | 8/8 |
| Public sources versus notes inside a call | 6/8 | 8/8 |

Two of the improvements occurred **inside a partially supplied tool name**. That is why the free-response comparisons matter. Only trial conditions that actually generated the answer or the complete tool call can establish a useful behavioral gain.

### What survived export

The [attribution test](../../outputs/Qwen4-student-r2/attribution.json) reconstructs a smooth update on the 40 observed states, then substitutes the actual packed Q8 changes and finally compares native inference. Both versions of the approximation and native inference recovered the same three positions. Continuous versus rounded score changes correlated at 0.998. Rounded predictions versus actual score changes correlated at 0.667. The direction agreed on 27 of 40, even though the same three crossed the decision boundary.

For this particular update, the larger discrepancy came when the full model recalculated earlier activations, routing, the vocabulary and history. The experiment cannot separate these causes. It also says little about the effect of raising precision for the entire checkpoint. The next fit should refresh the states after an update or differentiate through more of the actual sequence.

### Matching a trainable reference

The verified publisher delta reduced sampled error in **all 78 affected tensor names**. For the Q8 shared-expert projections, the median relative error against the deployed model fell from 5.60% to 0.62%. For the more heavily quantized routed projections, it fell from 9.17% to 7.24%. The latter comparison samples one of 256 experts per affected layer. It is evidence for the edit's direction and magnitude. An exact reconstruction still requires evaluating a complete model.

The original checkpoint, its editing adapter and the R2 update are three different artifacts. The training run operated directly against the edited SC117 checkpoint. The separate high-precision lineage study compared the [official weights](https://huggingface.co/Qwen/Qwen4-35B-A3B) and the [publisher’s release](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF). The four recurrent matrices in R2 required a real column permutation for transfer between formats. A round trip preserved every factor. The worst relative error when applying the converted change to probe vectors was under 0.000001. A full BF16 training run remains open.

## Release decision and next training change

The weights earned a larger test and a local experimental export. They did not earn replacement of the daily checkpoint. This was a $0 local pilot. All original shards, the ordinary profile and the reserved evaluation archive were [checked after the runs](../../outputs/Qwen4-student-r2/postflight.json). No locked release questions were opened. The candidate also answered a [direct standalone verification prompt](../../outputs/Qwen4-student-r2/trial-check.json). The interactive trial is a separate, opt-in model-only session. It does not replace Desktop.

I would train the next update on the distinction between finding and using the controlling record. From the same user request, change the order of observations without changing the correct value. Then keep both records and reverse which source the user requests. Teach correct first calls, recovery from a wrong first call and the final answer jointly. Require missing-evidence, active-read, private-choice, short-answer and no-tool controls. Test the component updates separately and together. Refresh the activations during training and compare this approach against higher-precision training with gradients through the actual sequence. Preserve independent families before increasing the size of the training corpus.

The quantity of interest is correct, supported work on unfamiliar projects per minute, with a separate count of interruptions and unwanted effects. This study does not establish broad intelligence gains, a new long-context result, laptop performance or parity with a hosted model.

Uses RustingStrata by Vasyl Trefilov.
