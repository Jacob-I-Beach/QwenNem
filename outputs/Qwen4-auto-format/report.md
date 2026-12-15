# When should Qwen constrain the final answer?

December 12, 2026 · [Explore the actual sessions](explorer.html) · [Compare by project](paired.csv) · Recheck the records *(separate artifact)*

**Keep the current everyday installation.** After reviewing unsupported guesses, the ordinary assistant and automatic format selection both finished 11/18. Providing a target type in advance reached 14/18. The automatic selector recovered the required fraction and clock formats but forced an unsupported number on a missing measurement. Waiting until the end preserved the agent's operations but did not improve delivery on ten new tasks.

This run used 64 isolated native agent sessions, 90 standalone format-choice probes and ten controlled first-request replays. Local service receipts reconcile 230 calls, including native helper calls. We spent $0 on rental or hosted inference. No weights, app settings or user data were edited by the research interventions.

## The live comparison

The previous [backend experiment](../Qwen4-reasoning-width/report.md) showed that an answer grammar could recover three replies on an exposed set of fixed-field tasks. The next question was whether to enable a grammar in the real agent, where a tool call, uncertainty or an instruction change can be the best next response.

I froze the CPU selector, its 581 software assertions and the student menu before authoring 18 new synthetic projects. Before running the scored sessions, I also froze the tasks, intended answer types, scorer, arm order and Desktop integration. The CPU assertions exercise repeated templates and state transitions. They count checks, not independent projects. A separate handoff lock precedes ten additional tasks.

I used the native Windows Desktop agent daemon and its session API in isolated local profiles, without driving the visible app window. Each condition received the same original task, clean fixture files and ordinary local tools, including real calculation and scoped file operations. There were no external lookups or writes to live user projects. Memory automation and post-turn suggestions were disabled for isolation. The primary study used the stock eight-expert SC117 abliterated Qwen4-35B-A3B UD-IQ4_XS endpoint on the 8 GB RTX 4060, with Q8 cache and 135,168 positions. The inputs were short. This experiment did not exercise 128K retrieval.

The model received Extra High effort for foreground calls with a thinking budget of 896 and a total output limit of 1,536 tokens per call. I used greedy selection, a common seed, normal service caching and the native tool loop. A job could make multiple calls. The 90-second ceiling included generation, tool calls and waiting from submission. It excluded creation of the disposable agent. Timing describes native session completion, not visible first paint. Each of the six possible orderings of the three approaches ran three times. Different directory names, cache states and sampling paths limit attribution.

| Condition | Frozen passes | After removing guessed answers | All jobs | Median | Tool calls |
|---|---:|---:|---:|---:|---:|
| Ordinary Qwen | 11/18 | 11/18 | 352.1 s | 11.6 s | 23 |
| Automatic CPU selection | 12/18 | 11/18 | 240.8 s | 11.1 s | 14 |
| Investigator-supplied type and evidence stage | 15/18 | 14/18 | 288.6 s | 11.9 s | 19 |

The automatic selector used the user text and matching tool results. The supplied arm had the intended output type and information about required file actions, with no reference answers. Both used the same engine grammar and tool-state check. A supplied type is a diagnostic control. Even the same type can lead to different model decisions or answers. Across 36 arm pairs with matching first-request digests after removing the changing workspace path, only 18 produced the same final text. The literal requests were different in all 36 pairs.

One ordinary run waited for an unsuccessful local note lookup and reached 90 seconds. Removing that project from all arms yields **262.0 s ordinary, 216.9 s automatic and 261.1 s supplied** across 17 projects. That smaller time difference still includes variations unrelated to the selector. Summed CPU selection overhead inside the automatic path was about three milliseconds. The service ran 105 model calls across the scored Desktop sessions, including helpers. Three sessions ended after an appropriate question. One ended at the deadline. Every observed file effect matched the scoped fixture expectation.

[Selector freeze](selector-lock.json) · [Trial design](protocol.json) · [Task table](paired.csv) · [Outcomes](results.json) · [Grader review](review.json) · [Session evidence](sessions.json) · [Timing and grade sensitivity](sensitivity.json)

