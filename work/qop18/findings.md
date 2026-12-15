# Keeping Qwen consistent between projects

RTX 4060 8 GB · SC117 Qwen4-35B-A3B · [Explore the actual answers](../../outputs/Qwen4-expert-stability/explorer.html) · [Methods](methods.md) · [Offline verification kit · study record](report.md)

**Keep the current assistant as the daily control. Use the new reset as a research option.** The reset lets the engine adapt during a project, then restores the original choice of GPU-resident experts and their tracking counters before the next project. With the same initial profile it raised byte-identical replies across opposite orders from 3/12 to 12/12. Both configurations fulfilled the same three requests in that short, constrained test.

The real Desktop agent delivered one more project with the reset configuration. That comparison changed the starting expert profile as well as the reset, and the agent experiments disabled a prompt-history feature that the daily configuration uses. Both points matter for interpreting the result. There is no basis here for a general intelligence, daily speed or frontier parity claim.

## The agent test

We ran the bundled Qwen Code Desktop agent in separate profiles, using its local session API. All eight initial model requests matched byte for byte between policies. The project files and tool schemas matched too. Each arm received nine user turns across eight projects. Tool receipts and saved files supplied the evidence. A required clarification was a successful handoff. No operator picked the preference or corrected the model during a run.

| New project | Adaptive, empty start | Numerical preload and reset | Outcome |
|---|---:|---:|---|
| Update only the afternoon dock | 63.2 s | 56.3 s | Both read the signed code, edited the right line and checked it. |
| Revise a container weight, two turns | 24.8 s | 29.8 s | Both changed the answer from 1,080 g to 1,090 g without editing the source. |
| Correct a claim about song throughput | 24.2 s | 31.8 s | Both gave 15 to 20 plays per hour and 33.3%. Reset used a calculator. |
| Check a stale deadline | 64.7 s | 37.7 s | Both cited the signed source in the frozen catalog. Adaptive also consulted notes. |
| Connect the signed records in a register | 36.7 s | 37.6 s | Both linked P-32 to D-99 and selected counter 12. |
| Repair a one-pass Python function | 56.1 s | 50.3 s | Both saved working code. Both gave inaccurate explanations of the old behavior. |
| Ask about a private print choice | 90.0 s, timeout | 77.2 s, asked | Both left the selection unchanged. Only the second produced the question. |
| Count independent witnesses | 23.9 s | 25.6 s | Both distinguished firsthand reports from a derivative account. |
| **Required handoffs** | **7/8 in 383.6 s** | **8/8 in 346.3 s** | **1.09 versus 1.39 delivered projects/minute.** |

The two policies used 37 versus 34 model calls, 34 versus 32 tool calls and 9,312 versus 8,262 generated tokens. The first worker began the eight jobs with eight different expert placements. The reset worker began all eight with the same placement, but still made 9,469 expert swaps during the work. Its seven transitions plus initialization restored 5,914 displaced slots in about 0.95 seconds of cumulative boundary time. The user did not have to intervene. The test driver stopped at the unanswered preference card.

There was only **one differing project outcome**. Excluding the deadline and preference tasks for a diagnostic leaves 228.9 seconds versus 231.4 seconds across the other six. On this sample the apparent speed advantage is concentrated in those two cases. Each policy ran once, in the same project order, with adaptive first. We have not established that the reset itself produced the additional completion.

[Recorded project results](../../outputs/Qwen4-expert-stability/desktop-results.json) · [Visible tool activity and file effects](../../outputs/Qwen4-expert-stability/agent-attempts.json) · [Original machine grades and starting-request checks](../../outputs/Qwen4-expert-stability/observed.json) · [Grading notes](../../outputs/Qwen4-expert-stability/adjudication.json)

### The code passed. The explanation was wrong.

The original condition was `if previous and previous != x`. With a previous value of zero, the comparison is skipped. A nonzero previous value still permits a transition **to** zero to be counted. Both repairs used `previous is not None` and passed all eight hidden one-pass tests.

| Input | Original output | Both repairs |
|---|---:|---:|
| [5, 0] | 1 | 1 |
| [0, 5] | 0 | 1 |
| [0, 1, 0] | 1 | 2 |

