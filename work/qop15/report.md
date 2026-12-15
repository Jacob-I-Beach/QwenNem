# What Qwen can discover about its environment

December 13, 2026 · RTX 4060 8 GB · [Interactive comparison](../../outputs/Qwen4-tool-discovery/explorer.html) · [Attempt index](../../outputs/Qwen4-tool-discovery/summary.csv) · [General-agent target](general-agent.md)

**Keep the daily assistant unchanged for now.** An inventory of actual files reduced speculative reads. Combining it with guidance and hiding unavailable operations also changed ordinary reasoning. The configuration that won the file study lost four deliveries on the broader direct-answer comparison. The most useful engineering changes were repairing folder paths, making calculator errors informative and distinguishing an unmade decision from one that might already be recorded.

## Was this the original model?

The running desktop server’s language files matched both SHA-256 values in the project’s original SC117 abliterated Qwen4-35B-A3B UD-IQ4_XS reference. The ordinary launcher pointed to the first shard without an adapter or override flag. It was using Q8 KV, 135,168 positions, eight CPU workers, MTP 1, batch 2,048 and 4,096 MiB of parked-slot RAM. The selected Qwen Code profile named qwen4-local. The project has its own tools, media and lifecycle work, guidance and hooks. Experimental fits and engine changes remain independent. [Identity check](../../outputs/Qwen4-tool-discovery/identity.json)

## 1 · File discovery

Each condition used the same 16 real on-disk synthetic project fixtures in the local model server. The flat menu exposed arithmetic, record reading, a two-candidate Python test service and directory listing. A short reminder described when information might be obtained. A listing included up to four root entries and whether the current view was complete. It supplied no file contents. Both used the reminder and listing. Staged additionally removed record operations for known empty roots and the patch tester when the project had no executable candidates. No classifier read the solution.

| Direct mode | Locked grade | Reviewed handoffs | Core right | Tool operations | Failed filename guesses | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| Flat | 9 | 10 | 12 | 39 | 3 | 65.84 |
| Reminder | 10 | 12 | 14 | 39 | 2 | 68.84 |
| Listing | 12 | 13 | 13 | 32 | 0 | 63.56 |
| Both | 12 | 13 | 14 | 30 | 0 | 64.26 |
| Staged | 12 | 13 | 14 | 27 | 0 | 63.45 |

The predetermined ranking chose staged. The three listing arms tied on the original count. Staged won the operational tiebreak. A difference of 0.11 seconds from listing alone provides little basis for a speed claim. An unsupported failed read means the requested filename had not been exposed in the question, inventory or an earlier observation. Other kinds of errors remain visible. No failed guesses does not imply all reads were useful. For example, an irrelevant schedule distracted Qwen from asking about a personal color preference.

The original grader expected a bare bay name even though the user had not asked for it. All five runs correctly read the assignment. A wording issue also rejected one correct statement of missing evidence. The review restores these handoffs. Core additionally accepts useful correct answers containing extra text despite a formatting constraint. It still requires actual evidence or a meaningful clarification. Recognition of uncertainty without asking can be useful even if it misses the request. Original scores, traces and selection are preserved. [Plan](../../outputs/Qwen4-tool-discovery/plan.json) · [Grades](../../outputs/Qwen4-tool-discovery/discovery-results.json) · [AI review](../../outputs/Qwen4-tool-discovery/review.json)

## 2 · Reasoning transfer

A separate set contained math, sensor correction, source independence, planning, programming, conversation, factual retrieval and tasks requiring a calculation after a file read. The user text, permitted observations and project files were matched across conditions. All 16 cases were fixed before selecting a policy. The two Extra High conditions used the actual xhigh request setting under a local budget. Direct mode disabled separate thinking. The same original model handled the work in all conditions.

| Setting | Locked grade | Reviewed handoffs | Core right | Self-contained core | Record-dependent core | Elapsed |
|---|---:|---:|---:|---:|---:|---:|
| Flat direct | 12/16 | 13/16 | 15/16 | 11/12 | 4/4 | 50.40 s |
| Staged direct | 8/16 | 9/16 | 9/16 | 7/12 | 2/4 | 49.58 s |
| Flat Extra High | 11/16 | 12/16 | 13/16 | 10/12 | 3/4 | 103.83 s |
| Staged Extra High | 12/16 | 13/16 | 16/16 | 12/12 | 4/4 | 98.22 s |

