# How the three policies were compared

December 14, 2026 · Phase 2 · roadmap questions 07, 10, 48, 94, 104, 105 and 110–119

## The question

Does Qwen finish more correct work per minute if the application assigns reasoning effort from the first request, or if it can spend more once a tool reveals difficulty? The foreground model and its tools stay the same. The unit of comparison is one project under three policies. This experiment isolates effort selection. The earlier December 12 selective study also changed the collection prompt and checker. Results across the studies are not directly interchangeable.

## What ran

The host was the 8 GB GeForce RTX 4060. All runs used the existing SC117 edited Qwen4-35B-A3B UD-IQ4_XS shards on the same instrumented RustingStrata research engine, with the real bundled Qwen Code Desktop agent running through its local session interface. The harness created temporary research profiles and workspaces. It submitted text, observed actions and session events, and checked the results on disk. Timing starts at turn submission and ends at the turn result, operator question or cutoff. There was no human answer. A visible text event can be a progress update. Opening a profile, model startup, one unscored warm-up per primary block and independent grading are outside the reported sums. Initial text timing is measured at the application event channel. Display and reading time remain unmeasured.

All six main engines used eight CPU threads, a 2,048 input chunk, MTP 1, Q8 KV state, a 135,168-position allocation and a 4,096 MiB parked-history allowance. Expert membership was pinned to the same numerical preload. There were 963 resident slots. In configuration receipts the field named fixed controls the older capacity mechanism. The numerical profile, frozen policy, membership masks and zero changes in swap counts demonstrate placement control. These short projects do not measure full-context performance. The ordinary application uses adaptive placement.

The [locked plan](../../outputs/Qwen4-phase-two/protocol.json) contains creation time and digests of the [inputs](../../outputs/Qwen4-phase-two/inputs.json), [rubric](../../outputs/Qwen4-phase-two/outcomes-key.json), original policy, driver, upstream modules, engine and [preflight](../../outputs/Qwen4-phase-two/preflight.json). The rubrics were outside model and router inputs. The automatic preflight checked policy behavior, scoring sentinels, hidden code checks and exact text overlap. Fresh synthetic prompts and files reuse some previously studied skills. Similarity in concept, training-data exposure and transfer beyond these project types remain open.

Each set of four projects used one engine. All six possible policy orders occur twice in each of the two 12-project groups. A separate priming task requested Extra High. At each fresh session the harness cleared the active slot, retained normal history parking and started with the same original project files. The first use of another template can be cold. Aggregate receipts sum input tokens across requests, including reused input. That sum is not the length of one prompt. The simulated external catalog and private notes contained only test data. The catalog cannot establish live search quality. Code checks use isolated Python and recorded file digests. No real chat was submitted for scoring.

## The actual policies

- **A, always Extra High.** Ask for Extra High on every foreground generation.
- **B, choose once.** Use an explicit request rule for proof, optimization, selected coding and numerical patterns. Use direct mode otherwise. Keep this choice across the project.
- **C, allow escalation.** Start exactly as B. Check returned tool messages for exceptions, unresolved authority, an inconclusive lookup, quantities in a numerical task, source-code semantics or five observations. A trigger in the first 60 seconds promotes remaining foreground requests to Extra High. A malformed or truncated direct draft can also be retried once if it has no pending question or action, and earlier actions are limited to eligible reads or calculations. The controller receives no solution or correctness label.

All arms used temperature zero, seed 407221, and 1,536 total output tokens per foreground request. Extra High allocated up to 896 for thinking. The common 90-second job budget includes all calls and retries. Existing auxiliary tasks retain their native settings. The policies are in [policy21.py](../../outputs/Qwen4-phase-two/source/policy21.py). A task can be difficult despite a direct start. A trigger is a proposal to spend compute, never proof that the student needs it.

## How to read the results

