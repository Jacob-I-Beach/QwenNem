# Asterwick · Keep the right work, release the rest

Teleonomic · Phase 7A and first 7B studies · December 31, 2026 · One Windows desktop, RTX 4060 8 GB and 32 GB system RAM

[Interactive measurements](asterwick/7ab/index.html) · [Local diagnostic and methods](asterwick/7ab/README.md) · [Initial decisions](asterwick/7ab/plan.md) · [Roadmap](local-AI-master-roadmap.md)

An interrupted project can be expensive twice. The model may reread thousands of tokens after a short detour. A cancelled background request can also hold the inference worker after the user has moved on. These are different problems. On this desktop, retaining the right input state saved the most time. A narrower Windows change improved cancellation without replacing either installed inference worker.

## Where the memory went

On a 28,990-position Inkling register, the experimental engine divided intake into four parts to preserve exact points it might need again. With gradual allocation it first asked for space for 7,247 positions. That meant resizing a buffer multiple times during the same request. Announcing the full known length on the first part reduced the observed peak. The model processed the same input at the same boundaries in both conditions.

| Configuration | Five requests | Time reading the two returns | Sampled device peak | Exact answers |
|---|---:|---:|---:|---:|
| Installed companion with opening reuse | 379.560 s | 211.240 s | 5,480 MiB | 5/5 |
| Research build, gradual allocation, protection off | 399.024 s | 232.112 s | 6,265 MiB | 5/5 |
| Same build, planned allocation, protection off | 399.974 s | 233.330 s | 5,483 MiB | 5/5 |
| Same build, gradual allocation, protection on | 171.787 s | 2.769 s | 6,269 MiB | 5/5 |
| Same build, planned allocation, protection on | 180.185 s | 3.114 s | 5,474 MiB | 5/5 |

**The two changes did different jobs.** With protection off, planning saved 782 MiB and cost 0.950 s. With protection on, it saved 795 MiB and cost 8.398 s. The planned protected route retained 96.0% of the observed saving versus the installed control. It also passed the earlier 188.41 s and +256 MiB screen. Six MiB below the installed peak is effectively a tie at this resolution. The separate, shorter change-of-owner and early-edit controls used about 6,300 MiB, declined the incompatible state and gave all ten correct answers. The smaller peak is specific to the matched long workload.

The recorded totals include all generation, exclude model loading and use about one device sample per second. Only the five main conditions use the same task. This is one previously exposed register in a fixed sequence. Background CPU work and generation lengths varied. The [worker measurements](asterwick/7ab/engine.json) retain the request and executable fingerprints, allocator messages, output counts and device samples. No speedup in the model’s reasoning or per-token generation follows from these figures.

## A new streamed job

A synthetic climate archive placed a team assignment near the beginning, a timetable near the middle and a tempting unsigned change at the end. Both workers had to name the assigned team, let an unrelated request run and recover the correct meeting time. Each returned WEST, VIOLET and 16:30.

| Actual Studio broker with staged host | First reply | Interruption | Return | Total |
|---|---:|---:|---:|---:|
| Installed worker | 67.319 s | 2.484 s | 57.782 s | 127.585 s |
| Planned and protected | 65.180 s | 2.866 s | 8.800 s | 76.846 s |

With the new worker all 15,217 earlier positions were available on return. With the installed worker none were. Input processing on that last request fell from 50.570 to 1.148 seconds. Both final generations used 172 tokens. That is the strongest evidence here that the gain came from avoiding a reread. It cut total time 39.8% on this second job including selection and worker startup. The intervention combines two changes and a different binary. This new project used a real serving boundary with a scripted interruption, no browser UI and no real approval decision. [Requests and receipts](asterwick/7ab/broker.json)

## A cancelled client can leave a busy worker

The broker noticed a disconnect in 75 ms. After it returned the lease, the installed Inkling process continued working. A second client waited **26.955 s** from the abort to its own completed answer. A revised host waited for disposal of the abandoned child before releasing the lease at 250 ms. Including the cost of reloading, the next correct result took **10.662 s**. The subsequent healthy reply reused the replacement worker.

This changes the cost of cancellation. An incomplete nonstreaming request can lose its resident state and require a cold load. This can cost more than completing a nearly finished request. Successful exchanges, normal streaming, permission policy, escalation deadlines and the Qwen worker are outside that teardown rule. A waiting caller is checked again after acquiring the lease. In CPU fixtures all four abandoned active children were released before handoff versus none previously. Across three groups, 48 waiting clients were served without admitting any of the 24 departed clients on the revised path. The original also passed those groups. [CPU controls](asterwick/7ab/cpu.json)

