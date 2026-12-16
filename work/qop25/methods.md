# How we tested the value of an extra assessment

December 15, 2026 · Qwen Code Desktop on an 8 GB RTX 4060 · Local, synthetic tasks

## Primary comparison

The [registered design](../../outputs/Qwen4-selective-assessment/protocol.json) froze the [inputs](../../outputs/Qwen4-selective-assessment/jobs.json), [keys](../../outputs/Qwen4-selective-assessment/criteria.json), driver, selector, prior software hashes, ordering and decision rule before sampling. Sixteen new projects use four formats. Four ask a straightforward question, four supply an optional search lead, four do not establish a requested fact, and four change an authority or a user instruction. Two projects require two turns. These are new questions within familiar task types. Prior questions were screened for exact repeats. The archive for independent release evaluation remained closed.

Each fresh project ran in all four conditions. Four independent processes each took one project in each group. In each group each condition appears once in each position. Each of the twelve ordered pairs of different policies occurs once as immediate neighbors within a project across that group. This helps balance order without guaranteeing identical execution. The experiment used native Desktop agent sessions driven through the installed client backend and a local model gateway. A person did not operate the graphical interface.

The checkpoint is the original edited SC117 Qwen4-35B-A3B UD-IQ4_XS, with native eight-way routing and one shared expert. The instrumented engine used 963 GPU expert slots with a common numerical preload. It held the **identities** of GPU-resident experts fixed in the primary run. This still allows the model to select different experts by token. All sessions used the daily 4,096 MiB of parked history, 135,168 positions, Q8 KV, a 2,048-token chunk and MTP 1. The active slot was cleared between projects. A fresh call can still use the parked cache. The first user request was checked across arms. The gateway used direct mode for both the main requests and review. Native pre-gateway labels can differ. Temperature was zero, seed 407221 and the main generation allowance was 1,536 tokens per request.

The web-like tools return only prewritten local pages. Search can return the same page for several queries. Links and table headings survive the common structured reader. Those tools give the agent a real choice about which evidence to retrieve. They supply no live internet results. Project state, notes and permissions belong to disposable profiles. No hosted teacher or private user conversation took part.

## Four policies

| Code | What the interactive agent received |
|---|---|
| N | Ordinary continuation, no added message. |
| E | After a primary record was available, a second, separate request to the same checkpoint saw the latest user question and retrieved source records. One more review was allowed after a deferral and an increase in the number of records. |
| C | A reminder to finish if the requested facts were established, follow a specific new lead or state what remained unverified. No extra inference call. |
| S | At the same condition as C, one independent evidence assessment using the E reviewer. |

C and S both had a separate, earlier suggestion to look for public records after at least two completed model rounds without a source call. The implementation checks a short vocabulary in the prompt, plus time and history. It cannot infer public intent reliably. The suggestion expires after 50 seconds. This component gets a separate [offline stress test](../../outputs/Qwen4-selective-assessment/scope.json) and is disabled in the adaptive comparison.

The post-read signal requires a prior primary passage and either a source or discovery round that added no new records or links, or several documents with possible revision language. Intervention closes at 62 seconds. Each assessment has up to 384 output tokens. It gets no tools, grading key, prior argument or prior answer. Independent describes the context. It shares the student's weights and can share its mistakes. Only a completed suggestion with at least one URL and no unobserved URL gets forwarded. That check cannot verify that an answer is true. A deferral silently returns control to the agent and costs time. The interactive agent can ignore the suggestion and keep working. No path forces a final answer or grants write authority.

## What counts

The wall clock runs from submission through the response, permission request or deadline. The limit is 90 seconds per user turn. The harness allows 0.25 seconds for event delivery in its normal-finish check. A deadline is always a failure. The timer includes tools, review, input processing and generation. Unscored readiness messages, startup, between-job preparation and grading are separate. Jobs per minute equals 60 times the number of successful projects divided by elapsed seconds **including failures**. These rates describe interaction windows, independent of process launch and operator overhead.

A delivery requires the right conclusion, current scope, observed evidence, requested link or links, timely handoff and every turn in the project. A brief label on a time or link is allowed. The narrower supported grade also disallows unsupported extra assertions. Unblinded Codex review checks wording in addition to a mechanical screen. Supplied human preferences, blind votes and training rows added in this experiment all total zero. Engine records account for requests even if the client closed before receiving its last usage event. Repeated model inputs include cached prefixes. Summed input is not the length of a single conversation.

Time differences use the second policy minus the first. The [complete results](../../outputs/Qwen4-selective-assessment/results.json) include an omission of the largest single time saving per comparison, leave-one-process-out totals, tasks delivered by every policy, and paired resampling of 16 whole projects with replacement 10,000 times using seed 65173. The intervals are descriptive percentiles on **total** change for a study of this size. Shared templates and very few discordant cases limit inference. Triggered subsets are selected by the trajectory. They cannot by themselves assign causal credit to the reviewer.

## Follow-up controls

The [cache diagnostic](../../outputs/Qwen4-selective-assessment/reuse/protocol.json) uses six previously exposed requests from the earlier review study. At the first source passage, it records the natural continuation, a separate assessment and two identical-body controls. The active slot is erased before each control and each intervention between them. A simple cue and an available draft alternate order. Parked history stays enabled. We compare actual cache counts, fingerprints at the first generated position, action type, tool names and text. No proposed next action executes. An identical cache count alone cannot establish identical internal state.

The [adaptive check](../../outputs/Qwen4-selective-assessment/adaptive/protocol.json) was designed after the initial fixed-placement observations, then frozen before its own run. Eight further related cases each receive N and an identical baseline X, C and S. The early public redirect is disabled for all four. The order is balanced over two groups of four. A single warmed engine can now change expert residency between and within projects. Two cases specifically require a third document after a revision appears to settle the question. The repeat estimates ordinary variability. This second experiment changes both task mix and placement and removes the early prompt. It cannot measure the separate effect of any one of those changes.

After the primary results, we locked two exploratory tests. The [neutral-message control](../../outputs/Qwen4-selective-assessment/branches/protocol.json) uses the two known timeouts as diagnostic cases. It records the first eligible decision after stalled retrieval. Following an ordinary proposal and a separate assessment, the engine erases its active slot and repeats the previous actor request before each new proposal. This makes the cache count observable on the intervention itself. Two unchanged requests bracket a neutral host message, the reminder, and a candidate if available. Their order reverses on the second project. We do not execute any resulting proposal. The neutral text has no decision advice. Its token length and semantics can differ from those of the real cue, so this comparison tests only one specific alternative.

The [separate prediction](../../outputs/Qwen4-selective-assessment/adaptive/shadow-plan.json) narrows detection to stagnant source and link sets, ignoring revision language alone. It was fixed before the adaptive run, with the primary findings known. The evaluator checks the ordinary N and X trajectories for deadlines and for at least 25 tool calls or a timeout. It never inserts a message, prevents a tool or predicts a saved time. The paired attempts are correlated. Review the [flagged and missed cases](../../outputs/Qwen4-selective-assessment/adaptive/shadow.json) individually.

## Reproducibility

The public project history includes the primary design at **9204d8e**, the two principal controls at **cf6790a**, and the additional post hoc designs at **506043e**. The latter two were specified after some or all primary results were known and before their own GPU measurements. The published support grade is conservative. A source that reports a future decision supports describing the decision as pending in that account. An unrestricted claim about whether anyone has since published another announcement requires additional evidence. Human readers may read such statements as limited to the page. The main delivery count is independent of this choice.

Uses RustingStrata by Vasyl Trefilov.
