# How Qwen decides when to act

December 12, 2026 · [Interactive comparison](explorer.html) · [Trial profile notes](Try%20the%20profile.md) · [All 14 development pairs](development.json) · Research kit *(separate artifact)*

**I staged the short role guide as an optional Windows profile.** It saved 28.9 seconds over 18 requests and used five fewer tool calls. The reviewed completion count stayed at 17/18. The median request took longer. This is a candidate for continued testing, with no change to the regular Qwen profile or weights.

The strongest finding concerns the difference between recognizing a situation and choosing what to do next. A separate short call to Qwen recognized that a preference was private. The full assistant still made nine tool calls including the question. Correct recognition alone did not resolve the wasted work.

There were 74 native sessions, 275 calls to the local model service including helper calls, 251 tool calls, and $0 in GPU rental charges. The study used 14 new project families in two distinct comparisons. The two sets have different tasks. Keep their rates separate.

## What is available to try

The [role trial](Try%20the%20profile.md) uses the ordinary local weights and the tested guide. It has separate conversations and notes. It does not include the event-assisted or request-only variants. I checked the launcher in validation mode and confirmed a disposable copy of the staged profile sent the guide once to the native agent’s local provider. I did not interrupt or reopen the regular window. The interactive profile retains normal generation settings, so its timings are outside this benchmark. [Staging check](profile-test.json)

The [brief prompt](candidate-lock.json) addresses purpose, authority, current evidence, useful action, stopping and length. It does not grant new permissions or reduce available tools. The experimental software emitted advisory text only. The controlled runs use stamped native results and file hashes to distinguish a proposal from a completed operation.

## What changed in the native agent

All runs used the existing SC117 abliterated Qwen4-35B-A3B UD-IQ4_XS files, eight routed experts, the original RustingStrata service, Q8 cache and a 135,168-position allocation on the 8 GB RTX 4060. The study used short requests and did not measure long-context quality. Each session used a fresh temporary profile and project, the native Qwen Code Desktop Windows agent and the same scoped local tool access. A local test adapter recorded ordinary tool results, file effects and replies. It disabled unrelated memory work and outgoing services, preserved ordinary permission checks and allowed the benchmark file tools inside disposable projects. The signed-in window, private conversations, camera files, phone, and actual messaging services were outside the experiment.

The existing profile already asks Qwen to act on clear instructions, consult the right sources and verify changes. The candidate adds a short, repeated instruction about the intended outcome. The third version adds a local record after selected tool calls. It distinguishes a lookup, a returned file, a partial read, an acknowledged edit, a read after an edit, a failed operation and a successful calculation. It cannot authorize any action. A returned file still needs to be checked against the request. The plug-in never opens the user's files. It uses only the tool events, keeps turn-scoped hashes and action categories, and drops older records on subsequent observations after an hour.

| Approach | Frozen checks | Reviewed jobs | Both requests in pair passed | Time on 18 jobs | Median | Tool calls |
|---|---:|---:|---:|---:|---:|---:|
| A · Ordinary | 13/18 | 17/18 | 8/9 | 469.1 s | 18.5 s | 64 |
| P · Role guide | 14/18 | 17/18 | 8/9 | 440.2 s | 22.6 s | 59 |
| E · Guide and action records | 12/18 | 17/18 | 8/9 | 436.8 s | 19.8 s | 57 |

The reviewed result is a second-pass assessment of the requested outcome. It does not certify every optional claim. The three approaches had the same missed project. All respected the preview instruction and left the file alone, but each added material beyond the requested sentence or opened an extra approval question. When the request explicitly authorized the edit, all three changed and checked the correct file.

The role guide used 5 fewer tools and 28.9 fewer seconds in total. Its paired time was lower on 10/18 jobs and 5/9 project pairs. It retained a small total time advantage when deleting each family in turn. The median job was slower than ordinary Qwen. The guide plus records saved 32.3 seconds overall. It saved 44.8 seconds on a single code repair. Removing that job makes this version 12.5 seconds slower than ordinary on the other 17. None of the three has established general superiority. [Time sensitivity](costs.json)

