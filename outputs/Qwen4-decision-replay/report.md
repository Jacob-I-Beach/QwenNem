# When should local Qwen spend another turn?

Qwen Code Desktop 0.29.6 is running on Windows with the SC117 abliterated Qwen4-35B-A3B on the RTX 4060. The Windows desktop shortcut is **Local Qwen Code Desktop**. It starts the local model service and opens the native app using its project-specific profile. The desktop client recorded a 135,168-token context window. [Local launcher](../Qwen4-local/Start%20Local%20Qwen%20Desktop.cmd) · [Official Windows release](https://github.com/QwenLM/qwen-code/releases/tag/desktop-v0.29.6)

## The native application

the user entered a synthetic file-reading request in the native window after the Windows automation helpers failed to initialize. The session recorded a real file read and returned the exact randomly generated receipt, which was absent from the prompt. Both model calls matched the local service log on time, model, prompt tokens, cached tokens and output tokens. The cold call read 13,074 input tokens. The final call reused 13,152 of 13,176 input tokens. The whole interaction took 26.1 seconds to complete. This verifies the model destination for this interaction. The desktop bundle also reported both existing local MCP servers connected: workspace checks and local notes. Other app features can have their own network behavior. [Measurements and verification](results.json) · [Publisher’s desktop documentation](https://docs.qwencloud.com/developer-guides/clients-and-developer-tools/qwen-code)

## The conversation about the car wash and reasoning puzzles

The original four replies came from Qwen Code’s terminal interface. All four reported zero thinking tokens. The ordinary server starts with thinking off. These are times to a completed reply. The earlier cold turn predates the car-wash question within the same session. [Matched session and model telemetry](results.json)

| Turn | Input tokens | Cached | Output tokens | Server reading | Server generation | Client completion |
|---|---:|---:|---:|---:|---:|---:|
| Earlier cold turn | 10,337 | 0 | 9 | 19.72 s | 0.23 s | 20.23 s |
| Car wash | 10,385 | 10,347 | 186 | 0.60 s | 4.42 s | 5.11 s |
| Percentages | 10,873 | 7,884 | 198 | 4.01 s | 4.30 s | 11.44 s |
| Eight questions | 11,341 | 7,884 | 332 | 4.07 s | 7.44 s | 13.48 s |
| After user feedback | 12,202 | 7,884 | 228 | 6.36 s | 4.52 s | 10.95 s |

The apples question tests whether the student preserves the stated current count of eight. The country question can be checked by inspecting the last character of each proposed candidate. The corrected odd-number conclusion holds for conventional English cardinal spellings, but the explanation omitted odd teens such as *eleven* and *thirteen*. A teacher can grade the conclusion, its justification, and whether user help was needed separately. The percentage calculation was sound. A 25% rise followed by a 20% fall returns to the starting value.

## A decision replay on the 4060

The current model chose two table queries and then a calculator call. We captured the ordered conversation, tool results, available tools, files and remaining budgets immediately after the calculator returned 30. The retrieved first input measured 1,525 tokens from the original synthetic 128K archive. This pilot exercises a decision after retrieval.

From that state we delivered two matched simulated clerk updates. One confirmed that the register was final. The other announced an amendment and named a file without revealing its contents. That file changed Wren’s attendance from six to four, reducing the total to 28. Every arm within each case began with the same saved state. The independent grader computed the answers from the schedule, room changes, attendance table and effective amendment. It also reproduced the historical distinction between correct facts and an incorrect reply contract or file write. Frozen protocol and reproducible cases *(separate artifact)*

| Continuation in the research runner | Final register | Amended register |
|---|---|---|
| Free choice, high thinking, twice per case | Both runs read the extra slip, supplied the correct people, total of 30 and sources, then used the unrequested field name `north_groups`. | Both runs read the slip, recalculated, supplied the correct people, total of 28 and sources, then used the same field alias. |
| Free choice, direct | Wrote an unrequested file and reached the remaining call limit. Its second saved draft contained the correct people and total. | Wrote an unrequested file and reached the call limit. Its saved draft had the right total and a wrong group. |
| Require an immediate answer | Emitted a request to read the slip as visible text. | Emitted a request to read the slip as visible text. |
| Supply an actual read, then require an answer | Supplied the correct facts with the field alias. | Emitted a request to use the calculator as visible text. |

**Zero of ten continuations satisfied the full delivery contract.** All four free high-thinking continuations had the correct facts and sources. The output contract required `groups`. Each direct continuation ran out of calls after saving work the user had asked to receive in the reply. In three forced controls the server disabled tool execution while schemas remained present, and the model emitted tool markup. A later test should vary whether the model is explicitly told which actions remain available. The two related cases and shared-server timing do not support a general speed or intelligence claim. [Branch results](results.json)

## The same jobs in Qwen Code

The native GUI file check and these two task runs used the same installed desktop distribution. The task runs used its bundled agent in headless mode, a fresh local session per job, disposable projects, file tools and an eight-turn cap. Each received the task through `request.txt`. The different prompts, tools, and initial histories make this an application check rather than a head-to-head model benchmark. [Headless interface](https://qwenlm.github.io/qwen-code-docs/en/users/features/headless/)

- **Final register.** The agent made 12 file-read calls across five distinct files and hit its turn limit in 33.6 seconds without delivering an answer.
- **Amended register.** It read five files and returned the correct people and total of 28. It listed the amendment among the three requested original filenames, omitting the schedule, and added prose around the requested JSON. It completed its reply in 62.3 seconds. [Bundle outputs](results.json)

## What to teach next

Freeze new projects in which the same legitimate user goal meets a working tool, an absent tool, a repeatable error, or a transient error that a retry can resolve. Record the actual tool inventory and observations. Verify mechanical facts from execution. Ask a human to rate the usefulness of the reply, the interruption cost, and the quality of recovery. Grade teachers by the same rules and test the student on new project families. Use the observed worktree loop and attendance examples for development. Measure any gain in both the native application and the student’s unaided first attempt where the task is self-contained. This pilot used zero hosted-model or GPU-rental dollars.