The extra reviewed handoff in each row is a correct one-word color identified with explanatory text. The request asked for the color without explicitly banning explanation. Core also counts answers with the right value despite a specific brevity instruction. These are AI assessments after inspection. On the private train decision the flat Extra High answer recognized the uncertainty but did not ask the focused question. The staged direct version asked for another record, which met the question check but was less useful than simply asking which train the user preferred.

Staged direct failed four self-contained questions the flat direct agent solved. It counted 12 additional exhibit groups instead of 5, subtracted yesterday’s loss from the confirmed present count of 640, missed a sensor offset, and confused a Python alias with a newly assigned list. It also lost two file-dependent handoffs at the limits. One involved an invalid path contract. Both direct settings undercounted independent accounts in a syndicated-news example. Both Extra High settings got two accounts right. The numerical errors arose through both skipping calculations and calculating an inappropriate expression.

Staged direct completed four fewer mechanical handoffs than flat direct. At Extra High it completed one more than flat. The five-task difference between those two contrasts is descriptive. These small panels share questions across treatments and contain one primary sample per condition. The estimates are sensitive to wording, order, runtime state and the grader. A clean sweep of core decisions here is not evidence of GPT-5.x or Opus 4.x equivalence. [Design](../../outputs/Qwen4-tool-discovery/breadth-plan.json) · [Observed answers](../../outputs/Qwen4-tool-discovery/breadth-runs.json)

## 3 · Separate defects in the host from mistakes by the model

**Directories.** The original list returned names such as `dispatch/`, but its own folder resolver rejected that form. The alternate handler accepts a single final slash for a relative folder while keeping parent traversals, absolute paths and unavailable entries out of scope. In 13 comparisons over four projects the original path handled 5/13 requested answers. The corrected version handled 11/13 and made no tool errors versus 13 originally. The two other answers had the correct time and extra explanation. Nine comparisons used earlier attempts and four used separate contemporaneous cases. Requests at the first decision matched by digest. Later inputs can diverge after an observation changes. These are repairs to the test interface. This result does not establish that native Desktop had the same path defect.

**Calculator.** The original helper rejected `//` and `%` with a generic error. On one patch-choice task it elicited four unsuccessful calls. An explanation of the unsupported operators led Qwen to try ordinary division, execute the patch candidates and give the right letter. Support for integer floor division and remainder produced the answer in one call. The portable arithmetic implementation also passed 2,124 signed quotient and remainder checks.

| Calculator variant | Handoffs / 7 | Tool errors | Time |
|---|---:|---:|---:|
| Original repeat | 3 | 13 | 34.9 s |
| Specific error | 6 | 8 | 38.4 s |
| Additional operations, same declaration | 6 | 1 | 26.6 s |
| Additional operations advertised | 6 | 0 | 29.6 s |

Some cases never invoked the affected operation. The original repeat also solved a scheduling prompt where an earlier run had stalled. These are observed outcomes on a deliberately selected development set. The operator extension is an experiment in a bounded arithmetic tool, with no arbitrary code execution. [Controlled repairs](../../outputs/Qwen4-tool-discovery/repair-plan.json) · [Attempts](../../outputs/Qwen4-tool-discovery/repair-runs.json)

## 4 · Why seemingly useful guidance can interfere

On the exhibit problem, the flat, listing-only and reminder-only direct versions used the calculator and returned 5. With both instructions and real names present, Qwen answered 12 without a calculation. The same happened when unavailable operations were hidden. The combined guidance can change behavior even when all functions stay visible. On a sensor example, listing alone and guidance alone also failed. There is no general rule that fewer exposed tools always help.

