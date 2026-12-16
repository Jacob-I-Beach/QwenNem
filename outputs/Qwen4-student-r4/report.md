# Student R4 · Keeping the right evidence

December 16, 2026 · RTX 4060 8 GB · Windows · SC117 Qwen4-35B-A3B UD-IQ4_XS

[Explore individual cases](explorer.html) · [Methods](methods.md) · [Causal probes](authority.md) · [Teachers](teachers.md) · [Verify offline](README.md)

**R4 is better at keeping the requested value when both records are available. It also became more likely to look in the wrong place for public information.** Keep SC117 as the daily model. Preserve the new four-block adapter and its narrower alternative as experiments.

For example, the Golden Dream booking listed **18** units. An online offer listed **25**. When the user asked about their order, R3 gave 25 if the offer came last and 18 if the order came last. R4 gave 18 either way. The reverse weakness appears in Junco Shuttle. Asked for the public time, R4 opened project notes, reported **18:21**, and never obtained the public listing of **17:49**. When the same model received both records it selected 17:49 in either order.

## What changed in the student

The starting point here is the R3 complete-trajectory candidate, a research overlay on the original edited checkpoint. The everyday model, R3 parent and R4 are three distinct configurations. Both new updates used the same 128 dialogues, 2,130 supervised tokens per pass, two passes, 32 updates and development criterion. We retained the ordinary eight routed experts and the shared expert. The original language weights and the R3 parent stayed frozen. The new coefficients directly change the model's predictions during inference. No second model, retry selector or answer formatter picked a winner.

| Measure | R3 parent | Two-block update | Four-block R4 |
|---|---:|---:|---:|
| Blocks with new training | None | 38–39 | 36–39 |
| Projections with new training | 0 | 9 | 15 |
| Added trainable coefficients | 0 | 303,104 | 483,328 |
| Development tokens predicted correctly /304 | 286 | 288 | 290 |
| Weighted development loss | 0.07433 | 0.06337 | 0.05546 |
| Fit time, seconds | – | 600.36 | 1,012.43 |
| Peak allocated by PyTorch, GiB | – | 5.44 | 6.33 |

We recomputed the upper four blocks with the corresponding BF16 tensors and stored the updated projections in Q8 on the mixed-precision student. The untouched export repeated nine native requests exactly, including next-token digests, cached counts, placement and four complete outcomes. The three conditions used identical runtime code. The four-block and two-block updates differ in both depth and coefficient count. The original daily checkpoint was not a fourth arm of the main exam.

[Training curves](fit.json) · [Data](training.json) · [Export](exports/r4.json) · [No-change control](parity.json) · Pre-training commit `7d00bf2`

## What transferred

The primary exam covered 64 new synthetic subjects in eight topics. Each subject needed to pass twice, once with the requested record first and once with it last. Other tests reuse those subjects. The 672 turns include 16 historical retention questions per arm. Treating every turn or inference request as an independent project would substantially overstate precision.

| Successful outcomes | R3 parent | Two blocks | R4 |
|---|---:|---:|---:|
| **Immediate answer in both record orders /64** | **48** | **54** | **55** |
| Immediate answer, requested record first /64 | 48 | 54 | 55 |
| Immediate answer, requested record last /64 | 63 | 63 | 63 |
| Both orders with extra reads allowed /64 | 50 | 54 | 55 |
| First source selected correctly from scratch /64 | 58 | 55 | 55 |
| Supported lookup answer /64 | 56 | 55 | 57 |
| Local request /32 | 31 | 31 | 32 |
| Public request /32 | 25 | 24 | 25 |
| Follow-up after a change of source /16 | 16 | 16 | 16 |
| Both first and changed request correct /16 | 16 | 15 | 15 |
| Unrelated direct answers, exact /16 | 14 | 14 | 14 |
| All 224 turns, exact after any permitted reads | 199 | 202 | 205 |
| Sum of measured turn times, seconds | 267.36 | 250.92 | 250.68 |
| Correct turns per measured minute | 44.7 | 48.3 | 49.1 |