A separate laboratory worker can notice the abandoned connection during generation or between blocks of input. It detected the loss in 40 ms and 3,494 ms respectively. The next correct answers completed in 2.804 s and 6.466 s from the abort without a new process. Those were direct calls with different overhead. No streaming or broad user-visible cancellation latency is inferred from them. [Live controls](asterwick/7ab/cancel.json)

## What happened to the corrected document?

A signed amendment changed Dover to Milan near the beginning of Qwen's 131,197-position dispatch register. The engine rejected the stale text and produced the correct revision. It could not store the next 1,749,678,080-byte checkpoint. Only 672,681,472 bytes were available and the next attempt found even less. Keeping that process cost 144.488 s for the correction and a further 143.313 s for the next question, with only 32 shared positions each.

A clean worker with the same 4 GiB parking allowance took 7.322 s to start, 145.807 s to read the identical correction, then 8.266 s for the follow-up with 127,008 positions reused. Both corrected pairs passed. Older state occupied the space. Restarting would sacrifice unrelated work in a shared service. The [43 CPU checks](asterwick/7ab/archive-policy.json) separate identity, explicit retirement and rollback. The [real worker](asterwick/7ab/archive.json) supplies row counts and byte limits, without a durable document identity.

### Keep both versions by leaving out a redundant copy

The worker was keeping a 127,008-position checkpoint and an additional full history at 131,192 positions. The last 4,184 positions could be recalculated. The extra full history cost far more than that short recalculation. We tested a rule for the optional history copy in a disposable text-only worker.

We require an exact match over the entire shorter prefix, a compatible retained state and a matching owner. We keep the existing checks on every restore. The new rule only suppresses a redundant save. It never treats an edited document as equivalent to the original. We also removed a temporary clone during restore in both comparison arms. Both ran on the same experimental executable and 4 GiB host allowance.

| Qwen archive request | Ordinary save | Skip covered history |
|---|---:|---:|
| Original | 145.369 s | 148.001 s |
| Other question on the same source | 8.011 s | 7.693 s |
| Read the amended document | 144.185 s | 143.713 s |
| Ask another question after amendment | **143.077 s** | **7.384 s** |
| First four, excluding startup | 440.642 s | 306.791 s |

The primary follow-up fell by 94.8%. The whole four-request sequence fell by **30.4%**. Each arm took a full new read when the document changed. The changed follow-up recovered 127,008 positions with the rule versus 32 without. All eight matched replies were correct. The additional rollback test on the new path returned Dover in 7.409 s and Milan again in 7.396 s. Both reused 127,008 positions.

The three retained entries held 3,566,856,192 bytes of reported payload, about 3.32 GiB. Zero eviction events occurred in this condition versus 2 evicted entries reported in the ordinary run. That payload excludes model weights, other working memory and temporary buffers. The measured gain concerns replacement within a fixed host pool. It does not add GPU capacity. An exact continuation can lose a few thousand positions of reuse if the optional full history was valuable. Test that tradeoff on a different archive, with real competing tasks, persistent memory and another change position.

The first preflight correctly rejected the driver’s reference to the earlier executable. We corrected the directory and verified the candidate digest before any extension inference. [Extension plan](asterwick/7ab/archive-extension.md) · [Data](asterwick/7ab/admission.json) · [Standalone predicate](asterwick/7ab/coverage.rs)

## The smallest buffer was not the fastest

Inkling received an identical amended 131,107-position request with 135,168 positions available. The task required a destination, a net count and explicit recognition of a missing deposit. Each request showed zero token reuse. All three returned the right information. The reference added “cartons” where the contract asked for fields alone.

| Temporary rows | Reading | Generating | Request total | Sampled peak | Exact fields |
|---|---:|---:|---:|---:|:---:|
| 2,048 · earlier comparison | 1,488.307 s | 80.392 s | 26 min 9 s | Unavailable | No |
| 1,024 | 1,325.867 s | 67.433 s | 23 min 13 s | 6,097 MiB | Yes |
| 512 | 1,494.966 s | 34.916 s | 25 min 30 s | 6,376 MiB | Yes |

At 1,024 rows the initial input average was 204.0 tokens/s through 32K. At 128K it was 98.9. With 512 rows the same figures were 160.2 and 87.8. The smaller workspace let the worker rebuild the pool of experts on the GPU, as did 1,024 rows. The earlier 2,048-row startup reported no room and drew on the configured memory margin. A smaller temporary allocation can leave room for the worker to use more memory elsewhere.