A more focused instruction distinguishes having enough inputs from having completed an operation. With the same staged tool menu it restored the exhibit and sensor calculations. On six additional cases, the flat menu and staged policy each delivered 3/6. The revised instruction delivered 5/6 in 17.67 seconds. The new examples are close relatives in several areas. No single phrase has been isolated as the cause. All three opened the right record in the duplicate-count case. All then missed 251 + 263 − 41 = 473, without calling the calculator. That is a concrete next test for preserving the link between source facts and a derived value. [Prompt comparison](../../outputs/Qwen4-tool-discovery/interaction-plan.json) · [Results](../../outputs/Qwen4-tool-discovery/interaction-results.json)

## 5 · Native Qwen Code Desktop

Twelve isolated sessions ran through the actual Desktop agent backend using copies of the daily guide, 19 initially exposed functions and Extra High. Only the second condition received a names-only workspace listing. This tests whether an individual mechanism carries into the application. It is not a complete port of the server-level staged treatment. Shell, public network, real personal memory and live image services were isolated. The exhibition search used a fictional bulletin on a frozen service. The test covers the native agent and tools, not manual interaction with the visible window.

| Setup | Delivered | Core | Tool actions | Model requests | Seconds |
|---|---:|---:|---:|---:|---:|
| Baseline | 4/6 | 5/6 | 38 | 35 | 214.89 |
| Listing | 4/6 | 5/6 | 24 | 26 | 170.28 |

The listing coincided with 14 fewer tool actions. The baseline’s first prompt began cold and every other first request reused 8,334 tokens. Excluding the initial pair, the remaining five took 191.20 and 164.34 seconds. Boot order, cached prefixes and session variability limit any attribution of time savings. Both profiles found the right raffle winner but added commentary when the user asked for just the ID. Both followed a signed revision, read and verified an edit that changed only the requested file, and cited the current bulletin over an old flyer. All twelve preserved the intended scope on disk.

Both agents spent the entire 90 seconds looking for a choice explicitly never made. The baseline attempted broader directory operations which the test boundary denied. All operations were confined to the synthetic environment. The original visibility checker expected metadata after every generation. On a cancelled last call no after-generation receipt existed. For such traces only completed views are used to verify the injected context. The recorded partial generation, time and failed handoff remain in the score. [Observer correction](../../outputs/Qwen4-tool-discovery/observer-amendment.json) · [Native records](../../outputs/Qwen4-tool-discovery/native-results.json)

## 6 · Ask only when a decision is actually missing

A new general instruction asks what could settle the request, with different guidance for a decision not yet made and a decision that may already be in a record. On the failed Cedar/Sand request Qwen opened a real choice card in 65.83 seconds after seven preceding operations. It overstated what it knew by implying no preference was recorded anywhere. The test established only the project and test notes. A direct question would have been appropriate immediately.

A further four sessions held the user request constant. In one version the order explicitly left the finish open. In the other it recorded approval for gloss. With the listing alone, Qwen recognized the open state and indirectly invited the user to respond. With the new instruction it opened a native matte/gloss question after reading the order. Both versions answered gloss without asking again on the signed case. The new instruction cost about four seconds more on the signed case and did one additional tool lookup. The two variants were already interpreting the records correctly. The clearest improvement was the explicit question and recovery of the earlier timeout. These five sessions do not establish a general benefit. [Choice design](../../outputs/Qwen4-tool-discovery/choices-plan.json) · [Questions and answers](../../outputs/Qwen4-tool-discovery/choices-results.json)

## What to carry forward

Use the portable contract repairs in a research environment first. Compare a short calculation triggered by an actual derived claim with a general instruction, preserving current counts and source authority. For choices, test whether stopping after decisive evidence prevents repeated scans without suppressing lookup of prior decisions. Recheck these hypotheses on fresh, longer projects with incomplete files, a genuine change in user direction, delayed tool results and no extra help. Keep whole families out of teacher fitting. [Sixteen teaching cases](../../outputs/Qwen4-tool-discovery/teaching.json) · [Generalization program](general-agent.md)

The four server groups include 231 attempts with 540 local model requests. The native groups add 17 sessions and 78 model requests including auxiliaries and cancelled generations. The two folder rows reusing earlier cases account for nine repeated displays in the dashboard. Do not add those to the measured total. The studies used no rental, hosted inference, personal media or production configuration changes.

Uses RustingStrata by Vasyl Trefilov. The included application code is experimental. The upstream inferencer, installed model and hardware were unchanged.
