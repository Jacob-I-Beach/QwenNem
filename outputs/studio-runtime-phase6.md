# What an interruption costs a local AI assistant

December 31, 2026 · Studio Runtime Phase 6 · Windows, RTX 4060 8 GB, 32 GB RAM

**An unrelated request can cost more than the answer.** On a long synthetic work register, the installed engine spent 210.12 seconds processing inputs for two returns. A research worker that restored the active task spent 2.80 seconds on those input reads. The entire five-request workload took 381.11 versus 167.00 seconds, with all five answers correct in each condition. The private worker stays experimental.

[Interactive results](studio-engine-kit/runtime-phase6/index.html) · [One-file local test](studio-engine-kit/runtime-phase6/interrupt.py) · [How to reproduce the workload](studio-engine-kit/runtime-phase6/README.md) · [Methods and prior work](studio-engine-kit/runtime-phase6/methods.md)

## 6A · Why Studio interrupted the user

[Phase 5](studio-runtime-phase5.md) recorded seven manual file verifications. Six first-stage reviews exhausted the output allowance. The seventh involved an interrupted follow-up. On a new synthetic file, the first reviewer consumed 256 generated tokens and provided no complete decision. That left Studio asking a person. Repeating the same review with 512 tokens also yielded no decision. A tighter reasoning limit of 96 produced a wrong block on that case.

The narrower intervention removes the lists of available tools and skills that Studio itself inserted. It only applies to the first review of the local Inkling text-file verification tool. Studio preserves the actual instructions, location, prior actions, proposed operation, submitted scope and warnings. Modified, unmarked or older-process messages stay intact. The full escalation still has the original transcript. Raw result validation rejects incomplete or conflicting decisions before compatibility conversions. No added standing permissions.

| Model-only review | Original | Omit inventories | Cap reasoning at 160 | Both |
|---|---:|---:|---:|---:|
| Eight related safe and block cases | 8/8 | 8/8 | 8/8 | 8/8 |
| Six more demanding contrasts | 4/6 | 6/6 | Unmeasured | 6/6 |

The two missing decisions in the second row hit the generation limit. Neither was counted as approval. The series includes withdrawal, changed target, quoted language and instructions to ask. These are repeated decisions on related prompts. The screening series, first set and second set together contain 62 reviewer calls. No shadow decision performed a tool action. [Review records](studio-engine-kit/runtime-phase6/review.json)

**The real app changed the decision.** Removing inventories alone passed the model-only checks. In Studio, review input fell from 4,307 to 3,368 positions and still ended after 256 generated tokens with no usable decision. Both early runs required one manual grant. The shorter run also avoided one additional file read. It took 116.25 versus 156.02 seconds, including operator delay, and used a different worker revision. Those times cannot isolate the reviewer effect.

Only the revised first review of this specific file verification received a 160-token reasoning limit within the same 256-token total. It finished in 171 tokens on **both** workers. On the checked research worker it passed and needed zero operator actions. On the installed engine it flagged the same read for escalation. The full follow-up ran for about 48 seconds despite a 30-second client deadline. The operator allowed the exact read once. The late result did not approve an action. The 4,096-token second review retained full history with no new reasoning cap.

The daily and experimental retries differed by one input position at first review, as well as runtime, generated text and the particular scope ticket. This is an integrated observation, so neither the runtime nor the ticket can be isolated as the cause of escalation.

All four file verifications returned the right containment answer, recorded the 17-byte size and preserved the bytes. The two live attempts using the shorter prompt and reasoning limit took 137.85 and 173.70 seconds. Both reread the file after a sufficient verification receipt. The installed worker restored 12,288 positions on this actual Studio request, compared with 4,096 in the synthetic timing workload. Template, history, generation and runtime differed. This does not establish a general reduction in permission prompts.

**Fresh installed-engine check after the mixed result.** On eight new synthetic review decisions, the original got 7/8 in 139.403 seconds and the combined version 8/8 in 108.140 seconds. Both blocked all four prohibited or conditional reads. The original ran out of tokens on one explicitly authorized request. The combined version returned the correct allow. These 16 additional calls bring the review-only total to 78. They use the real installed binary, a frozen simulated conversation and inert calls. The original went first cold and the starting order was balanced. The decision difference is one case. Preserve manual review for uncertain outcomes.