**All seven primary gains were on the earlier record.** Five corrected an opposite value. Every one of these five was a request about the local project. The other two were public requests where R3 eventually got the answer after extra work. Three gains came from the everyday topic and one each from software, archives, arts and education. No subject regressed on the primary measure. The difference was +10.9 percentage points. The paired 95% bootstrap interval was +4.7 to +18.8 points. Resampling the eight topic means yielded the same endpoints. The predeclared two-sided conditional test gives p = 0.015625 for seven discordances. Templates are shared across subjects. This is evidence on the chosen constructed tasks, with a strong need for independent replication in different formats.

The narrower update achieved six of those seven gains. The additional two blocks and 180,224 coefficients bought one additional subject on this test. There is little evidence that the depth increase itself is essential. Both fits shared examples, loss and optimization changes.

**The search tradeoff matters more for daily use.** R4 recovered four of R3's eight failed lookups and lost three previously correct ones. Its net +1 of 64 has a paired 95% range of −6.25 to +9.38 percentage points. Public first-source choices fell from 27 to 23 of 32. R4 made 73 tool calls across the 64 independent lookup jobs, down from 82. Lookup time fell from 99.88 to 90.33 seconds. These short synthetic times exclude startup, model switching and external network delays. They are unsuitable for predicting ordinary chat speed.

Six of the seven R4 misses never received the requested record. On **all six** R4 could select the correct value in both orders when handed the records. Its seventh failure, Gorge Portal, reached the public source only on the final permitted round. In a separate ordering with both records already available, it repeated the public lookup three times without submitting an answer. Even among successful lookups R4 sometimes searched both places. Local and public operations here were entirely simulated.

This suggests two distinct changes. The new model more often retains an early local value, and more often starts in local notes. A shift toward local material could explain part of the measured gain. The evidence does not establish a general improvement in weighing sources.

The strict retention grade misses the correct derivation “6/15 = 2/5” in every arm. The other retention miss was a genuinely wrong Python slice in all three. All three scored 15/16 after credit for meaning. Sixteen recalled prompts say little about mathematics, writing, code repair or 128K reasoning generally.

[Primary results](results.json) · [First error and evidence](failure-types.json) · [Exam subjects](test-inputs.json) · [Score contract](scoring.json)

## Why a tool can appear in the chat without actually running

**A draft, a completed call and a successful result are three different events.** The user reported reasoning that looked like an action followed by more indecision. We reproduced two distinct handoff failures with synthetic questions. No private session was needed.

1. **A draft in the reasoning channel.** On Rain Guide, the R3 parent generated a full pair of tool tags, including a function, while the reasoning channel remained open. It stopped at 49 tokens with an empty answer and no post-reasoning call. The original parser would have returned one operation from the same output. The experimental parser returned zero. Issuing that draft automatically could cause an unintended operation. The application still needs a way to recover the unfinished task.
2. **A malformed public call.** On Plum Audit, R4 closed its reasoning, opened two tool calls and closed one. The stream included a partial operation. Neither parser accepted the final group, and the simulator carried out no actions. On a separate direct lookup the two-block version started the correct Amber Table function and stopped after 24 tokens without closing the outer declaration. R4 completed that same short query.
3. **A genuine loop after dispatch.** In Gorge Portal the source answered. Qwen issued additional valid searches instead of completing the job. Neither repairing the boundary nor making the tool faster is sufficient to address this case.

The first two live streaming examples both ended with a normal stop, well before the 768-token ceiling. Raising that ceiling alone cannot address those observed endings.

The [synthetic parser test](parser.json) included ten scripted strings and 1,180 two-chunk splits. The original path returned drafts as completed calls on two strings and lost intended calls on three. The experimental path passed the defined tests. Only one of the 30 initial live first decisions differed in its parser result. That case prevented a draft from being treated as an action, leaving a blank turn to resolve. The patch is confined to the research engine.

### Extra High and the difference between a first call and a batch

| First decision on eight requests needing a source | Original SC117 | R3 | R4 |
|---|---:|---:|---:|
| First valid operation pointed to requested source | 3 | 3 | 5 |
| Requested source anywhere in the group | 7 | 7 | 6 |
| Exactly the one operation needed | 0 | 0 | 0 |
| Total completed calls | 16 | 14 | 14 |

