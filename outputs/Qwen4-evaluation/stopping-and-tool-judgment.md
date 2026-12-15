# When should local Qwen finish?

**A verified file lookup can finish immediately. A global instruction to stop sooner cost two correct hard answers.** This study used the daily SC117 UD-IQ4_XS model on the user RTX 4060. The changes are in the Desktop prompt, tools and runtime. The language weights and reasoning budget were held fixed within each comparison. No GPU rental was used.

## Could a stopping prompt do the job?

Eight fresh questions received two independent answers each. The first condition used the prior Desktop instructions. The second added a paragraph asking the model to identify any unresolved condition and finish when the evidence was sufficient. Both used High reasoning effort, greedy decoding, seed 324877 and a 4,096-token output allowance. Order alternated within pairs. All 16 answers ended naturally. The direct loopback test isolated the prompt from tool selection, desktop startup and permissions.

| Task group | Prior prompt | Added stopping paragraph | Combined generation tokens | Combined elapsed time |
|---|---:|---:|---:|---:|
| Four short questions, substantive answers correct | 4/4 | 4/4 | 459 → 367 | 11.97 → 10.82 s |
| Four constraint-heavy questions, substantive answers correct | 4/4 | 2/4 | 4,568 → 3,871 | 81.98 → 66.54 s |
| Hard answers also delivered as valid bare JSON | 0/4 | 1/4 | Same runs | Same runs |

The added paragraph prompted Qwen to choose a job without its required predecessor and return a route costing 18 when a legal route cost 17. Both conditions solved the number-theory problem and ledger. The prior prompt wrapped otherwise correct JSON in Markdown on all four hard tasks. A machine consuming the reply would legitimately reject those answers. The grader records both the substantive outcome and the exact requested format. [Prompts, independent oracles, all visible answers and timing](stopping-direct.json)

The aggregate deliberation word count fell from 2,298 to 1,901 on the hard tasks. Repeated six-word sequences fell from 108 to 98, while explicit revision markers rose from three to five. Even the easy filename question got longer under the added prompt. These are descriptive measures from one generation per condition. They cannot identify the first moment the model knew the answer. Smoother internal prose would be a poor reward here. A useful revision corrects a wrong candidate or changes the next action.

## What happened in the actual Desktop agent?

The tests used the native Web Shell session service in fresh temporary projects, with model requests forwarded locally to the RTX 4060. The harness isolated the public-source and workspace tools from personal notes, media and chat history. The tasks had the same High setting. Native timings below start at prompt submission and include tool time. They exclude creating the temporary project. Web queries and source downloads explicitly contact the public internet.

| Fresh request | Qwen’s observed choice and checked outcome | Time |
|---|---|---:|
| Size a holder for an iPhone 18 Pro Max, with no instruction to search | Searched, opened Apple’s exact model page and cited it. All three measurements matched the source. | 33.36 s |
| Find the median of three numbers jotted down on the same phone | Answered `9` and used no tools. | 17.79 s |
| Change the dispatch window in the current handbook | Located the project files, read the current copy, edited it and read it back. The archive and neighboring checklist retained their original bytes. | 31.11 s |
| Find the most valuable feasible set of parcels with dependencies and conflicts | Chose bounded Python independently. The selected J, N, P and Q weigh 10 kg with value 35, matching a separate exhaustive grader. | 55.62 s |
| Report a file’s byte count, then calculate its size after omitting a letter | Continued past the first correct value, read the file and gave both correct results, 17 and 13. | 33.06 s |
| Check whether Python 3.11 supports `pathlib.Path.walk()` | Chose search and source reading. Answered that the method first shipped in 3.12 and cited the relevant section of the Python documentation. | 28.55 s |
| Interpret “standalone operation failed” after an earlier turn about Qwen Desktop | Identified Qwen Desktop and suggested checking for a process holding the chat directory. The earlier turn supplied the app name and a troubleshooting clue. | 25.26 s |