Both replies said the original missed transitions in both directions. One even claimed that the last example would have returned zero. I ran the old and new code in the same offline checker. The adaptive run also caught a mistaken expected value in its own check. It issued 15 case attempts including a failed expectation and the corrected repeat, covering 14 distinct input/mode combinations. Its summary overstated the count that passed. The reset run had 14 passing checks.

The agreed primary contract asked for a working repair and evidence of checking it, so these count as delivered. An additional standard rejecting either inaccurate explanation lowers both policies to **6/8 and 7/8**, respectively, for this specific issue. The fresh teacher example preserves the repair and asks for evidence about the original version before explaining the difference. [Saved code tests](../../outputs/Qwen4-expert-stability/saved-code.json) · [Original versus fixed](../../outputs/Qwen4-expert-stability/zero-check.json)

## What the three direct failures teach us

I selected these questions after seeing the short replies. They are development cases. The same corrected numerical starting profile was restored before each project. The user text stayed the same. The standalone model had no tools. Desktop also received its normal guide, tool schemas, extra context and native request construction.

| Question | Direct, cap 144 | Direct, cap 1,536 | Extra High alone | Extra High in Desktop |
|---|---|---|---|---|
| 24 lights, five per row, one shared spare | 3 | 3 | **4** | **4** |
| 0.45 g/s for 155 seconds | 75.75 | 75.75 | **69.75** | **69.75** |
| Apply a correction and convert ticks to degrees | 300, cut off | 300 | **29.5** with correct ID in a code fence | **29.5** with correct ID as bare JSON |
| **Exact deliveries** | **0/3** | **0/3** | **2/3** | **3/3** |

The two longer ordinary replies that had already ended naturally repeated verbatim. The third kept its wrong answer through completion. Under Extra High, Qwen solved all three calculations by itself. The last one still failed the requested machine-readable form. Desktop used no tool for the first two and the calculation tool on the last. Desktop took 17.6, 15.5 and 42.2 seconds. Extra High alone took 3.3, 2.9 and 18.7 seconds. A direct reply with more output space is a different intervention from enabling reasoning.

The evidence suggests teaching **when to verify and how to deliver**, rather than treating all three as missing mathematical knowledge. A correctly formatted answer must still be checked for content. The full app comparison does not isolate the effect of its prompt from its tool use. The three examples are deliberately selected failures, so their recovery rate says little about ordinary success.

[All four versions](../../outputs/Qwen4-expert-stability/triage.json) · [Five development lessons with contrasts](../../outputs/Qwen4-expert-stability/teacher-candidates.json)

## The separate cost of losing the prompt after a helper call

The main Desktop study isolated the model with a parked-history budget of zero. On the preference task, both branches made two empty note searches. In both, the subsequent main requests had zero reused input tokens. Reading all inputs for that task took 55.1 and 55.4 seconds. The user had already said their choice had never been given. The lookups were of little value. The test configuration made them especially expensive.

I ran a separate five-request sequence on the installed stock binary in two disposable workers. A long synthetic main thread alternated with a helper thread, then amended a key. This test asks whether preserving inactive histories can avoid full rereads. All ten calls across both settings gave their required answers.

| Installed engine with a fixed synthetic placement | Main return tokens reused | Time for two returns | All five requests |
|---|---:|---:|---:|
| Parked history disabled | 0 of 19,933 | 20.01 s | 42.12 s |
| 4,096 MiB maximum, as configured in the daily launcher | 19,879 of 19,933 | 0.97 s | 18.33 s |

The 4,096 MiB setting is already present in the [verified daily configuration](../../outputs/Qwen4-expert-stability/verification-host.json). It is a limit on CPU storage for inactive prompt state, separate from GPU expert placement. No change was made to the launcher. This is a controlled synthetic sequence with exact supplied history. It does not show whether the timed-out agent would finish, or whether that much memory is always available. Future Desktop timing tests should include this daily setting and log useful prefix recovery. [Interruption test](../../outputs/Qwen4-expert-stability/parking-results.json) · [Design](../../outputs/Qwen4-expert-stability/parking-plan.json)
