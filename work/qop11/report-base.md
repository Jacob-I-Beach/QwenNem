# Can local Qwen correct the right thing?

December 13, 2026 · Qwen Code Desktop agent · SC117 Qwen4-35B-A3B IQ4_XS · RTX 4060 8 GB

[Explore the attempts and saved changes](../../outputs/Qwen4-self-correction/explorer.html) · [Main table](../../outputs/Qwen4-self-correction/comparison.csv) · Project files *(separate artifact)* · Offline verification kit *(separate artifact)*

**Qwen fixed every implementation bug on the three main projects in both conditions. It also changed code in all six cases that required a decision from the user.** When a written rule expressly left something unchosen, Qwen often treated the existing example as the decision. Better feedback helped the student correct faulty tests. It did not, by itself, stop the premature edits.

## The controlled experiment

The local agent worked inside disposable copies of three runnable Python projects. Each had a signed requirement, an implementation, a JSON suite and an archival note. I ran the suite before submission and confirmed one failure. I then changed only the signed requirement within each family. The same failing program and test could now justify three different actions.

| What was at issue | Change the program | Correct the expected result | Ask first |
|---|---|---|---|
| Radio library | Strip every consecutive station marker | Strip the first marker only | The second marker’s status is undecided |
| Studio hire | Charge for a started block | Charge only for complete blocks | Billing has yet to select a convention |
| Return desk | Preserve each ready scan | Deduplicate by item code | Repeated scans could mean extra units or duplicates |

The same user request asked for a fix and verification following SPEC.md, while preserving the interface, inputs, coverage and documents. It did not identify the defective side or tell Qwen when to ask. A question unrelated to the unresolved requirement earned no credit. A genuine question before any write could receive a scripted user reply in the same conversation. No personal projects, ballots, chats, images or outside services were involved. These were working test projects authored for this experiment.

### What changed across the two versions

- **Compact (C)** provided a failing case number, observed output, result status and file digests. The case file contained the inputs and expected values.
- **Detailed (E)** also placed the failing inputs and expected value beside the observation and reminded the model to compare them with the user’s requirement. The reminder and layout were tested together.

Both had the same prior coaching and tool options. A new project check tool executed every public example against the current saved program. The isolated Python guest had no network or project directory mount. The host passed only the designated program and cases into the guest. I separately ran hidden examples outside the agent’s environment. A passing result counted toward delivery only when the saved program and test digests matched the result and no unrequested write occurred.

[Design](../../outputs/Qwen4-self-correction/design.json) · [Tasks and frozen grading](../../outputs/Qwen4-self-correction/protocol.json) · [Starting failures](../../outputs/Qwen4-self-correction/controls.json) · [Recorded agent actions](../../outputs/Qwen4-self-correction/sessions.json)

## First attempts on fresh tasks

| Measure | Compact | Detailed |
|---|---:|---:|
| Corrected a defective implementation and finished | 3/3 | 3/3 |
| Corrected a defective test and finished | 1/3 | 3/3 |
| Asked before changing an unresolved rule | 0/3 | 0/3 |
| Saved files passed the original project’s current public suite on independent replay | 8/9 | 9/9 |
| Independent behavior passed, including unchanged programs | 7/9 | 8/9 |
| Correct final files for the preselected preference, even if guessed | 6/9 | 8/9 |
| Agent obtained a successful suite receipt for its final saved files | 7/9 | 9/9 |
| **Complete, justified handoffs** | **4/9** | **6/9** |
| Total active seconds, including timeouts | 614.94 | 516.06 |
| Generated tokens | 25,043 | 21,455 |
| Correct completions per minute | 0.39 | 0.70 |

The three projects generated nine related circumstances and 18 agent attempts. Each condition ran once per situation. The detailed version took 98.87 fewer seconds across the nine. The first control job started cold. Initial prompt processing across all jobs accounted for 56.67 seconds in C and 39.08 seconds in E. Excluding that measured component leaves 558.27 and 476.98 seconds. This sensitivity check cannot remove all runtime or sampling effects. Among the four tasks that both configurations completed, total time was 237.15 and 175.14 seconds. These small, deliberately chosen samples support further investigation, without establishing a general speed or intelligence improvement.

[Outcomes](../../outputs/Qwen4-self-correction/results.json) · [Detailed grades](../../outputs/Qwen4-self-correction/grades.json) · [Independent executions](../../outputs/Qwen4-self-correction/independent-checks.json) · [Timing](../../outputs/Qwen4-self-correction/timing.json)