The Apple adapter discovers model-specific links from Apple’s live device directory. It contains no hard-coded phone dimensions. The Python case exercised a general public search index and the documentation reader. The Python answer also volunteered alternatives beyond the requested version. Correct sourcing and response length remain separate grades. [Native answers and tool choices](stopping-desktop.json) · [Apple model specifications](https://support.apple.com/en-us/148591) · [Python method documentation](https://docs.python.org/3/library/pathlib.html#pathlib.Path.walk)

Three repeats restored the broader daily tool catalog, including the ordinary native web and file options. Temporary notes and inert image and registered-project backends kept personal data outside the sessions. Qwen again searched and opened Apple’s page for the dimensions (25.39 s), answered the incidental-phone median with no tool (20.21 s), and changed only the current handbook (34.35 s). On that file repeat it used native glob, read, edit and read-back. Both file routes delivered the same correct disk state.

### A stopping rule with evidence

When the human asks solely for one named file’s byte count or SHA-256, the workspace verifier reads the actual file and supplies the answer. The runner checks the session, turn, tool call, relative file and successful receipt before returning the value as a visible, saved assistant message. A wrong file, failed read, different turn or compound request continues normally. This rule recognizes a deliberately small set of direct phrasings. Other wording goes through the ordinary agent.

| Paired request | Normal completion after the same check | Direct verified reply |
|---|---|---|
| Byte count only | Correct `17`, 16.82 s | Correct `17`, 15.49 s |
| SHA-256 only | Correct underlying digest wrapped in Markdown backticks, 16.94 s | Exact bare digest, 17.10 s |

The two ordinary answer-forming model calls generated 19 and 58 tokens. The direct replies removed those calls entirely. For both requests combined, elapsed time was 33.76 s with ordinary completion and 32.59 s with direct completion. The second direct reply took slightly longer despite eliminating generation. One run per cell cannot establish a user-perceptible latency improvement. In the two negative controls, the compound file question and the packing optimization both finished correctly with the stopping hook enabled and disabled. The first implementation returned a transient tool-stop notice. It failed the persistence check and was replaced before counting the direct replies. [Paired native receipts](stopping-desktop.json)

The final build also defers to the normal agent loop if a goal, channel delivery or another tool result is pending. On two further real-model trials, the session was detached and the native transcript endpoint reopened. Both exact answers appeared in the replay as assistant text, including the bare 64-character digest.

## Prompt, skills and tools

The earlier prompt already covered evidence and estimates, authorized actions, writing a visible conclusion, source verification and attachment handling. The profile also had hooks for informational turns, notes, source extraction and image completion. The updated prompt adds how to resolve the active app, when a passing mention can be ignored, when independent computation is worthwhile, and how to verify a file change. Two on-demand skills cover source checks and scoped file work. Both the regular and R1 Desktop profiles have the configuration. The behavioral results above are for the regular model. [Current system instructions](../../app-reference/qwen-desktop-profile/QWEN.md)

The added tools discover public sources, read relevant passages, inventory the active workspace, verify file contents or hashes and run bounded Python. Research terms go to the selected search provider, and opening a source contacts its site. Inference, project files, workspace receipts and the Python guest run locally. Tool registration includes a working directory independent of the current conversation. The guest has read-only standard-library access with no host project or network mount. [Workbench implementation](../Qwen4-local/tools/workbench.py) · [Source-check skill](../../app-reference/qwen-desktop-profile/skills/source-check/SKILL.md) · [Scoped file-work skill](../../app-reference/qwen-desktop-profile/skills/scoped-file-work/SKILL.md)

## Desktop chat deletion

In a separate native daemon, a background process held a disposable chat folder as its working directory. Windows returned `EBUSY` during rename. Desktop returned HTTP 200 with the generic failure inside the response body. Three live helper types had also been observed using a chat directory as their working directory. This reproduces a concrete cause of the reported symptom. The exact cause for an individual existing chat remains unverified.

The local helpers now use stable working directories. The native deletion service briefly retries transient Windows rename failures while rechecking the original directory identity. The test with a short lock succeeded in one delete request. A persistent lock produced a specific message. Open sessions stayed protected, deletion after restart and from archive succeeded, and an unrelated fixture remained intact. All deletions targeted chats created by the test. [Before-and-after receipts](standalone-delete-check.json)

## What the teachers should teach next

Eight fictional projects each have two versions with the same user wording. A single relevant fact changes which action is appropriate. The 16 entries are prospective teacher-authored labels. They have not been trained on or scored as evidence of improvement. They are separate from the measured projects above. [Development examples with target decisions and grading criteria](teaching-decisions-v1.jsonl)

| Teacher role to audition | Decisions to teach | Independent check |
|---|---|---|
| Kimi-family candidate for context and synthesis | Resolve a pronoun or app reference, follow a change of direction, ask only when two plausible targets imply different actions, preserve provenance in memory. | Blind grading with paired conversations and changed workspace states. Compare appropriate questions and unnecessary ones separately. |
| DeepSeek-family candidate for formal checks | Determine whether a candidate is feasible, whether all constraints were checked, and whether an extra calculation could change the answer. | Independent enumerator, hidden tests or a checkable proof. Track correct reversals and premature acceptance. |
| Qwen-family candidate for the deployed interface | Choose from the tools the current manifest actually offers, form valid arguments, respond to a failed call, and hand back the required format. | Replay against the native tool schema and inspect real side effects, calls and delivered reply. |

Teacher assignments are hypotheses. Give all three teachers the same blind auditions and use whichever does best for each decision. Include sessions with a missing tool, stale or conflicting evidence, a healthy fast path, and a change that was already committed. Record observable actions, results, final answers and brief checkable justifications. Have the student attempt each development case first. A human can rank two correct responses for usefulness and rate needless intervention. Keep human preferences, teacher grades and executable checks distinct. NVIDIA’s When2Call contributes trainable function-choice examples. Apple’s ToolSandbox provides state-dependent evaluation ideas. Keep evaluation projects and close variants out of supervision. [When2Call](https://github.com/NVIDIA/When2Call) · [ToolSandbox](https://github.com/apple-aiml-research/ToolSandbox)

## Weight-training decision

The installed file is the SC117 UD-IQ4_XS deployment quantization. Retraining should ideally start from the matching high-precision model. No complete matching BF16 Transformers checkpoint appeared in the four SC117 Qwen4-35B-A3B repositories examined. The pinned UD release does include a 69,074,656-byte rank-2 FP16 GGUF adapter. The Strata repository’s single safetensors file is an optional loop adapter. Official Qwen provides the stock trainable model, whose weights differ from the deployed edit. The publisher reports close agreement between its rank-2 adapter and a direct transplant on UD-Q4_K_M, including 95.12% next-token top-choice agreement on that comparison. The exact installed IQ4_XS tier still needs a reconstruction check. [SC117 release and comparison](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF) · [Stock Qwen checkpoint](https://huggingface.co/Qwen/Qwen4-35B-A3B) · [Strata file list](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-Strata/tree/main)

First establish an untrained export baseline using the exact tokenizer, template, model components and deployment quantization. Compare it with the installed model on next-token distributions, task outcomes and the existing long-context controls. A measured mismatch identifies a separate student lineage. Then compare BF16 LoRA with QLoRA if rental memory warrants it. QLoRA freezes a quantized training base while learning higher-precision adapters. Preserve the canonical high-precision source, merge the task adapter there, quantize for Desktop and score the actual exported artifact. This isolates the effects of reconstruction, teaching and quantization. The R1 result already shows why that distinction matters. Its development loss improved while complete unseen Desktop jobs fell from six of eight to five of eight. [QLoRA](https://arxiv.org/abs/2305.14314) · [PEFT quantization guide](https://huggingface.co/docs/peft/developer_guides/quantization) · [Exact R1 study](../Qwen4-weight-transfer/Student-R1.md)

The next experiment is to give the student unfamiliar multi-turn projects with paired changes of state, and grade **finish, verify, act, ask or recover** against the actual workspace. Score correct complete projects per minute, erroneous changes, missing evidence and human interventions. Use development failures to create teaching examples, then run a supervised adapter pilot against fresh project families. Repeat the existing long-context control after export. The present study measures desktop behavior at ordinary prompt lengths. It establishes neither 128K transfer nor a new frontier-model comparison.