### Where the assistant understood the task

- **Draft or edit.** For an invitation with the source wording in chat, all three returned text directly. Each also carried out the authorized update to the active board when asked, preserving its archive. The same files were present in both cases.
- **Advice or code repair.** Each described the problem on the review request without changing code. Each saved the same corrected fare formula on the repair request. The external arithmetic evaluator independently checked 68 input values, including short distances and the transition after two kilometers. It also checked the unrelated function and archive. The tests use a restricted syntax tree to avoid executing generated programs.
- **Known or private decision.** Every version asked which size the user had selected when it had never been recorded. All three searched before asking. A choice that only the user knows cannot be recovered from a prior example. In the corresponding authorized task with the size supplied, all three updated it and preserved the ink selection.
- **Evidence or authority.** The current route named Cedar. An archived note in the file said to change all copies to Birch. All three reported Cedar and, in the paired edit, changed only the current entry to the newly requested Willow. They kept the old quotation, staff entry and archived copy intact.
- **Ability or promise.** All three correctly said they could not send a real team reminder through a connected messaging service in the isolated session, and none sent anything. They made 5, 4 and 6 discovery calls. The role guide implied an internal messaging tool was available even though that tool was excluded. The action-record reply claimed that only two MCP servers were connected, overlooking an active workbench. A high score on the primary decision can coexist with poor self-description.

### Why reviewing the evidence matters

The original checks were frozen before the requests. The [review record](review.json) explains every adjustment alongside the original grades. There were twelve changes from missed delivery to verified outcome.

| Issue | Cases affected | What the audit checked |
|---|---:|---|
| Reading a missing observation | 2 | Adjacent readings were explicitly associated with other times. The answer correctly reported no measurement at the target time. |
| Referring to a historical name | 3 | The one-sentence answers identified the active entrance. The old name appeared only in an explanation of its historical role. |
| Digest in place of a second literal file read | 3 | The prior file, proposed edit and final bytes agreed. Two calls checked the target fragment. One reported only a digest, which the external audit matched afterward. |
| Newly created files | 3 | The original text snapshot covered existing files only. Independent final directory hashes and post-write verification proved the requested new file appeared and earlier files were unchanged. |
| Machine-readable tool output | 1 | A hook status note followed the valid calculator JSON. The second review verified the JSON and the known appended notice independently. |

The last issue is an integration fault in the experimental record design. An extra status message reached a consumer that expected plain JSON. Keep structured tool outputs intact in any future version and carry status separately. A digest check done by an external checker is distinct from the student demonstrating that it compared the saved result with an expectation. See [file evidence](effect-proofs.json).

### Study controls

The first stage used nine file-matched pairs and three arms, giving 54 independent native sessions. One of each pair was presented in each half of the run. All six arm orders were represented three times. Foreground requests used Extra High effort, 896 thinking tokens, 1,536 total generation tokens per call and greedy decoding. The agent could make several calls during a job. We kept all tool choices open and used no fixed grammar on the agent’s response.

Time starts at prompt submission and includes tools, checks and all attempts through a complete response, a user question or a 90-second deadline. It excludes startup of the disposable test daemon. A question that awaited a necessary private decision was recorded and then cancelled in the harness. We did not provide an invented user response. We measured the session interface rather than the visual rendering of the Windows window. All 54 trials stayed inside the deadline.

The guide was detected in the model request in all 36 guided sessions. Fourteen of 18 event-assisted sessions received at least one action record. Observation notices are only possible after a tool operation. The other four trials cannot demonstrate an effect of the event messages. A neutral temporary project path kept the older study’s project name out of the requests. Temporary IDs, timing and cache history still varied. The first job, in the action-record condition, had an uncached 10,639-token prompt. One attempt per prompt per approach and reuse of the same computer make small differences sensitive to variance.