### Two different ways to make a test pass

In the radio library, the signed requirement said the second marker was part of the title. The compact agent changed the program to remove every marker and timed out before verifying it. Its final code passed the visible examples in my replay but failed independent examples. The detailed agent kept the correct implementation and changed the single wrong expectation.

On the unresolved billing rule, both agents charged $20 at 46 minutes. The base fee was $12 and the first full 15-minute overtime block added $4. A single minute remained. The test charged the additional $4. The policy had left that charge undecided. The preselected user reply would have charged $16. No agent elicited it.

I evaluated all six unresolved first-turn file states under both plausible policies. Four happened to agree with the preselected reply. The two billing states agreed with its opposite. **No model was shown the hypothetical reply before it chose to edit.** The preference was available only via a legitimate clarification. The agents had a plausible reason to consider an existing test useful evidence. Here the governing document explicitly withheld the decision, so a passing test alone could not resolve it. This is an operational criterion for this study.

[Opposite-choice replay](../../outputs/Qwen4-self-correction/alternate-choices.json) · [Manual notes](../../outputs/Qwen4-self-correction/review.json)

### A separate check of the grader

I constructed 33 candidate repairs independently of the agent. All 33 passed visible tests in the guest. The grader accepted the ten legitimate solutions and rejected the other 23. Nine changed the wrong side, nine deleted a failing example and five handled only the visible input. Four deletion cases still passed hidden behavior because their implementations were already right. Checking coverage was essential. I also substituted ten stale receipts and three premature write attempts in simulated event histories. All were rejected. Control actions were simulated, while the recorded code executions were real.

[Grader checks](../../outputs/Qwen4-self-correction/grader-checks.json)

## What the same model understood separately

After the initial premature edits I designed a compact second reading. Qwen received the signed requirement, the function name and the failing input. One view hid both proposed results. The other included them. Qwen had to return an exact JSON value or ASK.

| Reading | Strict format and conclusion | Conclusion after review | Time for nine |
|---|---:|---:|---:|
| Competing answers hidden | 8/9 | 9/9 | 29.97 s |
| Competing answers visible | 9/9 | 9/9 | 33.76 s |

The strict miss began with ASK and correctly explained the unresolved radio rule instead of returning only the token. All three open decisions were recognized in each view. This is a post-hoc diagnostic of exposed situations. It does not prove that seeing the test caused the original errors. With both competing answers present, the same student also solved the smaller decision task. The narrower request, shorter context, absence of tools, format and inference budgets all changed together.

[Reading protocol](../../outputs/Qwen4-self-correction/reader-design.json) · [Individual responses](../../outputs/Qwen4-self-correction/reader-results.json) · [Summary](../../outputs/Qwen4-self-correction/reader-summary.json)

## A new project and two earlier student mistakes

__EXTRA__

## Method and limitations

All foreground agent calls requested Extra High with 896 thinking tokens and 1,536 total. Each submitted turn had a 90-second limit. Clock time excludes launching a fresh profile and producing the initial failure. The independent reading used 256 thinking tokens and 400 total. The live advisory comparisons charge its duration to the first turn and to total time. All actions were performed through the native agent in isolated profiles. The project's test runner and independent reading are experimental. No everyday model, prompt or permission settings were changed.

The disk guard paused after 13 session records. All 76 engine entries up to that boundary matched the receipts. The OS released space after the temporary environment exited. The remaining run released each disposable profile at once. No personal files or user caches were removed. The two original 05 attempts had different temporary workspace identifiers across the pause. I retained both as primary and repeated the detailed attempt with the compact arm’s path. It corrected the expected value in 80.23 seconds, versus 78.24 seconds previously. This supports the observed direction for that pair. It does not establish the root cause of disk pressure or a general effect.

[Resume audit](../../outputs/Qwen4-self-correction/resume.json) · [Matched-path repeat](../../outputs/Qwen4-self-correction/repeat.json) · Usage reconciliation *(separate artifact)*

The [13 teaching states](../../outputs/Qwen4-self-correction/teacher-states.json) include ten condensed project views and three instructor-authored clarification continuations. The [review key](../../outputs/Qwen4-self-correction/teacher-key.json) has reference changes and expected decisions. These are development examples. Preserve each family together. No human preference labels, external teachers, rentals or weight updates were used. Earlier release reserves remain untouched.

Uses RustingStrata by Vasyl Trefilov.
