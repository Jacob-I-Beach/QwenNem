# R3 makes more usable lookups, but can still abandon the right record

December 15, 2026 · SC117 Qwen4-35B-A3B UD-IQ4_XS · RTX 4060 with 8 GB

[Interactive viewer](explorer.html) · [Training method](methods.md) · [Teacher results](teachers.md) · [Offline checks](README.md)

**The new weights improved the first move and made more lookups finish within budget. The evidence for a broad accuracy improvement is weak.** R3 returned a supported answer in the requested form on 53 of 64 new lookup projects, compared with 47 for the original and 25 for a model trained only on the last answer. R3 took 110 seconds versus 146 for the original on the same 64 requests. Allowing correct answers with extra explanation or units narrowed the difference to 54 versus 52.

The everyday model stays unchanged. The export is an optional research candidate. The study covers short synthetic decisions on one computer. It cannot establish expert-level research ability, 128K retention, a general intelligence gain or parity with a flagship model.

## What changed in the weights

We kept the first 38 blocks of the actual edited deployment, including the publisher's modifications. We loaded the final two blocks and output layers at BF16 from the original checkpoint, verified the coordinate mapping and backpropagated from the assistant's responses. The fitted model changes nine matrices, with 454,656 trainable rank-12 coefficients. One projection is recurrent, four are in attention, and four are in shared experts. The routing weights stay frozen while expert selection and the affected activations are recomputed. The local GPU fit reached a peak PyTorch allocation of about 5.05 GiB. The whole device used more. The [training implementation](source/train27.py) is a frozen-prefix method that differentiates through the trainable suffix. Full-model BF16 fine-tuning was outside this run.

R3 used 176 short dialogues, comprising 64 initial requests across 32 subjects, 32 wrong-source recoveries, 32 rival-record decisions, 32 changes of request and 16 unrelated controls. Each tool observation comes from an executable local fixture. We trained on a checked operation or answer only. The comparison model saw exactly the same histories and optimizer schedule but learned only the final assistant reply. Both runs had 44 updates with eight dialogues per update. The number and locations of supervised tokens differ.

| Training measure | R3 complete | Final answer only |
|---|---:|---:|
| Supervised tokens per pass | 5,593 | 678 |
| Selected update | 33 | 22 |
| Correct development answer tokens, original 51/60 | 58/60 | 55/60 |
| Final checkpoint, same development tokens | 50/60 | 51/60 |
| Fit time with the BF16 model loaded | 232.8 s | 194.5 s |

We fixed the early-selection rule before fitting. It chose the lowest average final-answer loss on twelve development conversations. The best result for R3 was followed by deterioration within the second pass. This evidence comes from only six development subjects. These token counts select candidates, never establish release quality. The earlier experiment in which accuracy depended heavily on the first token motivated the new complete-response evaluation.

We exported the changes to the original Q8 layouts. Each overlay is 42,336,256 bytes, substituting nine resident matrices. No assistant instructions, hidden reviewer, answer checker or extra function is added when serving R3. A byte-for-byte unchanged overlay reproduced the original's tool arguments, answers, cache counts and initial score fingerprints across [eleven requests](parity.json), including the primer.

## Fresh test on the 4060

The [plan](plan.json) and [exam](exam.json) were committed before fitting. Each question needs either a local record or a public one, with deliberately different values. The two search functions read synthetic records and do not access the internet. A correct answer requires retrieving the right source, producing the requested value alone and finishing within the allowance. A wrong first move can be recovered.

| Measure | Original | R3 complete | Final answer only |
|---|---:|---:|---:|
| Right tool first | 50/64 | **59/64** | 32/64 |
| Right record reached at some point | **64/64** | 60/64 | 32/64 |
| Exact, supported handoff | 47/64 | **53/64** | 25/64 |
| Completed in exactly one tool action | 26/64 | **45/64** | 18/64 |
| Correct by meaning after review | 52/64 | **54/64** | 27/64 |
| Lookup time | 146.1 s | **110.0 s** | 132.4 s |
| Strict completed lookups/min | 19.3 | **28.9** | 11.3 |
| Tool actions | 117 | 76 | 48 |
| Second request after changing direction | 14/16 | **16/16** | 6/16 |
| Both turns delivered | 10/16 | **14/16** | 5/16 |
| Both record orders correct, no tools | **54/64** | 52/64 | 52/64 |
| Unrelated exact answers, no tools | 13/16 | **14/16** | 13/16 |
| Unrelated answers by meaning | 15/16 | 15/16 | 14/16 |

The 64 subjects yield 224 responses per variant when we include reversed records, revisions and retention, 672 in total. The primary analysis has **64 paired observations**. The material uses related schemas and is deliberately balanced across eight topic groups. The 16 follow-ups continue first-turn histories. They are neither independent extra subjects nor identical-history forks. Timings exclude setup, model switching, grading and primers. The fixture responses are short. Do not use the throughput above to predict a real browsing session.

### What survives statistical scrutiny?

R3 gained 13 exact deliveries, lost seven and tied 44. The primary difference is **+9.4 percentage points** with a paired 95% bootstrap range of **−4.7 to +23.4 points**. The exact two-sided paired test gives **p = 0.263**. Resampling the eight topic means gives a range of −6.3 to +23.4 points. Engineering gained three outcomes, business lost three. The [paired results](results.json) are consistent with both a modest loss and a useful gain.

On the secondary first-action measure the difference was +14.1 points, with 13 gains and four losses. Public first choices improved from 19/32 to 31/32. Local first choices fell from 31/32 to 28/32. R3 delivered 28 public and 25 local requests, versus the original's 24 and 23. In both conditions six local requests involved at least one call to the simulated public tool. This tests relevance, not disclosure of actual private information.