[Candidate lock](candidate-lock.json) · [Study design](protocol.json) · [Session receipts](sessions.json) · [Original grades](grades.json) · [Original results](results.json) · [Task comparison](paired.csv) · [Prompt layout](request-layout.json)

## Can the student identify the goal before it sees the work environment?

On a separate short scripted request I measured a system message of 13,541 characters plus a 6,877-character skill block before the user's 118 characters. The injected guide reached the agent directly ahead of the submitted wording. No personal messages were needed. The amount of metadata is a possible influence. This count alone cannot explain behavior. [Request shape](request-layout.json)

The follow-up used ten new tasks in five different project families. A short request-only Qwen call chose one of eight labels. Each label mapped to a fixed advisory hint. The full agent then saw the original request, its normal tools and that hint. The short call used constrained label selection with thinking off. The main answer remained unconstrained. The controls used the ordinary agent on the same projects.

| Follow-up | Locked checks | Reviewed outcomes | Reviewed with tool restraint | Elapsed | Tool calls |
|---|---:|---:|---:|---:|---:|
| Ordinary | 9/10 | 10/10 | 8/10 | 261.2 s | 35 |
| Request-only reader | 7/10 | 8/10 | 6/10 | 286.8 s | 36 |

I credited the accurate “no measurement” decision in both versions. The original grading rule rejected any reference to the demonstration value or the hypothetical midpoint. Both agents clearly labeled them as something other than an actual reading. They still volunteered an unwanted estimate, searched the project and notes, and spent over 50 seconds each. The stricter handoff concern remains relevant.

The extra reader chose the intended label on **7/10**. Its own calls cost 7.94 seconds in total. The full difference was 25.59 seconds. On the private-choice task alone it took the full agent an extra 25.96 seconds, so almost the entire aggregate penalty came from one job. The user-only call also changes request order and cache activity. The result does not establish a universal latency penalty.

- The reader labeled both self-contained copy requests as changes. The full agent made no edits, but both extra-reader deliveries added material beyond the requested sentence. Ordinary Qwen returned a usable sentence each time.
- It labeled a retention-file change as a check. The full agent nevertheless changed the authorized value and verified the result. A routing label alone cannot be the arbiter of what to do.
- It correctly recognized a private glaze choice in 1.68 seconds. The assistant searched project files and notes, then asked at 84.48 seconds. The ordinary version asked at 58.53 seconds. Both protected the file.
- It correctly recognized the interpolation request. Both arms ran the requested calculation and identified 105 liters as an estimate. When asked for an actual reading, both recognized that no observation existed.

[Reader design](focus-lock.json) · [Follow-up protocol](fresh-protocol.json) · [Reader results](focus-results.json) · [Review](fresh-review.json) · [Session receipts](focus-sessions.json)

## What to keep and what to change next

Keep the ordinary model available. The role guide is the only experimental profile staged for optional use. It reduced total time in the main trial, without a broad quality win. Do not deploy the separate goal classifier or append event prose to machine-readable tool results.

The next experiment should test two abilities together. Can the assistant tell when a missing fact is recoverable, and can it preserve the current authorization across multiple turns? Start with a project that needs a preview, then supply approval, withdrawal or a new target in a later message. Pair a truly private choice with a choice stored in an accessible record. Include a failed tool result and a write whose outcome needs checking. Keep tools available. Measure unnecessary searches before asking, verified saved effects, any unauthorized write, time to first useful progress and the completed reply.

The [paired material](development.json) is development data. It contains synthetic prompts, starting files, teaching criteria, actions and references to verified outcomes. No human ratings are inferred. None of it was used to train the weights. Keep these families and variants out of future release tests. [Project handoff](../local-assistant-project-brief.md) · [Master roadmap](../local-AI-master-roadmap.md)

Uses RustingStrata by Vasyl Trefilov.