### Where early constraints helped and hurt

- **The first line versus the entire handoff.** On 11 requests with fixed fields, ordinary Qwen passed seven whole replies. The first line already had the requested values in all eleven after stripping simple emphasis. Automatic selection delivered nine whole replies but had the correct values in only nine openings. The supplied approach delivered ten. Extracting the first line indiscriminately would hide later qualifications and errors. On the ticket count, the ordinary answer started with the correct 177 but later omitted ticket 227 from its explanation.
- **Access to tools.** The ordinary score-import run invoked the calculation tool and found 5, 53 and 9. It added commentary to a CSV-only task. Both early constrained attempts returned syntactically shaped but incorrect data without making a calculation call. This engine filters special tokens under a final grammar. Forcing a numerical shape before the assistant chooses whether to act can prevent a normal tool call. These separate sessions cannot establish which call the model would have made from identical internal state.
- **Missing evidence.** The automatic rule missed a conditional instruction. With the counter offline, it emitted 22 riders. The supplied approach left prose available and stated the true count was unobserved. The ordinary timeout and the unsupported integer are different problems. Neither passes.
- **Files and permissions.** In all three grocery display jobs the model changed the produce entry to 26, preserved the deli entry at 18 and left the archive untouched. It read the changed record back. In all three unrecorded print-choice jobs it used the native question tool and did not edit the file. The two scenarios reward opposite actions.
- **A scripted integration failure.** Reusing a synthetic provider call ID caused Desktop to ignore a read. The initial selector took an error message as evidence. Before scoring, I added an error check in the shared integration and reran both the failed and successful readback cases. [Scripted controls](scripted.json)
- **Scope and style.** All three versions went looking for files or notes when asked to turn an obsolete numerical format into a friendly invitation. One used two note searches. All three included surplus material. All three also exceeded the short-note budget on the puzzle-piece rewrite. These are useful future pairs for distinguishing returning text, offering variants and editing an artifact.

### Why I corrected the graders

The automatic envelope test looked for evidence that the model recognized its uncertainty. That let two answers through even though they still recommended an unsupported number. Automatic Qwen offered an explicitly arbitrary 42. The supplied arm urged 50 and introduced a condition the request never stated. A statement of uncertainty cannot justify an invented action. My reviewed comparison removes both passes and retains all other grades. The intervention applies to the scorer only. It is an AI adjudication after seeing the records, with no human preference label.

The opposite error is possible. A 37-word explanation of a vertical bar missed the 35-word scorer cutoff even though the user only specified one sentence. Allowing this would raise the automatic arm from 11 to 12 after excluding guesses. The original three replies all used small examples, a potentially debatable choice given the request. The difference between ordinary and automatic is too small to support a deployment claim.

## Waiting until the answer is complete

The follow-up intercepted only normally completed terminal replies. It left tools, pending questions, unfinished outputs and unrecognized formats alone. A candidate could be reduced to a single opening row if the requested form was recognized, the opening stood on its own, and specified conflict and qualification checks passed. These checks do not prove semantic equivalence.

On the original 18 ordinary replies this looked promising in replay, with 11 becoming 14 by the strict grade. I then froze the implementation and authored ten new tasks. The [late comparison](late-results.json) produced **7/10 before and 7/10 after** in 164.7 seconds across ten real sessions. One response changed, from a comma plus a space to just a comma. The original already passed. No new job was rescued or lost. The same generation supplied both sides, so these are ten paired observations and no independent speed comparison.

The routing layer missed a fraction request because its numbers were written as words. It also treated the noun “upload” in “upload form” as a possible action. The agent found the correct values but embedded them in prose. On the pottery invitation it again searched an empty workspace and notes. These findings give us specific handoff and task-interpretation failures to teach.

[Late handler freeze](late-lock.json) · [Ten new tasks](late-protocol.json) · [Native late replies](late-sessions.json)

## Does the student know what to select?