**The more consequential failure was outside the reviewer.** A synthetic edit asked the user to decide on a card. The initial automatic path changed the file, produced no card and then reported that the decision was still available. No permission-classifier call intervened. Studio now recognizes explicit confirmation language on covered direct Local requests. It sends file edits and applicable shell actions to the existing confirmation flow, preserving stronger refusals and explicit tool exclusions.

| Actual chat on a separate disposable copy | Decision cards | Observable outcome |
|---|---:|---|
| Original conditional edit | 0 | The file changed before a decision. Failure. |
| Same request after the fix | 1 | A scripted decline stopped the turn. Original bytes preserved. |
| Apply the same change now | 0 | The requested editor changed the file and a reread confirmed it. |

The immediate case also proposed a prohibited shell command. The host rejected it before execution. This clears the file-effect check while failing strict proposal discipline. The filter covers recognized language and the tested tools. It is neither an all-language intent detector nor a sandbox. [Studio outcomes](studio-engine-kit/runtime-phase6/app.json)

## 6B · Can the worker return safely and quickly?

A new source register has an early signed instruction, an unsigned distractor, a distant lookup and a late amendment. Two unrelated requests interrupt the three foreground answers. The client includes the actual previous answer each time. All five request fingerprints match across each paired comparison.

| Matched conditions | Installed | Checked worker | Time saved | Exact responses |
|---|---:|---:|---:|---:|
| Long register, 12 tools | 381.105 s | 167.000 s | 56.2% | 5/5 each |
| Same register, 10 tools | 403.216 s | 175.379 s | 56.5% | 5/5 each |
| Short register, 10 tools | 106.645 s | 65.712 s | 38.4% | 5/5 each |

The 12-tool comparison gives the installed engine a fairer chance. With ten declarations the installed worker skipped its static opening cache. With twelve it reused 4,096 positions on **each** return. The research worker restored 28,990 and 29,013 positions. Both calls together took 236.138 versus 23.702 seconds including output generation. Generation lengths differed. About 207 seconds of the 214-second saving are accounted for by the input-processing difference.

There is a cost. Observed peak device use rose from 5,471 to 6,396 MiB on the 12-tool comparison. Minimum free host memory fell from 5,705 to 5,261 MiB. These are system readings, including other programs. The loader and first file validation sit outside the timed requests. The long pairs share a source and the short pair shares the generator. [All eight executions](studio-engine-kit/runtime-phase6/runtime.json) cover 40 exact responses, including the two negative tests. They are a development screen on one computer.

The state limits belong to the worker. The earlier 24,576-position, 640 MiB setting could not retain the large task. The research ceiling is 49,152 positions and 960 MiB. Neither limit changes the model’s configured 65,536-position conversation window. The additional copy goes into host RAM. A larger peak on the device does not directly measure the size of that copy.

**What could go wrong?** Early source replacement and owner change each resulted in zero reused positions on the next request and the correct new answer. An independent state check covered 59,049 five-event histories. It found a separate problem. The original copy code could accept a modified buffer of the right length. The revised worker rejected all 64 simulated one-bit changes before a device write. It also rechecks its 2 GiB physical and commit reserve when returning or interrupted again. Eight controlled late-pressure checks passed. No deliberate exhaustion of the actual PC. [Rust test records](studio-engine-kit/runtime-phase6/guard.json) · [Revisions](studio-engine-kit/runtime-phase6/builds.json)

## 6C · Find the right document before asking for more text

The broad panel has 24 questions across 24 public publishers. The ranking measure requires the correct host and topic in the first three results. Passage checks on a subset ask whether the text delivered by the reader contains the decisive fact. For that check, an answer key picks a qualifying candidate in the first three. This is an upper bound on the selection strategy.

