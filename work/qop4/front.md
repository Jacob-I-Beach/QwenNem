# Reasoning, expert count and the final answer on the 4060

December 12, 2026 · [Interactive results](../../outputs/Qwen4-reasoning-width/explorer.html) · [Optional five comparisons](../../outputs/Qwen4-reasoning-width/review.html) · Research kit *(separate artifact)* · [Master roadmap](../../outputs/local-AI-master-roadmap.md)

**Keep eight routed experts. Test constrained output on new projects before deploying it.** The strongest finding came from leaving the model free to reason, then restricting the final response to the field types the task required. Three previously unusable replies became correct deliveries. No first-pass successes were lost in this follow-up. We did not change the weights or the daily app.

## Why the format experiment changed my recommendation

The first eight-expert reasoning run completed 11 of 16 fresh tasks in 176.3 seconds. Repeating failed drafts after a check reached 13/16 in 235.0 seconds. Both extra successes were already correct on the first line of the ordinary response. That observation led to a separate experiment on the same exposed tasks.

On the 11 tasks with explicit delimited fields I sent the same tokenized requests again at eight experts. The inference engine received one additional rule describing the allowed output structure. For example, a crop requires four integers, and a survey requires a count followed by a fraction. The rules contain no numerical answers. For reasoning-enabled calls the engine waits for the thinking section to end before enforcing the allowed form. Each answer still has to pass the original independent grade.

| Same 11 tasks | Ordinary answer | Constrained answer | Ordinary time | Constrained time |
|---|---:|---:|---:|---:|
| Direct, thinking disabled | 2/11 | 2/11 | 58.3 s | 21.9 s |
| Extra High, 896-token thinking allowance | 7/11 | **10/11** | 118.5 s | **105.9 s** |

**The reasoning text fingerprints matched on every one of the 11 thinking-enabled pairs.** The corrected deliveries were the crop, the original eyewitness accounts and the survey fraction. All three already had the right values in the ordinary reply. Total generated tokens fell from 3,933 to 3,570. The 363-token reduction occurred with the same recorded reasoning. We cannot infer identical internal activations. The control changed the permitted final tokens and may change engine execution.

Turning off thinking and requiring well-shaped values left nine failures. One of those replies proposed a crop of 1696 by 954, with neither side divisible by 32. The shape of the answer could not enforce the geometry. The guided reasoning reply had the exact result, 3584 by 2016 with margins 224 and 504.

The secondary comparison had six unmodified repeats. Their final answers were identical, as were their three reasoning fingerprints. One ordinary schedule repeat ran 2.4 seconds faster than the first attempt. All guided measurements came after the first study. Treat the size of the timing improvement as provisional. The control also relies on an experimenter knowing which schema applies.

[Format protocol](../../outputs/Qwen4-reasoning-width/format/protocol.json) · [All guided and control pairs](../../outputs/Qwen4-reasoning-width/format/outcomes.json) · [Backend receipts](../../outputs/Qwen4-reasoning-width/format/receipts.json) · [Timing and grades](../../outputs/Qwen4-reasoning-width/format/results.json) · [Requests](../../outputs/Qwen4-reasoning-width/format/requests.json)

### How it would affect this task mix

Before the first guided request, I fixed two ways of combining the controls with the new calls. Both use ordinary eight-expert reasoning on the five tasks outside the grammar experiment. The guided route uses the constrained reasoning reply for every other task. The second route tries a constrained direct draft on the seven jobs with both checks and schemas, then calls guided reasoning on a rejection. It uses the stronger schedule and overlap checks described below. Only one of the seven fast attempts passed.

| Follow-up on the original 16 projects | Completed by 15 s | Completed by 30 s | Completed by 90 s | Total time | Correct per minute |
|---|---:|---:|---:|---:|---:|
| Ordinary reasoning at eight | 8 | 11 | 11 | 176.3 s | 3.74 |
| G8 · Guided reasoning where specified | **10** | **14** | **14** | **163.7 s** | **5.13** |
| C8 · Guided fast draft before selected checks | 9 | 14 | 14 | 173.5 s | 4.84 |

The observed 37% increase in correct jobs per minute for G8 includes a gain of three delivered responses and a total time reduction of about 7%. It is an **exploratory estimate** using eleven paired reruns and five unchanged calls, with no schema-selection or UI overhead. It is not an increase in the intrinsic reasoning score. Three positive differences and zero negative differences yield a descriptive two-sided sign-test probability of 0.25 on these projects. The cases were examined before choosing this intervention and the questions are related. No general performance claim follows.

The two remaining G8 misses concern the sample masses and the unobserved tank volume. The former is a real numerical miss. On the latter, Qwen correctly recognized that the volume was unknown but added speculative detail. A format rule alone cannot settle either.

[Combination plan](../../outputs/Qwen4-reasoning-width/format/recipe.json) · [Selected calls, costs and file effects](../../outputs/Qwen4-reasoning-width/format/policies.json)

## What to do next

**Try automatic selection on unopened projects.** Give the assistant ordinary requests with an explicit format, an implicit application requirement, a format mentioned only in a document, a change of format partway through a task, and everyday requests that should stay conversational. Include a field that is genuinely unknown. Compare ordinary eight, automatically selected output constraints, and a separately labeled experimenter-selected upper bound. Allow a clear missing-data response where appropriate. Measure mistaken constraints, invented fields, omitted caveats, premature actions, time to the checked result and whether the user would keep the reply. Charge any model call needed to select a schema.

Use content checks in addition to output structure. Promote the typed schedule verifier only for complete inputs matching its contract. Test how it handles absent or ambiguous constraints. Keep the sediment calculation as a candidate for a verified teacher lesson, and the schedule as a retention case. Each remains in development. A successful skill should transfer to another source and an unseen task.

[Teaching records and counterexamples](../../outputs/Qwen4-reasoning-width/development.json) · [Optional human comparisons](../../outputs/Qwen4-reasoning-width/review.html) · [Review key for later use](../../outputs/Qwen4-reasoning-width/review-key.json) · [Earlier router study](../../outputs/Qwen4-routing-observer/report.md)