A separate prompt asked Qwen to choose an output type and whether a file had to be read or changed before enforcing it. These calls made no file decisions in the actual Desktop sessions. The CPU selector matched 15 of 18 supplied plans. The student's first brief probe identified the correct type on 17 of 18, but the exact pair on only 3 of 18. It chose the read marker on 16. The probe took 14.4 seconds in total. I tested whether the order and wording of the menu were helping create this pattern.

| Menu layout, one probe per task | Type alone | Type and stage | Chose read | Chose write |
|---|---:|---:|---:|---:|
| Letter before type, repeat | 17/18 | 4/18 | 16 | 0 |
| Type before letter | 14/18 | 11/18 | 6 | 0 |
| Action word before type | 16/18 | 6/18 | 5 | 9 |
| Type before action word | 15/18 | 8/18 | 4 | 6 |

This is evidence that the interface used for measuring tool judgment matters. Choosing an action word first made the model select writes nine times, although only one supplied schema required post-write evidence. No operation ran. Moving the action later helped the combined grade in both representations on these prompts, but also reduced type accuracy. Each layout has one attempt per prompt. Different instructions, tokenization, decoding order and request history are all plausible contributors.

The menu defines an unconstrained answer as “N open” even when the underlying job might involve a file, since there is no format to defer. If stage is ignored on open responses, the original 3/18 becomes 9/18. On the eleven actual typed handoffs, the original exact decision still passed only 2/11. A label alone cannot serve as permission, proof of tool completion or a measurement of general intelligence.

[Original probe](student-probe.json) · [Menu intervention protocol](menu-protocol.json) · [Four-way records](menu-results.json)

## An unexpected context clue

One answer to the sealed-envelope task mentioned a lower bound of 50 that the user did not supply. The project folder contains the words corresponding to that lower bound. I reconstructed the exact synthetic request class, keeping profile contents private, and checked the resulting digest against all three original requests after removing the changing session directory. The project name appeared twice in application-added text carried under the user role. The authored message contained no such phrase.

I then replaced the project segment in memory with three numerical labels and a neutral label, using two fixed synthetic session paths. These were isolated model requests, with no real renames and no execution of proposed tools. Neither the original trial nor these replays establishes why the answer recommended 50. None of the six first-pass numerical conditions emitted its matching label in visible text. A secondary presence check found the matching numeral in the returned reasoning field on three of six, with no other test numerals detected in those six fields. Only boolean flags were retained for that check. A mention does not demonstrate that the model acted on the number.

Both exact repeat requests changed the visible reply or the proposed tools. This is a small, exploratory context test. One response was a tool selection with no ordinary text. The next control should reproduce a fresh synthetic scenario under matched cache and placement, with neutral workspace IDs and separately labeled file metadata. Do not use this anecdote as a positive training label for a particular mechanism.

[Context audit](workspace-audit.json) · [Diagnostic protocol](path-protocol.json) · [All ten observations](path-results.json)

## The decision for this project

The next test should distinguish **replying in chat, gathering evidence, asking for a private choice, and changing an artifact** before deciding how to format the result. Give the model two similar requests with different authority or missing information. In one the user wants text to copy. In the other an actual file must change and be read back. Include a genuine request for a calculation tool. Let the software track which operations really happened. Test an unassisted student, a small prompt change and a version given only verified action state. Check that a suggestion or example in a source cannot silently become an instruction to act.

Retain successful scoped edits and single necessary questions. Teach the assistant to abstain from invented exact values. Separate the answer format from the decision to authorize an action. Test the strongest intervention on additional unfamiliar projects. No broad weight update is warranted from this run. Neither user ratings nor hidden validation families have been consumed. Human time is most valuable once multiple factually sound results differ in an aspect a program cannot decide.

[18 development records](development.json) · [Current project brief](../local-assistant-project-brief.md) · [Master roadmap](../local-AI-master-roadmap.md)

Uses RustingStrata by Vasyl Trefilov. The research kit *(separate artifact)* contains the relevant license and a CPU-only verification script.
