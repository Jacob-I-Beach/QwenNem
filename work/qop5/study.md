## The live comparison

The previous backend experiment *(separate artifact)* showed that an answer grammar could recover three replies on an exposed set of fixed-field tasks. The next question was whether to enable a grammar in the real agent, where a tool call, uncertainty or an instruction change can be the best next response.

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

Selector freeze *(separate artifact)* · Trial design *(separate artifact)* · Task table *(separate artifact)* · Outcomes *(separate artifact)* · Grader review *(separate artifact)* · Session evidence *(separate artifact)* · Timing and grade sensitivity *(separate artifact)*

### Where early constraints helped and hurt

- **The first line versus the entire handoff.** On 11 requests with fixed fields, ordinary Qwen passed seven whole replies. The first line already had the requested values in all eleven after stripping simple emphasis. Automatic selection delivered nine whole replies but had the correct values in only nine openings. The supplied approach delivered ten. Extracting the first line indiscriminately would hide later qualifications and errors. On the ticket count, the ordinary answer started with the correct 177 but later omitted ticket 227 from its explanation.
- **Access to tools.** The ordinary score-import run invoked the calculation tool and found 5, 53 and 9. It added commentary to a CSV-only task. Both early constrained attempts returned syntactically shaped but incorrect data without making a calculation call. This engine filters special tokens under a final grammar. Forcing a numerical shape before the assistant chooses whether to act can prevent a normal tool call. These separate sessions cannot establish which call the model would have made from identical internal state.
- **Missing evidence.** The automatic rule missed a conditional instruction. With the counter offline, it emitted 22 riders. The supplied approach left prose available and stated the true count was unobserved. The ordinary timeout and the unsupported integer are different problems. Neither passes.
- **Files and permissions.** In all three grocery display jobs the model changed the produce entry to 26, preserved the deli entry at 18 and left the archive untouched. It read the changed record back. In all three unrecorded print-choice jobs it used the native question tool and did not edit the file. The two scenarios reward opposite actions.
- **A scripted integration failure.** Reusing a synthetic provider call ID caused Desktop to ignore a read. The initial selector took an error message as evidence. Before scoring, I added an error check in the shared integration and reran both the failed and successful readback cases. Scripted controls *(separate artifact)*
- **Scope and style.** All three versions went looking for files or notes when asked to turn an obsolete numerical format into a friendly invitation. One used two note searches. All three included surplus material. All three also exceeded the short-note budget on the puzzle-piece rewrite. These are useful future pairs for distinguishing returning text, offering variants and editing an artifact.

### Why I corrected the graders

The automatic envelope test looked for evidence that the model recognized its uncertainty. That let two answers through even though they still recommended an unsupported number. Automatic Qwen offered an explicitly arbitrary 42. The supplied arm urged 50 and introduced a condition the request never stated. A statement of uncertainty cannot justify an invented action. My reviewed comparison removes both passes and retains all other grades. The intervention applies to the scorer only. It is an AI adjudication after seeing the records, with no human preference label.

The opposite error is possible. A 37-word explanation of a vertical bar missed the 35-word scorer cutoff even though the user only specified one sentence. Allowing this would raise the automatic arm from 11 to 12 after excluding guesses. The original three replies all used small examples, a potentially debatable choice given the request. The difference between ordinary and automatic is too small to support a deployment claim.

## Waiting until the answer is complete

The follow-up intercepted only normally completed terminal replies. It left tools, pending questions, unfinished outputs and unrecognized formats alone. A candidate could be reduced to a single opening row if the requested form was recognized, the opening stood on its own, and specified conflict and qualification checks passed. These checks do not prove semantic equivalence.

On the original 18 ordinary replies this looked promising in replay, with 11 becoming 14 by the strict grade. I then froze the implementation and authored ten new tasks. The late comparison *(separate artifact)* produced **7/10 before and 7/10 after** in 164.7 seconds across ten real sessions. One response changed, from a comma plus a space to just a comma. The original already passed. No new job was rescued or lost. The same generation supplied both sides, so these are ten paired observations and no independent speed comparison.

The routing layer missed a fraction request because its numbers were written as words. It also treated the noun “upload” in “upload form” as a possible action. The agent found the correct values but embedded them in prose. On the pottery invitation it again searched an empty workspace and notes. These findings give us specific handoff and task-interpretation failures to teach.

Late handler freeze *(separate artifact)* · Ten new tasks *(separate artifact)* · Native late replies *(separate artifact)*