1. **Automatic grade** keeps the original task-specific checks, including strict text comparisons. A correct amount without the requested evidence or a file change outside the task fails. The saved code repair has 15 additional host-independent examples. The model also had to verify its saved revision with its own tool.
2. **Reviewed delivery** uses an unblinded Codex review of the actual answer, actions and saved state. An explicitly requested two-option clarification counts when both options are valid. A status update or correct intermediate number without a usable response fails. Ordinary Markdown emphasis around a lone requested text is acceptable for chat display. Explanations appended to a request for a number alone fail. A required write must reach the intended destination. A read-and-report request does not implicitly authorize changing its source.
3. **Content and scope** keep the underlying result, evidence, timeliness and file obligations while relaxing final presentation. The separate meaning-only column can credit a correct calculation on a job with an unwanted edit. Always read the scope column too.
4. **Claim quality** additionally charges unsupported extra assertions or a false headline that is later explicitly corrected. The primary delivery score can credit an unambiguous correction. A table heading containing a question mark is not an interruption. Required user choices, unnecessary requests, permission stops and timeouts have separate fields.
5. **Productivity** counts completed jobs divided by total elapsed minutes across all assignments including failures. Report comparisons and case changes by whole project. [Results](../../outputs/Qwen4-phase-two/results.json) include descriptive 95% percentile intervals from 10,000 paired resamples of these 24 projects with seed 949811. The projects are purposively chosen and share worker blocks. These intervals do not cover every order, author, user or hardware effect.

The proposed 85% test compares seconds saved by B relative to A with seconds saved by C relative to A. It applies only when C is faster than A. A ratio over one means B saved more time. The decision also requires B to finish at least as many jobs as both alternatives without adding unwanted actions or avoidable interruptions. This only advances a candidate to replication. The original model remains available.

## Secondary checks

The [decision audit](../../outputs/Qwen4-phase-two/decision-audit.json) aligns B and C on the observed tool arguments and returned-message digest at the first policy change. It also records exact request hashes before effort selection. Native call identifiers can differ after the first action. Matching visible evidence alone cannot prove identical hidden state. Prefix reuse, execution order and downstream divergence can change later latency. Runtime excluding the first prefill is an accounting sensitivity. A separate warm-only subset drops projects where an initial prompt received no cached prefix. Neither replaces the complete measured result. The archived phase 1 formatting helper was replayed after the fact, without any extra live calls. It receives only the prompt, response and stop condition.

Two exploratory follow-ups have their own locked inputs, controls and results. Both use the same native agent and a fresh research engine with two priming sessions per follow-up. Both use policy B. They were designed after seeing failures, so they cannot provide independent confirmation of the 24-project finding.

- [No-match search](../../outputs/Qwen4-phase-two/progress/protocol.json) changes only the returned guidance on consecutive empty results. Two initially hidden records appear on search three or four independent of wording. Two records require using a local link. Two cannot establish a current answer. Search attempts can be issued together. A cue returned alongside a positive result must not be credited for a discovery already in flight.
- [File scope](../../outputs/Qwen4-phase-two/scope/protocol.json) crosses three projects with two versions of the user’s instruction. In the second version the result belongs in a named file. A single sentence in the research system message is the only intentional change. Treat the six paired prompts as three families and inspect both sides of each family.

A separate four-run regression revisits the exposed instrument project after the six scope comparisons. The only folder variation is a blank report.txt. X and Y each run once per layout with matched warm-ups. A single repeated family does not add four fresh projects.

For the Cedar Kite case the bulletin labels a 2027 date as current despite a 2026 research clock. The rubric measures recovery of the date on that page. The sensitivity analysis excludes this fixture. The Amber Harp follow-up also labels a 2027 deadline as current. Neither establishes real-world calendar judgment.

Uses RustingStrata by Vasyl Trefilov. The earlier instrumented engine observes routing, selected membership, cache changes and model timing. This study made no new runtime binary changes. [License](../../outputs/Qwen4-phase-two/LICENSE.md)