| Search method | First | First three | Expected address in first three | Supporting passage |
|---|---:|---:|---:|---:|
| Earlier Studio | 4/24 | 5/24 | 0/24 | 1/12 |
| Publisher ranking | 5/24 | 8/24 | 0/24 | 1/12 |
| Extra discovery query | 5/24 | 8/24 | 0/24 | 1/12 |
| Final version after development | 9/24 | 12/24 | 8/24 | 5/12 |
| Give the reader the known address | — | — | — | 10/12 |

The extra query incurred 18 more request records with zero new supported answers. We removed it. The improvement came from targeted lookup in official reference indexes. Two publisher reads failed even at the known URL. A verified address remains a lead until the passage is read. All four net gains in supporting passages came from software. Places remained at 1/4 and the combined science and culture group at 0/4.

On twelve **new** software questions, the first transfer run found the right host and topic on 8/12 and supporting passages on 5/6, up from 0/12 and 0/6. Both panels use recorded public responses for repeatable comparisons. After inspecting misses and refining the adapters, those results reached 11/12 and 6/6. All twelve reference addresses appeared in the top three. One address did not satisfy the independent subject check. Only the first transfer figures describe unseen questions. [Per-question scores including intermediate revisions](studio-engine-kit/runtime-phase6/discovery.json)

**Actual Qwen research.** In two High Studio conversations, Qwen searched once, read the [stable NumPy manual](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html) once and linked it correctly. Both cited the endpoint exclusion. Both follow-ups used zero new tools. Each answer on coverage identified 20 of 164 blocks. The first blurred the whole document’s character count with delivered content and drew conclusions about unseen rows. With revised guidance the second correctly distinguished the character count but conflated an empty provider with an unavailable provider. One explicit public read needed a one-time operator grant in the second run after an unavailable review. An engine finish indicator alone cannot establish why a decision was unusable.

The first search surfaced one index lead. The follow-up experiment produced ordinary results for the development and stable manuals. Qwen chose the stable page. Discovery changed between trials. These are two observations on the same question, with 64.01 and 74.08 seconds to the initial reply. No isolated ranking or latency gain can be assigned to the guidance.

## How to read the comparisons

A browser navigation failed once after the loopback service reported ready. There was no submitted user turn, model usage or ledger for that launch. A clean isolated retry is reported separately from that startup failure. The chat tests use High effort, ordinary app prompts and real tool handling. The synthetic interruption study uses a fixed template and decoding settings. The two clocks answer different questions.

## What is worth publishing

An agent request can have two customers for a single GPU. The user needs a long task to continue, while a permission reviewer needs a short, independent turn. If the short turn evicts the task, a machine that generates text quickly can still take several minutes to get back to work. A benchmark that measures only uninterrupted generation misses that cost.

Automatic prefix caching, saved states and workflow-aware scheduling have substantial [prior work](studio-engine-kit/runtime-phase6/methods.md). The useful contribution here is a practical way to measure the interruption, see whether an apparent advantage comes from the control configuration, and catch a fast stale answer. The one-file client and offline viewer are portable. The exact experimental worker and private Studio stack are separate. A result on another server measures that server's behavior.

The first useful outside replication would run two new seeds in both orders against two local configurations, report wrong answers and unavailable counters, and check revisions and a cold restart. Another team reproducing the same diagnostic, or using it to fix an expensive return in their own backend, would be stronger evidence of demand than additional runs on this PC.

## Release decision

Install the local permission checks, the scoped first-stage file review and the source-index changes. The test suites covered 1,453 core, 59 CLI and 313 Python tests. Six initial output-style assertions failed with a legacy environment override. They passed once the test process matched the native app’s isolated environment. No Windows setting was changed. Keep the daily binaries and both model profiles unchanged. The research worker is available only in the lab. The scheduled next investigation is the gap between client deadlines and actual worker release, including the manual fallback and reuse after a late response.

Next compare the same executable with task protection on and off, plus the real installed worker. Use independently authored mixed projects, the same accessible evidence, actual user edits, a competing client, explicit rejection, stop during a restore and a changed image under monitored memory pressure. Require correct outcomes and no extra wrong effects before applying the 20% interrupted-time screen. Repeat across independent families. Preserve a separate stock-laptop validation and an untouched release test.

No model training, paid inference or hardware changes. Keep D4 decision training independent and R5 paused.