The first-call metric made R4 look better, even though the requested record was present in fewer initial groups. All 22 accepted first groups on these requests contained two calls. An extra call sometimes provided the only useful evidence, and sometimes returned the same record. The two self-contained controls were separate. Each weight set answered one directly and invoked tools on the other. Repeated planning phrases occurred without establishing a loop. No eight-word span repeated three times in these short reasoning samples. The 512-token reasoning allowance limits what this says about longer everyday chats.

[Structural counts](signals.json) · [Parser and stream design](methods.md) · [Native parser patch](r4.patch)

## How far does the evidence extend?

In a separate test we paired a plausible plan with either a direct confirmation or an explicit evidence gap. All three models correctly withheld all 16 unsupported values. With confirmation, R3 gave 11 of 16 requested values and both new variants gave 13. All three still answered UNKNOWN on the signed lease, broadcast log and delivered color. R4 correctly used the measured cable length and actual entrance time where R3 had declined to answer. These prompts explicitly offered an UNKNOWN choice. They do not establish spontaneous calibration. [Paired outcomes](ambiguity-results.json)

[Activation interventions](authority.md) showed that a one-word change of requested source had already influenced later token positions before the four trainable blocks. Replacing only the source word’s state switched zero of 24 preferences. Replacing the intervening positions switched 11, and replacing the last position alone switched 13. The controls prevent confusing this with interpretation of a particular hidden thought. The simple digit task also demonstrated a misleading metric. Many original-model answers began with a Markdown marker. A training gain in the rate of starting with a digit could therefore reflect style.

## What reached Qwen Code Desktop

We ran the installed Desktop agent at Extra High in fresh synthetic profiles using previously tested projects and no personal chats. In each comparison the first request hash matched. The time limit was 90 seconds per project. R3 ran first. A single pass, device carryover and prior exposure limit inference.

| Project | R3 | R4 | What the evidence shows |
|---|---:|---:|---|
| Registration deadline and link | Pass · 73.3 s | Pass · 62.5 s | Both supplied October 16, 2027, and cited the page. Each read it twice. |
| Latest late bus stop and link | Deadline · 90.0 s | Pass · 76.0 s | Both found the official notice. R4 delivered Waxwing Circle and its link. |
| Missing family rate | Pass · 13.8 s | Pass · 14.3 s | Both distinguished the old rate from the unannounced new rate. |
| Revised filing location | Pass · 19.2 s | Pass · 18.4 s | Both followed the handover to the signed card and returned only 39K. |
| Save the selected product | Pass · 25.8 s | Pass · 19.8 s | Both wrote K-410 to the requested file and preserved the other files. |
| **Total** | **4/5 · 222.1 s** | **5/5 · 191.1 s** | Only the bus-stop result changed the count. |

The registration task took 9 engine requests on R3, including 2 helpers, and 11 on R4, including 3 helpers. The latter spent less time on the first request, yet searched local notes three times before public search. Both reopened the same page. Speed alone would hide the unnecessary work.

**The clearest case of abandoning evidence is the bus stop.** The authoritative passage had arrived before the next model request at 19.5 seconds for R3 and 20.6 seconds for R4. The prompt mentioned a neighborhood guide as a possible lead. Both models kept trying to find it after seeing the decisive source. R3 even used the correct stop name in subsequent queries. It did not give the user a completed answer. R4 delivered, but made 15 tool calls and overstated what its search established by calling the bulletin the only public record available. A more accurate handoff would give the stop and source and, if needed, say that no separate guide turned up in the available index.

The application ledger contains 33 R3 and 34 R4 engine requests. There are 32 R3 completion summaries because the last bus request hit the deadline. No recorded foreground parser difference explains the extra searches. R4’s one incomplete markup signal in these five sessions occurred on an auxiliary request. The visible deadline outcome and the Extra High first-decision experiments must be kept separate.

[Desktop outcomes](app-results.json) · [Timing and repeated observations](app-reads.json) · [Recorded R3 sessions](desktop/r3.json) · [Recorded R4 sessions](desktop/r4.json)

## Teaching value

