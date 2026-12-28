# Qwen Studio · Which parts of the agent make the model more capable?

December 27, 2026 · D3.5 research round · Windows desktop · 8 GB RTX 4060

[Open the interactive research guide](studio-engine-kit/agent-research/index.html) · [Model choices and switching design](studio-model-switching.md) · [Annotated source catalog](studio-engine-kit/agent-research/sources.md) · [Reproduce the analysis](studio-engine-kit/agent-research/README.md)

**My recommendation is to build around Studio's existing runtime.** Make the record of a task independent of the model, tell the model what each source can establish, preserve exact names and evidence when summarizing, and verify actions against the actual target. Use Inkling 2 Mini as the first model-portability test. Keep the original SC117 Qwen4 weights as the daily control.

A model swap provides a practical test of the architecture. Can a second model pick up the same task, use the same tools, retain a user's correction, continue after an interrupted action, and produce a deliverable the user would keep? A different model needs its own template and cache. It should not need a new application.

This is a research and design round. It combines a read-only inspection of the Studio code and installed host, original analysis of saved experiments, selected source-file and documentation reviews, and primary research. No new model response, training run or deployment contributes to the scores below. **Product descriptions, published experiments, our measurements and proposed changes carry different evidentiary weight.**

## 1. Three findings that change priorities

### Giving the agent more to work with can improve answers and still lose deliveries

In [D0](studio-d0.md) the original model had access to the full packet in one condition and operated through Studio in another. I paired the recorded outcomes by task. The 24 evidence tasks are a useful separate slice because several of the other eight changed the required delivery operation.

| D0 comparison | Full packet | Studio | Author-selected evidence | Four-row retrieval |
|---|---:|---:|---:|---:|
| Core result on 24 evidence tasks | 19 | **24** | 22 | 18 |
| Complete in 90 seconds on the same 24 | 14 | 16 | **18** | 13 |
| Core result across all 32 | 26 | **31** | — | — |
| Complete in 90 seconds across all 32 | **21** | 19 | — | — |

Studio recovered five central results across the 32 and lost none. For complete delivery, it gained five and lost seven. Three losses involved requests for a saved SQL query. The experiment gave the direct answer credit for a proposed query and required the app to actually save it. A scope rule blocked legitimate output in the installed host. That is a meaningful product failure and a confound when measuring the underlying model. The author-selected evidence is a privileged diagnostic. Its score is not the performance of an autonomous retrieval system. [D0 records](studio-engine-kit/d0/observations.json) · [Paired reconstruction](studio-engine-kit/agent-research/analysis.json)

**Decision.** Keep one comparison with identical information, tools, budgets and output contracts. Run a second comparison of the complete products as a person actually experiences them. Publish both.

### The model often knows enough to answer, then consults the wrong source

I split the original model's [D3 tool attempts](studio-engine-kit/d3/responses.json) by the reason information was needed. This is a new slice of old data. High and Off used different generation caps. Each family appears in two field orders. These are not independent trials.

| What the request actually needed | High, attempts with a lookup | Off, attempts with a lookup | High, correct core | Off, correct core |
|---|---:|---:|---:|---:|
| A missing external fact | 12/12 | 12/12 | 12/12 | 12/12 |
| A current fact already supplied | 8/8 | 3/8 | 7/8 | 8/8 |
| A private choice only the user could make | 2/4 | 3/4 | 2/4 | 1/4 |

The eight High presentations with a supplied fact generated **14 individual calls**, more than the twelve actual lookup requests needed. Seven correct central answers in that row received no strict delivery credit because all eight consulted a redundant source. On the user-choice cases, lower effort went in the other direction. This is why a universal “use fewer tools” rule is a poor target.

The stakes change by domain. A personal seat exchange can supersede an older manifest. An unverified public product claim can require an independent current source. A live forecast can be essential even if the user's location is known. The agent should know what the current source can resolve **for this decision**.

### Better checkpoint selection alone cannot rescue the whole set

