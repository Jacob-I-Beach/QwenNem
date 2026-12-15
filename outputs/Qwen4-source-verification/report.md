# When Qwen has enough evidence to answer

December 12, 2026 • RTX 4060 desktop • unchanged local Qwen4-35B-A3B • [Methods and scoring](methods.md)

**The structured reader fixed a loss of information. The assistant still needed help finishing and applying the information correctly.** In the original ten isolated Desktop sessions, Qwen delivered all six tray decisions and none of the four model comparisons within four minutes each. The comparison used the installed Desktop agent through its session API. It did not involve typing in the daily window. The questions cover **two** related sets of records. A percentage across them would give a misleading picture of general intelligence.

**Decision.** Keep the daily profile and weights unchanged. Advance the structured reader and a separate answer step to testing on fresh projects. The next experiment should check that the recommended choice actually satisfies every applicable constraint. Preserve Qwen's ability to make a second read when a required field is missing.

## First attempts

| User evidence and task | Current passage reader | Structured reader | What mattered |
|---|---|---|---|
| Model limits, missing headings | s01 · 240 s · no source call | s02 · 240 s · two source reads | Both timed out. The test profile blocked the source-check skill in s02. See the paired rerun below. |
| Model limits, verified records supplied | s04 · 240 s · two reads | s03 · 240 s · two reads | Both reopened supplied records. The s03 calculation was right, but no answer arrived. |
| Print trays, verified records supplied | s05 · 29.5 s · no calls | s06 · 22.2 s · no calls | Both selected S correctly. Since neither used the reader, the time difference cannot be credited to it. |
| Print trays, missing headings | s08 · 59.1 s · two reads | s07 · 51.3 s · one read | Both correct. The old reader omitted the weight. Qwen noticed and asked for the missing row. |
| Same question, changed capacities | s09 · 137.7 s · one read | s10 · 103.5 s · one read | Both recognized that X now also qualified. Both picked the lighter S. |

The primary grade counts correct, supported **requested work**. There were no user rescues or project file changes. Several ancillary claims need review. In s05 and s06, Qwen claimed to know the entire catalog contained only the fields in an extract. In s07, it mislabeled the missing trim headings as property names. In s08 and s09 the presented material alone could not prove everything absent from the full catalog. The speed verdict itself was sound. The visible data did not support ranking speed. This is why a correct decision and a completely reliable explanation need separate grades.

[All ten answers, source calls and timings](trials.json) · [Locked study definition](protocol.json) · [Integrity checks](checks.json)

## Where the four minutes went

Across the four original model comparisons, the first model request occupied **775 of 960 seconds**. Three turns took 124, 200 and 213 seconds to record the first tool call. The fourth never called one. The first request included cold input processing on one run. Generation alone took 878 seconds across all rounds. A faster source server could not have recovered most of this time.

The isolation rule should have admitted the installed source-check guide. After a scripted check showed the repaired profile could load it, I repeated **both** missing-heading trials. Both again timed out. Neither asked for the skill this time, so the repeats cannot establish what would have happened if that specific failed call had succeeded. In c02 Qwen retrieved both exact configs after about 72 seconds, then made 20 more tool calls after the opening batch. It treated an empty directory as proof the project must be in notes. The notes were empty too. Out-of-scope folder requests were blocked. The wording “linked records” also resembled the name of a notes tool. A reasonable first workspace check and repeated attempts to find an unmentioned file should be judged separately. [Paired repair results](skill-reruns.json)

## What the reader contributed

Across five query phrasings against each of two pinned JSON records, the original passages preserved all required fields in **0/10** responses. The candidate preserved them in **10/10**. It used 3,100 passage characters in aggregate versus 4,686. It distinguished the text limit from the vision limit and counted complete layer lists. On the tray table, field coverage went from **1/5 to 5/5**, with a cost of 3,000 characters versus 554. These are correlated probes of three documents. The candidate is specialized to configuration fields and simple tables. More text can be worthwhile if it saves another model round. [Paired excerpts and checks](reader-probe.json)

## Can a different workflow rescue the same questions?

Four exploratory controls distinguish the first decision from writing an answer.