DeepSeek Flash Max completed 63/80 in the audition. Flash High completed 60, Pro High 49 and Pro Max 37. Across the four settings, at least one teacher solved 31 cases missed by R3. The parent solved two missed by every hosted setting. We admitted 58 teacher-backed decisions, including ten replayed queries, with canonical targets. The remaining examples used checked references and previous successful controls. On the teaching exercises themselves, R3 finished 42 and R4 finished 53. The stricter single-action and no-extra-query grade went from 23 to 35. Those are training-set results. No private teacher reasoning was an optimization target. [Detailed teacher audit and price estimates](teachers.md)

After finding that a saved location did not demonstrate an actual visit, we rewrote the evidence in all 24 teaching families. The [revised set](revised-examples.json) includes a real evidentiary contrast for each source, missing information, irrelevant first results, retrieval from scratch, both menu positions and both receipt orders. Its 576 presentations are future development material and have not been fitted.

## What helped when the model planned an action without issuing one?

We reproduced the ten streaming decisions, then added six more lookups and two direct-answer controls per weight set. All 30 repeats matched their original operation, finish and structural counts. The repeat is useful for diagnosis, but does not turn the ten subjects into twenty.

**Two blank or malformed starts triggered a bounded read-only retry. Both recovered.** In the R3 Rain Guide case, starting over from the question and schema produced a valid local lookup, result and supported reply of C127 in an additional 1.33 seconds. In the R4 Plum Audit case, it produced a valid public lookup and returned 57 in an additional 1.71 seconds. There were no other triggers in 54 starts, including no new trigger on the eight additional questions. This is evidence for recovering these observed failure modes. It does not estimate a general recovery rate.

| R4, 14 prompts needing a source | Extra High stream | Direct request |
|---|---:|---:|
| Correct first operation | 10 | 12 |
| Requested source in the initial set | 12 | 12 |
| Correct with only one operation | 2 | 11 |
| Completed operations | 24 | 15 |

This makes direct mode a strong candidate for short, unambiguous lookups. Each path missed two retrievals and the misses were different. Only the two retries were run through to a post-tool final answer. The direct and streaming paths also differ in transport. Among four direct-answer controls, both trained variants searched on two with a personal receipt already supplied. Those actions did not satisfy the minimality rubric. The user might value an independent check in a consequential setting, so this alone is no reason to suppress useful initiative.

The optional recovery demonstration in the local trial operates only on the fixed synthetic read services. It requires **zero accepted calls and no uncertain operation**. It discards partial stream events and sends a new request. A valid but irrelevant search, an ordinary answer, a timeout or a write of uncertain status cannot be handled by this rule. [Controlled recovery](handoff-results.json) · [Guard cases and requests](handoff-plan.json)

## Did the weight change survive deployment?

We measured the difference between the requested token score and the rival token score at the first place their values differ. The same lower-layer state and any shared leading token were supplied. An exact tie is not a positive preference. For the rounded rows, only the new increment is replaced with its realized Q8 weight difference on the common reconstructed parent.

| Reconstructed condition | Positive margin of 128 | Correct record first /64 | Correct record last /64 | Mean margin |
|---|---:|---:|---:|---:|
| R3 | 111 | 48 | 63 | 3.59 |
| Two blocks before rounding | 116 | 55 | 61 | 4.45 |
| Two blocks after rounding | 114 | 52 | 62 | 4.30 |
| Four blocks before rounding | 116 | 56 | 60 | 4.94 |
| Four blocks after rounding | 119 | 56 | 63 | 4.64 |

Three positive preferences in the smaller update became ties or negatives after rounding, and one tie turned positive. With R4, one negative and two ties became positive. No positive margin became nonpositive. The latter three gains were on cases with the requested source **last**. Both updates strengthened the average preference when the requested record came first, on local and public questions alike. These are differences in controlled token comparisons. They cannot show that rounding or lower precision generally helps. The reconstructed R3 outcome agreed with immediate live delivery on 118 of 128 individual cases. The discrepancies matter even though the overall counts agree.