For every D3 primary request, I checked whether **any** of the three saved direct High attempts was successful. The best individual checkpoint delivered 19 of 32. Perfect hindsight among these replies would reach 22 of 32. Fourteen tasks passed in all three conditions. Ten failed in all three. The union of correct core results was 30 of 32, equal to the original alone. This is a ceiling on selecting among these exact stored replies. It is neither a forecast for a router nor a limit on new models, new evidence, retries or a better app.

I also recomputed the results at seven time limits under four scoring policies. The original led 25 of 28 settings, tied in two and lost one. The one D2 lead occurred at 15 seconds when format deviations and unnecessary lookups were both forgiven, with factual support and necessary retrieval still required. The 28 settings reuse the same attempts. They are a sensitivity analysis, not independent votes. At 90 seconds, forgiving both conditions raises the original from 19 to 29, D2 from 17 to 27 and varied D3 from 17 to 25. [Try the score controls](studio-engine-kit/agent-research/index.html#scores)

**Decision.** Measure the ability to produce new correct outcomes, separately from choosing a good existing output and separately from reducing the cost of a known-good one.

## 2. What the external evidence says

### Agent and model are interacting variables

A Qwen3-8B study trained on the same replay data across Aider, OpenHands, Qwen Code and SWE-agent. Its authors report a 7.13-percentage-point spread between source harnesses averaged across model variants, versus average gains of 0.48 and 0.77 points from two RL treatments. Neither treatment showed a reliable gain on the held-out harness. The comparison is specific to that coding setup and method. It provides no universal percentage split between agents and models. [Multi-Harness Reinforcement Learning for Coding Agents, v2](https://arxiv.org/abs/2609.04518v2)

Another study reports stronger generalization after deliberately varying combinations of instructions, tool interface, observations, context handling and workflow. A separate benchmark measures how often equivalent actions succeed when exposed through different tool definitions. Together these motivate testing mechanism combinations and novel action surfaces before paying for a wider fit. They leave important differences in model, benchmark and training recipe unresolved. [Harness Scaling, v2](https://arxiv.org/abs/2610.29458v2) · [Action-Space Shaping, v2](https://arxiv.org/abs/2609.34971v2)

**Studio implication.** Varying the order of four keys is a useful compatibility test. A more meaningful transfer exam would vary who owns the decision, the ability of the tool to resolve it, a failed lookup, and whether previous evidence remains authoritative. Measure model-by-runtime interaction explicitly. Use the same task in the four cells of a two-model, two-runtime experiment. Estimate the difference between the two *within-model* changes and resample whole project families. [Harness-Bench](https://arxiv.org/abs/2605.27922v2) · [When Agents Fail](https://arxiv.org/abs/2610.32483v1)

### A skill and a larger default prompt are different interventions

SkillsBench reports a positive aggregate effect from curated skills, with substantial variation by configuration. A separate evaluation found higher average inference cost and limited general benefit from repository-wide instruction files. The studies test different inputs. An effective short, relevant procedure can coexist with a poor result from expanding every prompt. [SkillsBench, v4](https://arxiv.org/abs/2602.12670v4) · [Evaluating AGENTS.md, v3](https://arxiv.org/abs/2602.11988v3)

Studio's own [opening-context audit](studio-context-audit.md) already found that removing 4,394 tokens did not by itself establish a better default. Keep a small stable core. Give each skill a short discovery description, exact trigger, counterexample and checked outcome. Compare the active skill with no skill and unrelated guidance of the same length. Add a regression check for the task where the skill should stay silent. [Agent Skills specification](https://agentskills.io/specification)

### More agents can mean more overhead

Anthropic reports substantial additional token use in its parallel research system. A controlled scaling study also found task-dependent differences between decomposable research and sequential work. Neither result establishes a throughput gain on one consumer GPU. [Anthropic's research agent](https://www.anthropic.com/research/multi-agent-research-system) · [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296v3)

For this machine, start with concurrent independent I/O, a single foreground writing authority and a shared evidence record. Run an independent model critique only where its expected value exceeds the inference and context cost. A web fetch and a file read may overlap. Two simultaneous editors of one document need conflict handling. Multiple model contexts may evict precisely the history the active task needs. [Codex concurrency implementation](https://github.com/openai/codex/blob/main/codex-rs/core/src/tools/parallel.rs#L343-L381) · [EfficientAgent](https://arxiv.org/abs/2609.33762v1)

### Better first-token prediction is only one checkpoint in the process

D3's varied update changed 17 of 48 tool replies without changing any action sequences or strict delivery decisions. An agent may skip a required lookup, ignore a valid observation, invent a result, use a tool needlessly or fail after a correct dispatch. The intervention should be aimed at the first **consequential** mistake. Reward recovery from the actual state the model reached. [D3 evidence](studio-d3.md) · [ToolFailBench](https://arxiv.org/abs/2607.04686v1) · [PivotOPD](https://arxiv.org/abs/2609.40285v1)

A student-like prefix can make even an excellent teacher unreliable. Require successful execution under the same available evidence. A correction written with a hidden answer key is a tutor demonstration and must be labeled accordingly. Keep teacher outputs, machine checks and genuinely blinded human preferences separate. [Multi-turn distillation with prefix replay](https://arxiv.org/abs/2607.04763v3)

## 3. Which parts of real systems are worth adapting?

The source catalog contains **92 annotated entries** across eight topics. Fifty repositories contribute 53 file-level references. There are also 15 first-party guides and 24 versioned research manuscripts. Entries distinguish the external mechanism, a proposed local test and the failure to watch. Selected files, documentation and paper sections were read. I did not install or benchmark all these systems. Readme descriptions establish project intent. They do not establish that the software works on this PC.

| Design question | Implementation or reference | Decision for Studio |
|---|---|---|
| Who owns a task after a restart? | [Codex App Server](https://openai.com/index/unlocking-the-codex-harness/) and [Claude Managed Agents](https://www.anthropic.com/research/managed-agents) | Keep an app-owned history of accepted requests, tool effects and open commitments. Derive a model-specific view on demand. |
| What if the user changes direction during preparation? | [Pi's agent loop](https://github.com/earendil-works/pi/blob/main/packages/agent/src/agent-loop.ts#L184-L221), [Qwen Code's stop reasons](https://github.com/QwenLM/qwen-code/blob/main/packages/core/src/core/agent-loop.ts#L46-L83) | Consume new directions after preparation and immediately before a consequential action. Separate “interrupt now” from “next task.” |
| What if a response was lost? | [OpenHands conversation state](https://github.com/OpenHands/software-agent-sdk/blob/main/openhands-sdk/openhands/sdk/conversation/state.py#L51-L127) and [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) | Distinguish intent, dispatch, receipt and independent readback. Resume from the last verified effect. |
| How many tools should the model see? | [Codex tool router](https://github.com/openai/codex/blob/main/codex-rs/core/src/tools/router.rs#L216-L255), [Claude tool search and examples](https://www.anthropic.com/research/advanced-tool-use), [Mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent) | Test direct common actions, deferred families and a minimal coding baseline. A skill may teach use of a capability without granting the capability. |
| How should many operations be batched? | [Cloudflare Code Mode](https://developers.cloudflare.com/agents/model-context-protocol/guides/build-codemode-mcp-server/) and [GitHub toolsets](https://github.com/github/github-mcp-server/blob/main/README.md#L441-L461) | Start with approved typed read-only joins and filters. Expose account groups only when relevant and authorized. Keep full results local and addressable. |
| When has another turn stopped helping? | [Gemini CLI loop detection](https://github.com/google-gemini/gemini-cli/blob/main/packages/core/src/services/loopDetectionService.ts#L29-L102) and [smolagents checks](https://github.com/huggingface/smolagents/blob/main/src/smolagents/agents.py#L275-L290) | Compare the last state change, target revision, result and open requirement. An identical read may be justified after a real change. |
| Can long context stay recoverable? | [Deep Agents](https://github.com/langchain-ai/deepagents), [observation masking](https://arxiv.org/abs/2508.21433v3) and [ReFold](https://arxiv.org/abs/2610.07863v1) | Store verbose outputs once. Keep references, errors, controlling text and active goals. Reopen exact evidence after compaction. |
| What should the research reader retain? | [Trafilatura](https://github.com/adbar/trafilatura), [Docling](https://github.com/docling-project/docling), [QMD](https://github.com/tobi/qmd), [STORM](https://github.com/stanford-oval/storm) | Preserve raw source handles, cleaned blocks, table paths, units, dates and source lineage. Check each disputed claim against an authoritative passage. Try lexical retrieval before adding an always-resident reranker. |
| How can it remember a revision? | [Graphiti](https://github.com/getzep/graphiti) and [Letta Code](https://github.com/letta-ai/letta-code) | Start with dated, user-correctable facts in the existing local store. Include a validity interval, scope, provenance and superseded record. Keep corrections and deletion meaningful. |
| How can computer use feel responsive? | [Skydive](https://openai.com/index/meet-skydive/), [Windows UI Automation](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-uiautomationoverview), [Playwright](https://github.com/microsoft/playwright-mcp) and [UFO](https://github.com/microsoft/UFO) | Preserve immediate human takeover. Observe accessible controls and meaningful changes first. Request a focused image when the structured surface lacks the needed information. |
| How can a chat update an artifact? | [MCP Apps](https://github.com/modelcontextprotocol/ext-apps), [AG-UI](https://github.com/ag-ui-protocol/ag-ui), [A2UI](https://a2ui.org/) | Keep one artifact ID, a version, a declared set of allowed actions and a readable fallback. Update the same view across devices. |
| How can daily work become training data? | [TapeAgents](https://github.com/ServiceNow/TapeAgents), [Agent Lightning](https://github.com/microsoft/agent-lightning), [OpenInference](https://github.com/Arize-ai/openinference) and [GEPA](https://github.com/gepa-ai/gepa) | Record observable choices and effects locally. Use approved synthetic branches for teaching. Teach the shortest successful correction that survives its opposite case. |

The public Skydive description discusses continuous visual input and rapid interruption by the person operating the computer. A local event-driven observer is my proposed approximation for this hardware. It is not a claim about Skydive's internal implementation. The default design watches only authorized targets during an active operation and releases observation when it ends. A continuous whole-desktop stream would require separate justification and user consent.

## 4. What Studio already has

Read-only implementation map, checked against the native installation on December 27. File locations are relative to the private Studio development checkout. No private application source or chat content is included in this package. These references describe integration points rather than externally reproducible release artifacts.

| Local component | Observed capability | Next gap to investigate |
|---|---|---|
| `studio-preview/windows/engine_manager.py`, select, reserve and forward | One owned engine process, authenticated local requests, foreground reservation and media handoff | Include model identity and validated capacity in the route key. Explicitly separate a model switch from a context change. |
| `studio-preview/windows/studio_surfaces.py`, checkpoint and progress | Bounded in-process progress indexed by session with a 20-minute age filter | Preserve verified effects beyond a process or device change. An old progress note should never be read as the present screen. |
| `studio-preview/tools/studio_scope.py`, grant, consume and repeated | Session-scoped operation checks and repeated-read detection | Revalidate the current revision at execution, including concurrent siblings and lost acknowledgements. |
| `studio-preview/tools/studio_reader.py` and `studio_evidence.py` | Bounded blocks, focused reads, provenance checks and cues for partial results | Add evidence scope, source independence, supersession and the distinction between absence and contradiction. |
| `studio-preview/tools/turn_scope.py` | Runtime hints, write controls and tool guidance | The checkout contains a separate D0 candidate for tightly scoped file output. The installed host differs. Keep that candidate isolated until its own comparison. |
| `studio-preview/tools/visible_reply.py` | A narrowly conditioned path for a missing visible answer | Preserve a user's explicit request for silence. Separate incomplete work from a verified action with no text. |
| `studio-preview/windows/chat_computer.py` and `environment_facts.py` | Local control decisions and inspected launch metadata | Bind the active model receipt to the current prompt. Recover when an app, window or artifact changed during inference. |

The local system already has a good reason to stay lean. [C2.4](studio-cross-app.md) cut median time for 24 visual requests from 9.99 to 2.92 seconds by lending idle workspace. [C2.3](studio-task-control.md) reduced approvals from nine to six on a repeated four-task sequence. The existing [reader](studio-research.md) found a previously missed exception, and the [continuity work](studio-continuity.md) already exercised scoped recall. Reproduce and extend these effects within one Studio app before adding another orchestration framework or permanent service.

## 5. Three ideas to test together, then separately

**A task record that survives model changes.** Keep the objective and current revision, authority for each decision, resolved and open inputs, source references, observed effects and pending operations in a versioned record. The model receives only the relevant subset. The desktop timeline, phone reconnect view, recovery logic and approved teaching exporter use this same record. Rebuild the view for a different model. Keep the event history locally reviewable and subject to deletion. Store links to private material only within its original authorization boundary.

**A countercheck that changes the answer.** Before a new lookup, the interesting question is which unresolved fact it could settle. For a personal choice the answer may be none. For a public fact that changes frequently it may be the latest primary source. Use independent checks on a copy for SQL, file paths and computations. A repeated call with the same state and no new information triggers one opportunity to choose a different source or finish. This is a design hypothesis. No hidden thought recording is required.

**A completion rule tied to the requested work.** Require the evidence the job calls for. A brief greeting needs a natural reply. A query needs the specified shape and verified behavior. A file request needs the right saved revision and no unwanted changes. A computer action needs the correct target and a readback. When those conditions are satisfied, finish without manufacturing another assignment. If they are unresolved, communicate precisely what is missing. This avoids globally shortening the model on difficult tasks.

The same architecture could support later hardware upgrades. Keep the user-visible task, approvals, evidence and artifact versions portable. Rebuild model profiles for tokenization, prompt templates, tool serialization, context limits, vision and stop conditions. Recalibrate the device for load cost, cold reading, warm return, cancellation, embedding or ranking overhead and available memory. Repeat the fixed configuration on the next device before optimizing either. Test the laptop alone before counting work delegated to another PC. [RustingStrata runtime settings](https://github.com/RustingStudio/RustingStrata/blob/main/docs/USAGE.md) · [Serving workload study](https://arxiv.org/abs/2608.15127v1)

## 6. What to do first

**First model trial.** Once the desktop is available again, complete and verify the Inkling control and abliterated candidate. Use a disposable profile. Establish real tools, vision compatibility, long-context behavior and turn interruptibility. Keep the working default. [Switching and qualification plan](studio-model-switching.md)

**First agent change.** Compare brief capability descriptions and structured result coverage, with the current model, on new projects. The [four-way protocol](studio-engine-kit/agent-research/protocol.md) includes required calls, supplied revisions, owner-only choices and uncertain external facts. It distinguishes the first lookup from recovery after a wrong lookup. Then repeat the best surviving intervention on another model. Do not train on transfer cases.

**Next dependencies.** Check graders against mutations, attach durable operation IDs and readback to the existing task state, and put exact-name recovery in a separate test. Only after those have evidence should we add a heavy memory service, learned router or multistep training loop. The [14 experiment cards](studio-engine-kit/agent-research/index.html#experiments) give the comparisons and rejection rules. They are a prioritized menu. There is no requirement to finish all 14 before working on weights.

[Roadmap](local-AI-master-roadmap.md) · [Evidence and limitations](studio-engine-kit/agent-research/README.md)
