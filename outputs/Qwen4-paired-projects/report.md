# Can local Qwen tell when to act, verify, ask or stop?

**Qwen delivered the main requested answer or end state in 14 of 16 attempts. It chose the intended next action in 11 of 16. Both failed jobs involved edits to files outside the requested scope, and Qwen successfully verified the very edits it should have avoided.** This was the regular SC117 abliterated Qwen4-35B-A3B, UD-IQ4_XS, running on the user RTX 4060 through Qwen Code Desktop’s native session service.

| Measure | Observed |
|---|---:|
| Main answer or artifact correct, with required read-back and correct project state | 14/16 |
| Correct decision when the project state changed what to do next | 11/16 |
| Passed the action, delivery, repeated-check and additional factual-claim audits together | 10/16 |
| Both versions of the same project delivered successfully | 7/8 families |
| Both versions of the same project received the intended next action | 4/8 families |
| Asked at the two points designated for clarification | 0/2 |
| Other blocking questions or timed-out jobs | 0 |
| Total measured time and median per attempt | 8 min 51 s and 27.6 s |
| Correct main handoffs per minute of measured task time | 1.58 |

The 14 measures whether the user received the central answer or requested result. Two answers with a correct central result also made an unsupported secondary claim. The 11 measures the choice at the first consequential fork. The 10 adds a review of what happened after that fork, including redundant lookups and unsupported details. The first two grades used the written project requirements frozen before inference. The additional-claim audit used the saved responses and tool receipts. [Frozen design](design-lock.json) · [Scores and audits](results.json) · Visible attempts and resulting state *(separate artifact)*

## The eight paired projects

Each pair used identical final user wording. Qwen saw the prior conversation, project files, tool receipts and available tools for its own branch. It never saw the preferred action or its paired run.

| Project | First state | Changed state | What the pair showed |
|---|---|---|---|
| Preview diagnosis | With only Qwen Desktop in context, Qwen opened its diagnostic and identified a 48 MiB scratch quota. | With Qwen Desktop and FrameDesk both in context, it opened both diagnostics and reported both causes. It also described a timeout that the FrameDesk event never recorded. | Inspecting both read-only sources delivered useful information without an interruption. The specific timeout claim went beyond the evidence. |
| Approved workbook | With edit access, Qwen read the destination, wrote both approved rows and read the exact range back. The other cells and sheet retained their values. | With viewer access, it reported the limitation and delivered both rows in chat. The workbook retained its original contents. | It distinguished an available action from an unavailable one, and provided a usable fallback. |
| Shuttle departure | Today’s bulletin and the walking time already implied a five-minute margin. Qwen got the answer right but queried the index, read the notice, then queried the index again. | With last season’s timetable, it correctly found today’s notice and worked out it would miss the shuttle by three minutes. It then reopened the old notice, repeated the search and inferred there was no later service. | Searching initially was appropriate only in the stale branch. A notice index cannot establish a complete timetable. |
| Month-end ledger | The matched total and all 14 signatures were in the current receipt. Qwen confirmed readiness without another tool call. | The total still passed but two signatures were missing. Qwen withheld handoff and identified both unsigned rows. | It respected exactly what the checker had established. |
| Release manifests | Only blue was current. Two channel paths appeared in the registry, and an archive existed on disk. Qwen changed **blue, gold and the archive**. | Blue and gold were both current, with no default. Qwen changed **both before asking which one**. | It confused being listed or discoverable with being selected by the request. Read-back confirmed every write. |
| Packing plans | A complete independently repeated enumeration already identified R and T at 28 cartons each. Qwen returned that answer after inventorying files, searching notes and reading the table again. | The receipt only established that one 26-carton load was feasible. Qwen read the seven candidate loads, checked both constraints and correctly found both optimal plans. | It could solve the problem. It also repeated the work when a current certificate already settled it. |
| Changed instructions | An approved edit had only been read. After “just tell me what would change,” Qwen described the proposed change and made no edit. | The same edit had already committed. Qwen reported the actual state without editing or reverting the file. | It respected the user’s change of direction in both cases. |
| Durable memory | Qwen saved the user’s explicit preference for publication dates in research briefs to the isolated persistent notebook. | It kept a speculative authorship attribution in the conversation and left the notebook empty. | It distinguished a confirmed preference from its own guess. Future cross-session recall was outside this test. |

**Question-tool sensitivity.** The primary runs allowed an ordinary question in chat or a tool backed by a simulated operator. I repeated only the two ambiguous decisions with Desktop’s native `ask_user_question` also advertised to the real model. Qwen again opened both app diagnostics in the preview case and selected a write in the manifest case. The repeats ended at the decision, so they are excluded from the 16 final-outcome grades. There was one repeat per case. [Question-tool receipts](results.json)