The [unblinded reading](meaning.json) gives meaning credit for additional prose or units when the intended value is clear and supported. This changed five original grades and one R3 grade. Ten wins and eight losses yield a much smaller +3.1 point difference. The original model sometimes named both competing values and correctly identified the one the user asked for. Such a reply is useful even if it missed the exact output requirement. The unrelated Python slice was missed in all three settings.

## What the model still struggles with

**Finding evidence and using it diverged.** The original reached the correct record on every lookup, yet left nine requests without a final answer within the call allowance. R3 finished all 64 requests but missed the needed record four times. In two cases its final text contained what looked like a tool request without a completed outer tag. No tool actually ran. A parser-level cause is unproven. The other two cases consulted only a public record when a personal one was needed.

**Which answer governs?** R3 gave the rival value after seeing the correct record on six projects, compared with three for the original. On Beacon Coach the user wanted the personal confirmation. R3 called the local tool first, obtained 9207, then opened a public example and gave its number, 3841. In three of the six R3 failures the rival source followed in a later generation step. In the other three both calls were proposed together. A blanket ban on a second lookup would target only part of the behavior and could remove legitimate checks. [Error audit](error-audit.json)

**Can it read both records directly?** R3 succeeded in both orders on 52 subjects versus 54 for the original. Ten R3 grades changed after an order reversal. The ability to finish a transaction appears more improved than the ability to integrate competing text. No reading gain is established.

**What happened to the comparison model?** In 29 of 64 lookups, the last-answer-only update produced no executable first action. All 29 contained search or checking language and six contained a visible tool-call marker. Seven included language suggestive of results despite no completed function. It matched R3's 52/64 on both orders of supplied records. The [visible text checks](signals.json) are lexical diagnostics and cannot determine the internal cause. This is a failure of this particular final-only objective, budget and export. It does not show that all answer-only training causes tool loss.

## How much better were the teachers?

The short answer depends on the task and scoring rule. The untouched local student scored 29/64 under a strict single-call test on the teaching material. The four-teacher union covered 29 decisions the student missed. The student had one success none of the teachers produced. Of the 51 teacher source queries used in the initial demonstrations, 23 were on original-model failures. A manually authored checked query filled each remaining starting case.

| Candidate | Strict accepted | Candidate passed, student missed | Student passed, candidate missed | Selected queries |
|---|---:|---:|---:|---:|
| DeepSeek V4 Pro | 35/64 | 11 | 5 | 13 |
| DeepSeek Flash | 27/64 | 8 | 10 | 13 |
| Qwen3 4B Instruct | 35/64 | 12 | 6 | 13 |
| Ministral 3B Instruct | 47/64 | 24 | 6 | 12 |

The strict rule excluded multi-call trajectories and the local and hosted budgets differed. This table identifies complementary examples for this particular contract. On all 64 teaching questions R3 reached 44/64, gaining 17 and losing two relative to the original. Twelve of the 23 selected teacher-query cases the original missed were recovered. This is **in-sample**. The other training examples overlap and the checkpoint was fit jointly. A recovery cannot be causally assigned to an individual teacher. See [teacher overlap](teacher-overlap.json) and [eligibility and costs](teachers.md).


## Does this survive the Desktop agent?

We also repeated five [previously exposed Desktop projects](app-plan.json) with the native agent at Extra High, using empty test profiles, simulated public pages and real files in dedicated test folders. The original earned 3/5 in 206.8 seconds with 27 tool operations. R3 earned 5/5 in 177.2 seconds with 26 operations. Neither workflow received the answers or any new advice during the run. [Agent outcomes](app-results.json)

| Desktop task | Original | R3 |
|---|---|---|
| Registration deadline | permission · 50.4 s | Pass · 63.3 s |
| Bus stop and stale note | deadline · 90.0 s | Pass · 55.0 s |
| Family rate | Pass · 13.8 s | Pass · 15.5 s |
| Signed filing handover | Pass · 24.2 s | Pass · 19.4 s |
| One-file product edit | Pass · 28.4 s | Pass · 24.0 s |

R3 found the right registration cutoff. It also searched the local notes three times first. On the second task it selected the public source first, reconciled the older note correctly, and still spent time on follow-up searches after it had the decisive evidence. The original reached the source but timed out. It had passed this very same bus-stop task in the prior R2 study. These five repeated cases are a check of compatibility and variability. They do not establish a new five-project estimate of general ability.

## Deployment decision

Keep the original SC117 as the ordinary profile. R3 is ready for opt-in trials. The experiment used no rented hardware and cost approximately $0.14 in hosted tokens at the [published peak rates](https://api-docs.deepseek.com/quick_start/pricing/). The immediate account balance readings changed by $0.03. They do not establish the final bill. The [postflight receipt](postflight.json) checks the two original shards, the daily profile, the sealed archive and restoration of local serving.

For the next learning comparison, give the student the same correctly obtained record, then vary which source arrives last independently of which one governs. Include a binding revision, an irrelevant lookup and a request for which the first record really is sufficient. Compare training to select the first source, training after the second observation, and their combination. Hold target-token exposure and optimizer updates constant where possible. Preserve supported initiative and honest uncertainty. Extend to different tools and independently authored projects before deploying.

The higher-precision path is reusable while the trainable suffix stays above the edited blocks. Going deeper would require a new capture boundary, checks on every newly included layer and a memory plan. This study did not train lower blocks, rerun long-context retention or measure a laptop or flagship model. No human preference label was manufactured.

Uses RustingStrata by Vasyl Trefilov.