1. Returning to ordinary Desktop sampling kept Extra High on. None of four model prompts produced a completed first move within 60 seconds. This checks the first minute only.
2. With the same user input and tool menu, changing just the first call to reasoning effort *none* produced a source request in 19.9 seconds when records were missing. Qwen also asked for both records in 7.8 seconds when it already had them. It answered the supplied tray question and selected a lookup on the missing tray question.
3. When I inserted both tool results and removed the tools while retaining the agent's instructions, both replies contained printed tool requests. Nothing executed. A normal stop signal alone would have scored two false successes. [First actions and tool-withdrawal probes](diagnostics.json)
4. I replayed the student's fast proposals against the frozen sources and gave a new Extra High call the user request and evidence under a short answer-only instruction. **All four model cases produced answers.** Only one supplied all requested decision-critical facts correctly. That answer still needed an editorial correction. The following results include the cost of the initial action, local assembly and final generation. They exclude real Desktop orchestration. [Exact answer packets](handoffs.json)

| Replay | Time | Decision and evidence |
|---|---:|---|
| m01 · missing, passages | 85.7 s | Correct fit and recommendation. Admitted it lacked complete layer counts, then overreached by assigning mixed attention from partial evidence. Partial. |
| m02 · missing, structured | 86.4 s | Correct choice, both limits, both splits, audio and unknown speed. It also misinterpreted “mixed” as a literal field label and overstated what was absent from the underlying configs. Core pass with factual caveats. |
| m03 · supplied, structured | 65.8 s | Correct counts, wrong input ceiling for the smaller model. Incorrectly said both fit. |
| m04 · supplied, passages | 93.6 s | Same ceiling error. It also converted a layer-count ratio into a compute comparison without adequate evidence. |

On the tray jobs the same approach preserved the main choices. The original ambiguous table took 25.4 and 33.7 seconds in the two branches. The changed table took 35.8 and 28.4. The model answers were long for a short comparison, at roughly 360–518 whitespace-separated words. The tray answers also grew. This prototype changed the prompt, history, tool availability and effort allocation together. It earns an independent test in Desktop. It has not earned default status.

## Why the successful Python call was wrong

The model trial asks about a hypothetical profile with a 135,168-position session cap, 130,000 input tokens, and 4,096 reserved for a reply. The whole request needs **134,096** positions. Check that number against both total limits. The smaller limit determines the available input after the reserve.

| Candidate | Published text positions | Usable input | Space left after this request |
|---|---:|---:|---:|
| G · Gemma 4 26B A4B IT | 262,144 | 131,072 | 1,072 spare |
| O · GPT-OSS 20B | 131,072 | 126,976 | 3,024 short |

In s02 the calculator executed the submitted code correctly. The program subtracted the reserve from only the app cap and took the smaller of that remainder and the **unadjusted** model limit. It would have worked if the second cap governed input alone. The fit result was an intermediate error in an unfinished turn. In s03 Qwen used the correct total. Both m03 and m04 subsequently gave the wrong verdict in finished replies.

**I tested a rival explanation.** In the original question, the app input allowance happened to equal O's total. Changing only the session cap to 143,360 broke that equality. Both answers updated G's ceiling to 139,264. The passage branch corrected O to 126,976. The structured branch still allowed 131,072. Numerical coincidence cannot be the full explanation. This one change does not establish a reader advantage. [Prespecified prediction for this follow-up](cap-probe-protocol.json) · [Two responses](cap-probe.json)

## What to teach and what to test next

- **Verify the rule behind the calculation.** Have a checker substitute the proposed answer into each original constraint. For a maximum, test one unit above it as well. Pair total limits with input-only limits so a shortcut such as subtracting every reserve unconditionally also fails. Two teacher-authored examples and one observed successful recovery are [recorded separately](development-candidates.json). The independent enumeration checked 10,368 small integer cases. It validates the two formulas, not Qwen's performance. [Executable check results](limit-check.json)
- **Test the handoff in the native app.** Compare ordinary behavior with the fast source decision and evidence-only response. Cross that change with an independent constraint check. Use unfamiliar, separately authored projects with time budgets, storage quotas and booking limits. Include a missing field, a similar but irrelevant note and a case where the user's preference really is needed. Vary “linked records” independently of where the evidence lives. Count regressions on valid single-step work and legitimate second reads.
- **Hold training.** Spend nothing on rentals for this result. A repeatable reasoning miss with sufficient evidence is a plausible teaching target. Before training, establish which mistakes remain with a working reader and checker, then test learning without those aids on unseen families.

The 87 audited service requests include classifier calls, replays and cuts. They yielded 135,440 generated tokens on one RTX 4060. These counts describe compute, not independent examples. No weights or daily settings changed. No laptop or frontier comparison was run.