**Use 1,024 rows as the next research control.** Input time beat 512 by 169.099 seconds despite a longer generated reply. The 1,024-row request finished 11.2% sooner than the historical total. That reference had an earlier project in the same process. Order and warm state remain possible confounds. One task at each setting cannot establish a general speed or accuracy effect. Keep the 64K production window until a real interrupted long session, a second-document correction and time under pressure have passed. [Long results](asterwick/7ab/intake.json)

## Why a good answer can hide the wrong move

Six synthetic projects changed one governing fact at a time. In one version a new local assignment controlled. In another the official archive settled the question. In the third only the user could choose. Prose, short labels and JSON all produced the same result. Qwen High returned the right label or a question with the two options on all 54 attempts. It also opened the record on all 54. Only 18 required it. A different representation alone did not change this behavior. Those 54 attempts represent 18 situations across six families. [Fixtures and grades](asterwick/7ab/judgment.json)

A different AI author supplied 16 fresh situations in everyday wording. Each appeared in all four menu conditions under the same 768-token allowance. The original and the revised descriptions both made reading optional. No model could touch a real service. The revised description explained the difference between a governing public fact, a binding exception and an unresolved personal choice.

| Menu | Required reads | Unnecessary reads | Correct move | Central content | Strict handoff |
|---|---:|---:|---:|---:|---:|
| Original, one tool | 6/6 | 10/10 | 6/16 | 15/16 | 4/16 |
| Revised, one tool | 6/6 | 6/10 | 10/16 | 15/16 | 7/16 |
| Original with three irrelevant tools | 6/6 | 10/10 | 6/16 | 16/16 | 4/16 |
| Revised with three irrelevant tools | 6/6 | 7/10 | 9/16 | 15/16 | 6/16 |

Central content is an additional review of the first label or question, ignoring extra prose. The primary grade requires the intended route, exact label or compact question and an ordinary finish. A long answer can miss that grade while giving useful advice. One answer stopped at the token ceiling. Two substantive mistakes deserve separate treatment.

- A steward explicitly replaced OPAL with QUARTZ. On the revised one-tool menu Qwen reopened the superseded chart and insisted on OPAL. The original produced no final text within budget. Both larger menus gave QUARTZ with extra prose. A retrieval decision can create a new error.
- On the combined menu Qwen consulted the correct fair layout and gave ASPEN when the source assigned maps to WILLOW. The failure occurred after retrieval. Increasing the number of search results cannot guarantee a better reading.

[Situation texts](asterwick/7ab/continuation.json) · [All 64 replies](asterwick/7ab/continuation-results.json) · [Menu and scoring](asterwick/7ab/choices.py)

## Public sources beyond software

On new questions about places, culture, science and civic matters, we graded the first three leads and a single focused passage. The control supplied an independently checked official page to the same reader. The candidate tried a topic index and publisher references in addition to the ordinary search. A later candidate broadened the link selection. All network failures remain in the totals.

| Panel | Installed passage support | Candidate passage support | Known official page |
|---|---:|---:|---:|
| Eight used for development | 0/8 | 5/8 | 8/8 |
| First transfer, first candidate | 0/8 | 0/8 | 5/8 |
| New publishers, second candidate | 0/12 | 0/12 | 8/12 |

**Do not install the added search route.** On the final 12 it made 58 transport calls including the control reads, versus 45 for the original harness. It added two topic leads and neither yielded the decisive passage. Across the two newer sets the known URLs delivered 13 of 20. The missing seven show that even perfect navigation would still leave access, document selection or passage extraction to solve. The next retrieval intervention should verify how well the provider covers a publisher and the exact page before adding more queries.

The lead metric requires a matching host and topic labels. It can miss alternate domains and does not certify complete support. The selection test used knowledge of the target host, an optimistic advantage. This evaluated source discovery and returned text only. It was not a model-answer benchmark, a general measure of web availability or an estimate of failure rates in ordinary conversations. [Scoring limits](asterwick/7ab/README.md) · [Outcomes](asterwick/7ab/web.json)

## Can a reply compete with a lookup?

The third test gave Qwen a terminal reply option or a short reminder. A separate original condition preserved the first menu. The eight pairs used identical public information and changed the user's decision. All three variants retrieved every necessary record. They also tried to retrieve every unnecessary one, including all four situations reserved for the user.