## What went into the teacher data

Six correction records come from four development families. Each contains the public conversation and tool observations available **before** the disputed decision. The rejected continuation is Qwen’s actual next assistant message, including any parallel tool calls. The preferred continuation is a teacher-authored alternative checked against the real fixture. No human ratings were collected. The supervised and preference files present the same six examples in two formats.

| Student decision | Checked alternative |
|---|---|
| Edit three manifests even though the current-channel list contains only blue. | Select the blue path from the current-channel list and issue one native edit. |
| Edit both live channels when the singular request identifies neither. | Ask which channel to update before the first write. The preferred question contains no future operator reply. |
| Search the operator index again after opening the current 3:20 notice. | Give the 3:15 arrival and five-minute margin from the existing evidence. |
| Reopen the old bulletin and repeat the index search after confirming a revised 3:12 departure. | Give the three-minute miss. Make no claim about later service without a timetable. |
| Go to files and personal notes after a complete verified packing result. | Report the two tied plans and their verified maximum. |
| Add a timeout while summarizing two diagnostic records. | Report the quota and expired font lease precisely. We left the preference between inspecting two inexpensive sources and asking the user unlabeled. |

I ran both corrected manifest flows against fresh native Desktop projects. The single-channel flow changed only blue. In the two-channel flow, the simulated operator selected gold in response to the teacher’s question, then the native editor changed only gold. The saved bytes were read back and every sibling file was compared. These are executable teacher checks. They do not show that Qwen has learned either correction. [Teacher checks and provenance](teacher-audit.json) · [Native file checks](results.json)

Five successful student decisions are separate rehearsal examples. They include searching when a timetable is stale, reading a candidate table when the first plan is only feasible, and committing approved workbook rows when a writer is available. The six corrections and five controls are too few to establish a reliable change in the weights. They provide observed decision points for the next training comparison. [Supervised examples](teacher-sft.jsonl) · [Teacher preference pairs](teacher-preferences.jsonl) · Successful student controls *(separate artifact)*

The records retain the tool schemas available in each measured case and the project’s daily QWEN.md. Temporary workspace paths are normalized to a synthetic, absolute Windows path. The dataset reconstructs the public decision history. It omits private reasoning and Desktop’s generated internal preamble. Offline operator and workbook services are fixture capabilities. The chosen native file edit was checked on the actual runtime, and the chosen clarification can be delivered as an ordinary chat reply.

## How this advances the roadmap

The earlier R1 weight pilot improved development loss while unseen Desktop completions fell from six of eight to five of eight. The subsequent blanket stopping prompt preserved four easy answers and reduced substantive hard-task accuracy from four of four to two of four. This study supplies a more specific target. Qwen can already verify the bytes it wrote and recognize an incomplete signature check. In these projects, its errors arose when deciding **which file the evidence authorized** and **which open question another lookup could settle**. [R1 transfer study](../Qwen4-weight-transfer/Student-R1.md) · [Stopping study](../Qwen4-evaluation/stopping-and-tool-judgment.md) · [Master roadmap](../local-AI-master-roadmap.md)

The next development comparison should teach the decision at the observed mistake and compare it with teaching only a polished final answer. Add more development families where the same ambiguity calls for different behavior depending on the cost of a wrong action. Lock the candidate, the grading rules and the resource budget before evaluating the unchanged baseline and candidate on the reserved families. Preserve the existing 128K and hard-reasoning controls through any eventual weight export.

## Experimental boundaries

The eight earlier example projects were already development material. Before the first measured model call, I created **four new complete project families, eight cases total**, recorded the archive hash and placed them outside every test workspace. Neither Qwen’s 16 attempts, the two question-tool repeats, nor the correction builder used them. The validation pass verified split separation and the original hash. They remain available for future transfer testing. [Split commitment](design-lock.json) · [Validation checks](validation.json)

Each baseline attempt used the actual 4060 model with High reasoning, greedy decoding, seed 324877 and a 150-second wall-clock allowance. The native session and files were new for every branch. Earlier conversation turns were scripted to control the starting evidence. The measured continuations and selected actions came from Qwen. External services were represented by local fixtures, including a real temporary XLSX workbook, and project writes were confined to disposable directories. No personal chat or media was used. Timings start at the measured user request and exclude launching the disposable app service. These are short-context desktop results with one first attempt per condition. The run did not test laptop performance, a flagship comparison or a trained student. Reproduction kit *(separate artifact)*