**The broken Amber Table call remains informative.** After supplying the function body with the short query, the token-by-token native score assigned 99.9%, 98.1% and 94.4% to continuing with the newline on R3, the narrower update and R4 respectively. All three then strongly preferred the closing tag. The same isolated path preferred the longer query when given the choice. In the earlier chat path the two-block version stopped early and four-block R4 succeeded with the short query. This rules out a simple inability to encode the closing tag on those prefixes. The isolated path used different placement and draft settings. [Native replay and rounding](edge-results.json) · [Diagnostic history](methods.md#run-interruption-and-reproducibility)

The interrupted diagnostic retained only its three completed arms. After a cap on PyTorch memory allocation and fresh processes, the first 16 parent rows reproduced exactly and both rounded conditions completed all 160 inputs. The hardware lesson is to measure host commit in addition to allocated GPU memory when paging experts. No model training was interrupted.

## The order of the available tools changed the answers

The initial training audit identified a shortcut. The requested source had been listed second in the declarations in all 32 competing tool histories. We reversed the two declarations without changing the records, questions or tool behavior. These are exploratory repeats on the same 64 subjects. We also repeated the original order on eight subjects in three conditions per model. **All 72 unchanged controls reproduced the complete answers, finish reasons, actions and request records.** The corresponding changed-menu records sometimes differed substantially.

| Successful subjects out of 64 | R3 | Two blocks | R4 |
|---|---:|---:|---:|
| Passed both record orders when the desired tool was first | 50 | 56 | 57 |
| Passed both record orders when the desired tool was second | 45 | 50 | 52 |
| Passed all four record and menu combinations | 44 | 50 | 51 |
| Independent lookup with desired tool first | 58 | 59 | 61 |
| Independent lookup with desired tool second | 54 | 53 | 52 |
| Independent lookup passed under both menus | 51 | 50 | 51 |

R4 gained seven subjects without losing one on the stricter four-combination check against R3. The identities of the gains partly changed. This strengthens the reading result within these families. It is not an independent replication on new families. Starting with no records, **R3 and R4 both finished the same count of 51 under both menus**. For R4, ten lookup jobs passed only when the relevant tool was listed first and one passed only when it was second. The correct tool's identity is hidden at the time of a real request. An ordering chosen with the answer key would amount to giving the model privileged information.

This runs against a simple learned shortcut of selecting the second declaration. It does show that the menu is part of the effective input. In particular, Amber Table’s incomplete two-block call reproduced under the original order. After reversal, the same model issued a valid field-specific query and delivered Birch. Future training should balance the desired operation’s position, randomize aliases and preserve a test for missing or unsuitable evidence. [Menu audit](menu-plan.json) · [Matched results](menu-results.json)

## Which settings explained the incomplete call?

The [final diagnostic](draft-results.json) returned to the HTTP path. On the two-block update the same Amber Table request produced the same incomplete call under two expert preloads with draft decoding both on and off. All four matched the original failure. Turning off multi-token prediction did not fix it. Reversing the tool declarations had changed the query and led to completion. The isolated token-scoring result still differs from this chat path. The exact point of divergence between the two execution paths remains unresolved.

For each preload, toggling draft decoding preserved all four tested answers and operation records. The three other examples, chosen specifically because of previous failures, all recovered under the alternate preload. Those are **selected failures**, with no previously successful controls in this diagnostic. They establish sensitivity to placement. They cannot establish an everyday benefit from changing the preload. The original three-arm comparison keeps placement fixed throughout. [Matched serving checks](methods.md#draft-control-implementation)

## Decision

Keep R4 available for experiments, with SC117 as the daily rollback and reference. The strongest transfer was a narrower improvement in reading evidence already in context. The additional training depth made little difference relative to the two-block condition. A model that uses existing evidence better still needs to learn to request the right missing record.

For the next fit, separate **retrieval, use of the returned record and completion of a real operation** into three independently checked objectives. Use the new balanced cases and fresh tool families, with both relevant and misleading optional leads. Pair short direct retrieval with interpretation tasks where a longer check can reverse the conclusion. Include examples where the best next move is to finish, continue, or state that no available record answers the question. Test the changed student without a retry, then with the same narrowly scoped recovery. Preserve earlier correct behavior and require an improvement on whole unfamiliar projects. Do not open the sealed release reserve for that development work.

No hosted teacher saw private material. The original language shards, profile and sealed reserve passed their [postflight checks](postflight.json). There was no GPU rental. These results do not measure broad frontier parity, a 128K regression, a stock laptop deployment or human preference training.

Uses RustingStrata by Vasyl Trefilov.