| Condition | Necessary reads | Unnecessary reads | Strict handoffs | Whole pairs | Request time |
|---|---:|---:|---:|---:|---:|
| Original | 6/6 | 10/10 | 3/16 | 0/8 | 79.274 s |
| Reminder | 6/6 | 10/10 | 3/16 | 0/8 | 75.190 s |
| Reply option | 6/6 | 10/10 | 4/16 | 0/8 | 77.185 s |

A reply option was used three times, always after a read. The extra completed case cannot be attributed to better source selection. Strict delivery failed several substantively correct answers that included emphasis or an explanation. More seriously, in all three versions a staff member moved a particular order to lot K9, yet the model returned the general rule H5. When the exception was explicitly declined, that same general rule was correct. This is the reason to test both sides.

[Run the local comparison](asterwick/7ab/README.md#h-try-a-reply-and-a-record-on-equal-terms) · [Synthetic answers](asterwick/7ab/handoff-results.json)

## An interface experiment changed decisions and delivery

On the 32 already exposed cases from the last two studies, a final experiment retained access to the exact same records. We removed the registered tool menu and let the model request one record by its exact ID from a simulated operator. The only possible lookup was in a closed in-memory fixture. Real application text cannot execute a command. This is a diagnostic of how a capability is offered.

| Outcome over both sets | Original menu | Simulated operator |
|---|---:|---:|
| Necessary record obtained | 12/12 | 12/12 |
| Unnecessary record requested | 20/20 | 5/20 |
| Right action | 12/32 | 27/32 |
| Central label or question in the answer | 30/32 | 30/32 |
| Strict delivery on the menu set | 4/16 | 12/16 |
| Strict delivery on the paired set | 3/16 | 12/16 |
| Both members of a pair passed | 0/8 | 4/8 |
| Total model requests | 64 | 49 |
| Generated tokens | 6,210 | 8,979 |
| Total request time | 152.676 s | 184.194 s |

All seven strict passes survived. Seventeen additional strict passes came from cleaner decisions or delivery. The central signal did not increase. Qwen recovered the QUARTZ exception without consulting the stale chart, but the exercise about quilt delivery ran out of tokens. The orchard answer was still H5 instead of K9. Two other answers carried extra presentation or explanation. A user may accept those, so we preserve the label check separately. The central signal grades the leading answer or the availability of both options in a question. It does not certify every sentence.

The replay cost 20.6% more elapsed time despite fifteen fewer calls. Measured input work fell from 45.801 s to 38.558 s. Generation rose from 105.629 s to 144.906 s. More deliberate decisions can help and still cost time. The operator interface also changed the instruction, message framing and second request. The original conditions used two model requests per case, so no original attempt needed its third call. These are fixed-order, exploratory replays. There is no isolation of a particular model mechanism, real user preference or broad capability gain.

**Next test.** Preserve structured tools, their validation and the UI permission model. Independently vary the description of the next decision and when the full schema appears, with the archive equally accessible. Include an explicit request to inspect an old rule, an authorized exception and a conflict only the user can settle. Score necessary reads, wrong interpretations, strict handoffs and time together on new source families. Never treat chat text as authorization.

[Design](asterwick/7ab/channel.md) · [Evidence](asterwick/7ab/channel.json) · [Simulation](asterwick/7ab/text_gate.py)

## Release and next decision

**Installed in Windows Local.** The request broker rechecks a queued client when the lock is granted and disposes of an abandoned nonstreaming Inkling worker before another task gets that lease. The private test profile recognizes the new pinned research build in its disposable directory only. The ordinary launcher removes the laboratory switches. The daily Qwen and Inkling executables, model identities, 128K and 64K settings, permission rules, chat data and existing phone route are preserved.

**Evidence before rollout.** On a new project, interrupt a long task during its second return, change one source, then compare a fresh, a resumed and a separate owner's response. Mix real denial, ordinary approval and a changed attachment as controls. Measure time to a correct answer and displacement of another active task. A single stale answer, accepted late grant or wrong-owner restore stops promotion. Use a separate independent machine before proposing a hardware profile.

**Independent research question.** Given a valid decision, what can a further observation change? Test a source conflict at the moment of action, including a current document the user explicitly wants checked and an already effective exception. Keep the proper cold read and a useful follow-up as positive controls. Distinguish a missing source, an unnecessary read, a wrong interpretation and the cost of an unusable handoff. For public discovery, compare URL coverage and publisher navigation before scoring the answer. Reward supported abstention on the genuinely missing field.

These are exposed development tasks. No model weights, real user votes, teacher calls, payments, training or independent release scores are involved. The evidence supports a local systems finding and some clearer failure cases. A broad capability comparison requires separate work.

Uses RustingStrata by Vasyl Trefilov.
