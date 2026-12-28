# Annotated sources for Qwen Studio

[Search the guide](index.html#sources) · [Experiments](experiments.md) · [Study](../../studio-agent-research.md)

December 27, 2026 · File-level references are separate from project counts. The entries include published designs, experimental approaches, code and repository documentation. A source is a lead for testing. No package is approved by being listed here. The JSON registry also includes individual Git blob IDs and the inspected ranges. Branch links can move.

## Agent runtime

### [Codex App Server](https://openai.com/index/unlocking-the-codex-harness/)

First-party guide · Read first

A shared server owns conversation threads and streams turn and item updates to several clients.

**Local test.** Reconnect a phone during a tool call and replay from the last event the client acknowledged. Require one final result.

**Caveat.** A responsive interface can still display a stale action. Recheck the actual target.

### [Claude Managed Agents](https://www.anthropic.com/research/managed-agents)

First-party guide · Read first

The session log, execution loop and environment have different lifecycles. Each can be replaced independently.

**Local test.** Rebuild a turn from an ordered event log after restarting the client. Preserve the same task revision and effects.

**Caveat.** A log of private material needs local retention and deletion controls. A rebuilt prompt can be different.

### [Qwen Code agent loop](https://github.com/QwenLM/qwen-code/blob/main/packages/core/src/core/agent-loop.ts#L46-L83)

Repository · Read first · QwenLM/qwen-code · `packages/core/src/core/agent-loop.ts` · blob `7d13f0858461`

The upstream loop distinguishes a round limit, returned tool results, hook stops, and cancellation.

**Local test.** Carry an explicit end reason through every Studio surface. Exercise a tool-only turn and cancellation during output.

**Caveat.** This is an upstream source snapshot. The packaged Studio client has its own changes.

### [Pi agent loop](https://github.com/earendil-works/pi/blob/main/packages/agent/src/agent-loop.ts#L184-L221)

Repository · Read first · earendil-works/pi · `packages/agent/src/agent-loop.ts` · blob `6c46f2efc18f`

Pi picks up user steering during preparation and separates steering from later follow-ups.

**Local test.** Inject an edit during compaction, after planning, and just before the first side effect. Check which revision was applied.

**Caveat.** An input queue alone cannot revoke an already dispatched operation.

### [OpenHands conversation state](https://github.com/OpenHands/software-agent-sdk/blob/main/openhands-sdk/openhands/sdk/conversation/state.py#L51-L127)

Repository · Read first · OpenHands/software-agent-sdk · `openhands-sdk/openhands/sdk/conversation/state.py` · blob `cef2657cc287`

Execution states and transition checks coexist with a persistent event log.

**Local test.** Classify waiting, partial, interrupted, failed and done separately. Restore a task after the app disappears.

**Caveat.** A model finishing text does not certify that an action succeeded.

### [LangGraph interrupt semantics](https://docs.langchain.com/oss/python/langgraph/interrupts)

First-party guide · Read first

A suspended node may restart from its beginning. Side effects before an interrupt need replay protection.

**Local test.** Issue a synthetic write, lose its acknowledgement, then resume and inspect the destination before retry.

**Caveat.** A fresh action ID on every retry defeats duplicate protection.

### [Codex parallel tool execution](https://github.com/openai/codex/blob/main/codex-rs/core/src/tools/parallel.rs#L343-L381)

Repository · Read first · openai/codex · `codex-rs/core/src/tools/parallel.rs` · blob `3d1a6018196e`

The dispatcher checks whether each call supports parallel execution and takes shared or exclusive locks.

**Local test.** Run independent read-only calls concurrently. Serialize writes against the same resource version and check cancellation on commit.

**Caveat.** Two reads can still compete for GPU memory or observe different revisions.

### [When Agents Fail](https://arxiv.org/abs/2610.32483v1)

Paper · Read first · When Agents Fail: Model or Harness--Who's to Blame?

A model and a harness can rank differently on valid completion, task correctness and token load.

**Local test.** Instrument valid stop, correct outcome and cost as separate measures in every Studio profile.

**Caveat.** Published harness comparisons do not predict this private build.

### [Google Agent Development Kit](https://github.com/google/adk-python/blob/main/README.md#L37-L56)

Repository · Pilot later · google/adk-python · `README.md` · blob `8a090225dfcc`

Graph workflows express routing, branching, retries and deterministic flow around agent decisions.

**Local test.** Move one repeatable read, compare and verify procedure into a typed workflow. Let the model handle exceptions.

**Caveat.** A rigid workflow can miss a late change from the user.

### [OpenClaw session loop](https://github.com/openclaw/openclaw/blob/main/docs/concepts/agent-loop.md#L19-L48)

Repository · Pilot later · openclaw/openclaw · `docs/concepts/agent-loop.md` · blob `b154209abffa`

Session-level serialization and separate tool, lifecycle and reply events make channel behavior explicit.

**Local test.** Simulate an overlapping desktop turn and mobile follow-up, preserving the order intended by the user.

**Caveat.** Queued and interrupting messages need visibly different behavior.

### [OpenAI Agents SDK](https://github.com/openai/openai-agents-python/blob/main/README.md#L12-L23)

Repository · Pilot later · openai/openai-agents-python · `README.md` · blob `0037aed516fe`

An agent can act as a tool for a lead agent, or responsibility can transfer via a handoff.

**Local test.** Compare a bounded delegated read with handing an entire conversation to a specialist. Keep one owner of final edits.

**Caveat.** Sending full history to each specialist raises cost and exposes unrelated material.

### [Mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent/blob/main/README.md#L36-L52)

Repository · Pilot later · SWE-agent/mini-swe-agent · `README.md` · blob `604a823792fd`

A coding agent can use a very small loop and a shell-only interface.

**Local test.** Use a deliberately minimal baseline on a disposable repository with a fixed command budget and exact file checks.

**Caveat.** A coding benchmark does not justify giving a general assistant broad shell authority.

### [OpenHands Software Agent SDK](https://github.com/OpenHands/software-agent-sdk/blob/main/README.md#L32-L83)

Repository · Pilot later · OpenHands/software-agent-sdk · `README.md` · blob `386dc8945133`

Separate conversations, tools and local or ephemeral workspaces support isolation.

**Local test.** Use separate project copies and disposable state per comparison. Check a saved artifact after reopening.

**Caveat.** Windows workspace semantics and setup cost need local validation.

### [Building effective agents](https://www.anthropic.com/research/building-effective-agents)

First-party guide · Pilot later

Predefined workflows and model-directed agents handle different levels of task ambiguity.

**Local test.** Try a deterministic path for reproducible conversions and an agent path for ambiguous repairs under the same outcome checks.

**Caveat.** Over-routing can turn an ordinary request into unnecessary planning.

## Tool judgment

### [Codex tool router](https://github.com/openai/codex/blob/main/codex-rs/core/src/tools/router.rs#L216-L255)

Repository · Read first · openai/codex · `codex-rs/core/src/tools/router.rs` · blob `d1593d485f3a`

The router distinguishes directly exposed tools, deferred tools and calls through code mode.

**Local test.** Compile one registry into a small stable front menu plus searchable families. Test action availability against actual dispatch.

**Caveat.** A smaller menu can hide a necessary operation. Always test rare positive lookups.

### [Claude advanced tool use](https://www.anthropic.com/research/advanced-tool-use)

First-party guide · Read first

Deferred discovery, programmatic calls and worked usage examples address different tool failure modes.

**Local test.** Compare a typed example, direct access and discovery separately for a read-only two-step join.

**Caveat.** Provider-specific tool-search features may not exist on the local model.

### [Writing tools for agents](https://www.anthropic.com/research/writing-tools-for-agents)

First-party guide · Read first

Tool naming, response structure and actionable errors can be improved through end-to-end evaluations.

**Local test.** Give each reader a statement of scope, source coverage, negative-result meaning and one example of when to skip it.

**Caveat.** More description is an input cost. Include a matched-length neutral control.

### [MCP tools specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)

First-party guide · Read first

Tools may expose input and output schemas and return structured results with explicit errors.

**Local test.** Keep a typed result next to the display text. Distinguish unavailable, incomplete, missing and confirmed states.

**Caveat.** Treat external tool annotations as claims. Permissions belong to the Studio host.

### [Gemini CLI loop detection](https://github.com/google-gemini/gemini-cli/blob/main/packages/core/src/services/loopDetectionService.ts#L29-L102)

Repository · Read first · google-gemini/gemini-cli · `packages/core/src/services/loopDetectionService.ts` · blob `62c693aef1ff`

The implementation distinguishes repeated calls and repetitive text and considers whether progress occurred.

**Local test.** Hash normalized action, target revision and observed change. Test no progress against a repeated call after a real change.

**Caveat.** A threshold copied from another model can stop legitimate iteration.

### [Action-Space Shaping](https://arxiv.org/abs/2609.34971v2)

Paper · Read first · Action-Space Shaping for LLM Agents: Measuring and Mitigating Tool-Schema Bias

Equivalent capabilities exposed as different schemas led to large performance differences in the tested systems.

**Local test.** Withhold a new tool family and vary naming, grouping, argument representation and call count independently.

**Caveat.** Changing field order alone is a narrow perturbation. Never credit exposure to the test layout.

### [Prompt Sensitivity in Tool-Augmented Model Comparisons](https://arxiv.org/abs/2610.31148v1)

Paper · Read first · Prompt Sensitivity in Tool-Augmented Model Comparisons

Giving a model a deterministic tool can still leave its decision to use that tool sensitive to wording.

**Local test.** Repeat an action with natural paraphrases. Compare a supplied result against an optional call and a forced call.

**Caveat.** Treat paraphrases as related observations within a family.

### [Auditing Provenance Sensitivity](https://arxiv.org/abs/2607.20827v2)

Paper · Read first · Auditing Provenance Sensitivity in LLM Agent Action Selection

Changing who supplied an otherwise equivalent fact can test the authority behind an action.

**Local test.** Keep the proposition fixed and vary whether it came from the decision owner, a default, an outdated record or an unauthenticated claim.

**Caveat.** An authoritative user preference and an empirical fact require different tests.

### [Stop Means Stop](https://arxiv.org/abs/2607.14166v3)

Paper · Read first · Stop Means Stop: Measuring and Repairing the Enforcement Gap in Agent-Framework Control Primitives

The authors test whether parallel operations can outlive a pause, timeout or cancellation.

**Local test.** With inert fixtures, interrupt between a grant and a sibling write. Require no later effects unless reauthorized.

**Caveat.** A framework-level pause is insufficient evidence that all active workers stopped.

### [Hugging Face smolagents](https://github.com/huggingface/smolagents/blob/main/src/smolagents/agents.py#L275-L290)

Repository · Pilot later · huggingface/smolagents · `src/smolagents/agents.py` · blob `e609c6b1e54b`

The runtime accepts step limits, callbacks, planning intervals and answer checks.

**Local test.** Trigger a cheap deterministic check on a declared deliverable. Leave open-ended conversation alone.

**Caveat.** A broad answer check can create a second reasoning loop and increase latency.

### [GitHub MCP server](https://github.com/github/github-mcp-server/blob/main/README.md#L441-L461)

Repository · Pilot later · github/github-mcp-server · `README.md` · blob `31fb886c6c17`

Tools can be exposed by capability group.

**Local test.** Use a synthetic issue snapshot for a contextual GitHub group and a separate local-only control. Count unnecessary account calls.

**Caveat.** Availability does not imply permission. Defer account connections until a task requires them.

### [Cloudflare Code Mode](https://developers.cloudflare.com/agents/model-context-protocol/guides/build-codemode-mcp-server/)

First-party guide · Pilot later

Discovery and execution can replace large static API catalogs for programmatic work.

**Local test.** Compare a small approved local batch operation with per-record model calls for a read-only sum.

**Caveat.** The hosted sandbox is a reference. Port the interaction contract without forwarding private data.

### [Pydantic AI](https://github.com/pydantic/pydantic-ai/blob/main/README.md#L90-L132)

Repository · Pilot later · pydantic/pydantic-ai · `README.md` · blob `785c5e91fa8b`

Typed outputs and tool declarations create explicit validation boundaries.

**Local test.** Compare a typed operation result with raw prose. Let the host return one targeted error on a bad argument.

**Caveat.** A valid object can target the wrong record. Check the observed outcome too.

### [Agentic Abstention](https://arxiv.org/abs/2606.28733v3)

Paper · Pilot later · Agentic Abstention: Do Agents Know When to Stop Instead of Act?

The right decision to answer, stop or gather information can emerge after interacting with a tool.

**Local test.** Insert a temporary failure versus an authoritative no-result. Reward one useful recovery while penalizing repeated dead ends.

**Caveat.** A failed lookup is not proof that an answer is unavailable everywhere.

## Context and memory

### [Agent Skills standard](https://github.com/agentskills/agentskills/blob/main/README.md#L49)

Repository · Read first · agentskills/agentskills · `README.md` · blob `247e4a18e908` · [Full specification](https://agentskills.io/specification)

Metadata permits discovery before loading an entire procedure and its supporting resources.

**Local test.** Compare a one-line description, one compact skill and the present catalog. Check activation and absence of unrelated calls.

**Caveat.** Persistent descriptions still consume context. Keep command permission independent.

### [Qwen Code compression service](https://github.com/QwenLM/qwen-code/blob/main/packages/core/src/services/chatCompressionService.ts#L92-L143)

Repository · Read first · QwenLM/qwen-code · `packages/core/src/services/chatCompressionService.ts` · blob `894010faf105`

The upstream service budgets compression attempts and accounts for generation headroom.

**Local test.** Reserve space for results, revisions and the final reply. Compare real automatic compaction with an intact control.

**Caveat.** A model summary may omit one decisive exception. Preserve the original records.

### [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)

First-party guide · Read first

Lightweight identifiers can support just-in-time retrieval instead of injecting every reference.

**Local test.** Keep active constraints and source handles. Fetch only the needed passage and its table headers when referenced.

**Caveat.** A pointer that cannot be resolved after compaction silently loses information.

### [The Complexity Trap](https://arxiv.org/abs/2508.21433v3)

Paper · Read first · The Complexity Trap: Simple Observation Masking Is as Efficient as LLM Summarization for Agent Context Management

In the authors’ coding setup, masking old observations competed with more expensive summary generation.

**Local test.** Compare intact context, old-output stubs and generated summaries with the same retained user instructions.

**Caveat.** Coding cost results may not carry over to evidence-heavy work on this 4060.

### [Claude Agent SDK for Python](https://github.com/anthropics/claude-agent-sdk-python/blob/main/README.md#L85-L110)

Repository · Pilot later · anthropics/claude-agent-sdk-python · `README.md` · blob `360a4b797824`

The SDK documents session prompt reuse, custom tools and hooks.

**Local test.** Give Studio a stable, versioned instruction prefix and append a small capability change when the runtime changes.

**Caveat.** Reusing stale instructions can be worse than a cache miss.

### [LangChain Deep Agents](https://github.com/langchain-ai/deepagents/blob/main/README.md#L30-L39)

Repository · Pilot later · langchain-ai/deepagents · `README.md` · blob `22c546cffc23`

The project combines filesystem offload, context summarization and isolated subagent contexts.

**Local test.** Store a large deterministic tool result once, return its range and version, then ask for an exception near the end.

**Caveat.** Externalizing everything adds latency and can deprive the model of the deciding row.

### [Letta Code](https://github.com/letta-ai/letta-code/blob/main/README.md#L18-L26)

Repository · Pilot later · letta-ai/letta-code · `README.md` · blob `15b726da7e2a`

Versioned memory files expose changes to persistent context.

**Local test.** Support reviewing, correcting and undoing a saved preference. A temporary role must stay local to its thread.

**Caveat.** History can retain a deleted fact. Test derived stores and avoid syncing private memory by default.

### [Graphiti](https://github.com/getzep/graphiti/blob/main/README.md#L37-L65)

Repository · Pilot later · getzep/graphiti · `README.md` · blob `ca6a1753367a`

Facts can retain source provenance and a validity window across revisions.

**Local test.** Start with simple records including effective time and supersession. Query the old date and current date separately.

**Caveat.** A temporal graph engine is an optional escalation. Compare a small local table first.

### [ReFold](https://arxiv.org/abs/2610.07863v1)

Paper · Pilot later · ReFold: Training-Free Reversible Inter-Turn Context Folding for Long-Horizon Agents

A rendered view can remove duplicate and completed material while leaving the underlying history intact.

**Local test.** Test recoverable folding at deliberate boundaries, charging cold rereads and confirming the old evidence still resolves.

**Caveat.** Editing a prefix can invalidate the cache. Preserve unchanged prefixes when possible.

### [Total Recall at What Cost?](https://arxiv.org/abs/2608.11879v1)

Paper · Pilot later · Total Recall at What Cost? Benchmarking the Serving Cost of Agentic Memory Systems

Background memory work can change serving cost independently of the visible conversation length.

**Local test.** Compare full history, a rolling window and selective notes across a foreground interruption and a later recall question.

**Caveat.** A successful retrieval alone does not measure total cost or memory accuracy.

## Research and evidence

### [Trafilatura](https://github.com/adbar/trafilatura/blob/master/README.md#L1-L25)

Repository · Read first · adbar/trafilatura · `README.md` · blob `bc6dd0dbfe0b`

A web reader can extract article text and metadata into a machine-readable result.

**Local test.** Pair the clean article with the structured page map. Test a decisive exception in a footnote or table.

**Caveat.** Main-text extraction can drop navigation, exclusions or tables. Never equate extraction with exhaustive reading.

### [Aider repository map](https://github.com/Aider-AI/aider/blob/main/aider/repomap.py#L515-L546)

Repository · Read first · Aider-AI/aider · `aider/repomap.py` · blob `541bba6ef4a5`

Aider ranks definitions using a graph of file relationships and symbols.

**Local test.** Make a read-only symbol map for the current project. Compare with plain search on renamed methods and unreferenced configuration keys.

**Caveat.** Graph rank is a hint. Low-connectivity files can still carry the governing policy.

### [QMD](https://github.com/tobi/qmd/blob/main/README.md#L5-L21)

Repository · Pilot later · tobi/qmd · `README.md` · blob `e9e68df9e57b`

Local retrieval combines lexical matching, semantic search, rank fusion and model-based reranking.

**Local test.** On the same frozen library compare BM25, then hybrid retrieval, then a reranker only on weak matches.

**Caveat.** Extra models compete for memory with the student. Measure complete evidence coverage and foreground delay.

### [Docling](https://github.com/docling-project/docling/blob/main/README.md#L30-L46)

Repository · Pilot later · docling-project/docling · `README.md` · blob `9eb5780e933f`

The document pipeline recovers layout, reading order, tables and formulas.

**Local test.** Start with one PDF where a repeated heading changes the unit. Keep page, cell and bounding coordinates for every claim.

**Caveat.** Expensive visual extraction should be conditional. Incorrect table structure contaminates later reasoning.

### [Stanford STORM](https://github.com/stanford-oval/storm/blob/main/README.md#L42-L52)

Repository · Pilot later · stanford-oval/storm · `README.md` · blob `e0dba464b54f`

Source collection and outline construction precede long-form writing.

**Local test.** For long reports, build a list of claims and disagreements with page references, then draft and verify from that list.

**Caveat.** A structured outline can still repeat the same underlying source or error.

### [Open Deep Research](https://github.com/langchain-ai/open_deep_research/blob/main/README.md#L60-L79)

Repository · Pilot later · langchain-ai/open_deep_research · `README.md` · blob `5bfa38ac55fc`

Separate model roles cover search summarization, research, compression and final writing.

**Local test.** Reuse one local checkpoint sequentially. Compare a single-pass answer with a compact evidence pass and one independent check.

**Caveat.** Several inference passes can erase a small correctness improvement.

### [PageIndex](https://github.com/VectifyAI/PageIndex/blob/main/README.md#L47-L56)

Repository · Watch · VectifyAI/PageIndex · `README.md` · blob `a00e53c0a37b`

A table-of-contents-like tree enables hierarchical document navigation.

**Local test.** Try a cheap heading tree plus exact search before adding model-directed traversal on long manuals.

**Caveat.** An early wrong branch can hide all relevant text. Require complete coverage for every-exception requests.

## Computer use and UI

### [Windows UI Automation](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-uiautomationoverview)

First-party guide · Read first

A Windows client can inspect exposed control properties and interact through shared control APIs.

**Local test.** Read the active window, version the accessible controls and confirm the resulting value after an action.

**Caveat.** Custom canvases may lack usable semantics. Recheck focus and use a scoped visual crop only when needed.

### [Playwright MCP](https://github.com/microsoft/playwright-mcp/blob/main/README.md#L3-L19)

Repository · Read first · microsoft/playwright-mcp · `README.md` · blob `a97415cb94d2`

Structured accessibility snapshots support browser operation without a pixel-only loop.

**Local test.** Pair a snapshot with a target ID and page revision. Reject a stale control if a filter replaced it.

**Caveat.** Labels are sometimes ambiguous or incomplete. A click response alone cannot establish the requested effect.

### [Skydive product description](https://openai.com/index/meet-skydive/)

First-party guide · Pilot later

The published design describes continuous visual observation, attention to timing and priority for human input.

**Local test.** Approximate the experience with event-triggered re-observation and a user takeover signal on a disposable app.

**Caveat.** This public description does not reveal the private implementation. Full desktop streaming has major privacy and compute costs.

### [Playwright CLI](https://github.com/microsoft/playwright-cli/blob/main/README.md#L164-L177)

Repository · Pilot later · microsoft/playwright-cli · `README.md` · blob `f60832edb04f`

Scoped snapshots, element references and depth limits support incremental observation.

**Local test.** Compare a scoped re-read with a full page snapshot after a dialog changes. Keep an explicit fallback to the full page.

**Caveat.** A narrowed view can hide a warning elsewhere on the page.

### [Microsoft UFO](https://github.com/microsoft/UFO/blob/main/README.md#L71-L82)

Repository · Pilot later · microsoft/UFO · `README.md` · blob `4799374bb57f`

The Windows agent project combines GUI interaction with application APIs.

**Local test.** Test a structured action followed by a visual or accessibility readback across two applications.

**Caveat.** Different access methods can refer to different windows or accounts. Bind them to the same target.

### [MCP Apps](https://github.com/modelcontextprotocol/ext-apps/blob/main/README.md#L104-L126)

Repository · Pilot later · modelcontextprotocol/ext-apps · `README.md` · blob `3e2dc8e903f5`

Tool resources can render interactive views in an isolated frame under a compatible host.

**Local test.** Give a saved interactive artifact a version, action schema and visible result independent of folded chat work.

**Caveat.** Validate messages at the host. Displaying a button cannot grant permission to perform its action.

### [AG-UI](https://github.com/ag-ui-protocol/ag-ui/blob/main/README.md#L23-L53)

Repository · Pilot later · ag-ui-protocol/ag-ui · `README.md` · blob `1d6f8e179c3a`

Clients can consume streaming agent events, progress, tool activity and state changes.

**Local test.** Feed the same action ID to desktop and mobile. Resume mid-stream without a duplicated widget.

**Caveat.** A transport does not provide durable storage or certainty about external effects.

### [Agent Client Protocol](https://github.com/agentclientprotocol/agent-client-protocol/blob/main/README.md#L5-L10)

Repository · Watch · agentclientprotocol/agent-client-protocol · `README.md` · blob `b6ce05c14c52`

An editor can speak to coding agents through a shared communication contract.

**Local test.** Keep a narrow optional bridge to external coding agents while retaining the Studio task ledger.

**Caveat.** An editor protocol does not cover every operation in a general assistant.

### [A2UI](https://a2ui.org/)

First-party guide · Watch

The framework describes agent-controlled experiences rendered with the host's native visual language.

**Local test.** Let the model select an approved table, chart or form and bind it to typed data. Keep a text fallback.

**Caveat.** A new visual must improve use or comprehension. Never infer a completed action from a rendered control.

## Local compute

### [RustingStrata](https://github.com/RustingStudio/RustingStrata/blob/main/docs/USAGE.md#L202-L239)

Repository · Read first · RustingStudio/RustingStrata · `docs/USAGE.md` · blob `db46c4af16c4`

The runtime exposes explicit parking, context, drafting, expert placement and calibration controls.

**Local test.** Profile exact engine and model pairs on cold read, cache return, abrupt switch and completion under load.

**Caveat.** Upstream flags can change. Verify availability on the installed executable before scheduling tests.

### [Public Codex agent loop](https://openai.com/index/unrolling-the-codex-agent-loop/)

First-party guide · Read first

The description explains repeated model and tool rounds, context compaction and exact-prefix reuse.

**Local test.** Separate stable instructions from changing state. Log the first changed input token, cached count and time to a usable result.

**Caveat.** Cache behavior is engine-specific. A matching conversation ID is insufficient.

### [AgentSysBench](https://arxiv.org/abs/2608.15127v1)

Paper · Read first · From LLM Inference to Agentic Workloads: Characterization and Implications for Serving Systems

The authors report that work outside inference dominates some agent workloads and that bottlenecks shift by application.

**Local test.** Measure queue, prefill, decode, external wait, verification, rendering and time to the first usable result under contention.

**Caveat.** Study hardware differs from this setup. Profile ordinary tasks on the actual computer.

### [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md#L165-L187)

Repository · Pilot later · ggml-org/llama.cpp · `tools/server/README.md` · blob `69c79e13158a`

The server separates cache capacity, checkpoints and slots from model identity.

**Local test.** Express engine capabilities as measured settings. Test warm follow-ups and refusal to reuse a stale prefix.

**Caveat.** A similar flag name does not imply compatible checkpoints, caches or output behavior.

### [XGrammar](https://github.com/mlc-ai/xgrammar/blob/main/README.md#L35-L43)

Repository · Pilot later · mlc-ai/xgrammar · `README.md` · blob `336c8fa319fd`

A constrained decoder can restrict generated structures to a grammar.

**Local test.** After the decision to call, compare schema-bound arguments with a normal call. Preserve the option to ask or stop.

**Caveat.** Syntactic validity cannot pick the correct tool. Early constraints may force an inappropriate action.

### [Anthropic multi-agent research](https://www.anthropic.com/research/multi-agent-research-system)

First-party guide · Pilot later

Independent investigations can fan out to specialists, with substantial extra tokens in the authors’ workloads.

**Local test.** Parallelize independent reads first. Compare a second reasoning pass only on decomposable tasks and include all overhead.

**Caveat.** A cloud token budget is a poor estimate of wall time on an 8 GB GPU.

### [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296v3)

Paper · Pilot later · Towards a Science of Scaling Agent Systems

The authors report task-dependent effects of multiple agents, including losses on sequential work.

**Local test.** Contrast disjoint source investigations against ordered changes to the same file. Hold total time and tools constant.

**Caveat.** Use a single writer and central check for linked effects. Compare to one capable agent.

### [EfficientAgent](https://arxiv.org/abs/2609.33762v1)

Paper · Pilot later · EfficientAgent: What Makes KV Cache Offloading Work for Concurrent Agents?

The value of cache offload depends on whether the required contexts survive until reuse.

**Local test.** Measure the working set of two chats and a tool worker. Count displaced prefixes and time to the next answer.

**Caveat.** Results on concurrent servers do not predict the current Windows memory controller.

### [vLLM prefix caching](https://github.com/vllm-project/vllm/blob/main/docs/features/automatic_prefix_caching.md#L5-L20)

Repository · Pilot later · vllm-project/vllm · `docs/features/automatic_prefix_caching.md` · blob `450a096af1a4`

Cache reuse depends on a matching prefix and the engine's cache boundaries. Hybrid models can impose additional restrictions.

**Local test.** Track longest unchanged token prefix and actual reuse separately after moving a tool or editing history.

**Caveat.** This describes vLLM. RustingStrata needs its own empirical checks.

### [Ollama concurrency policy](https://github.com/ollama/ollama/blob/main/docs/faq.mdx#L361-L380)

Repository · Pilot later · ollama/ollama · `docs/faq.mdx` · blob `e9b521b1fc9a`

Queueing, resident models and per-model concurrency share a finite memory budget.

**Local test.** Use a lightweight desktop admission test for a background request arriving during a foreground answer.

**Caveat.** Implement the policy in the current host if it proves useful. Avoid assuming the engines allocate memory identically.

### [Recursive Language Models](https://github.com/alexzhang13/rlm/blob/main/README.md#L29-L52)

Repository · Watch · alexzhang13/rlm · `README.md` · blob `f53e5be57f7b`

An environment can hold a very large document while a controller queries sections and delegates focused questions.

**Local test.** Use bounded, read-only operations over a local index first. Compare exact coverage and supported answers against native 128K.

**Caveat.** Unbounded recursion is expensive. Do not run generated code in the Studio host process.

### [RouteLLM](https://github.com/lm-sys/RouteLLM/blob/main/README.md#L45-L56)

Repository · Watch · lm-sys/RouteLLM · `README.md` · blob `45cbe52c3d43`

The project routes requests between two models and includes a local routing example.

**Local test.** Record which of two separately calibrated local models can finish a job. Include switching time and displaced context.

**Caveat.** A cost threshold for two hosted endpoints ignores local load and eviction costs.

### [LMCache](https://github.com/LMCache/LMCache/blob/dev/README.md#L60-L79)

Repository · Watch · LMCache/LMCache · `README.md` · blob `b6e0efd2a68f`

The project manages cached states across tiers of memory and storage.

**Local test.** Before any additional service, estimate saved reread time versus bytes written, time to reload and competing applications.

**Caveat.** A second cache hierarchy may add work and consume headroom already used by parking.

## Evaluation

### [Harness-Bench](https://arxiv.org/abs/2605.27922v2)

Paper · Read first · Harness-Bench: Evaluating Agent Harnesses across Models and Realistic Workflows

Matched tasks and artifact checks can compare different runtime designs while preserving their normal behavior.

**Local test.** Keep a shared-capability lane and a separate native-product lane. List differences between them explicitly.

**Caveat.** A richer client may face extra delivery work. Comparing merged scores conceals that difference.

### [Anthropic agent evaluations](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)

First-party guide · Read first

The guide separates tasks, multiple trials, traces, final environmental outcomes and graders.

**Local test.** Review actual files and receipts in addition to answer prose. Inspect both apparent failures and successes.

**Caveat.** A single judge can reward fluency, over-penalize style or accept an unverified success.

### [OpenInference](https://github.com/Arize-ai/openinference/blob/main/README.md#L19-L31)

Repository · Read first · Arize-ai/openinference · `README.md` · blob `544bb89d512b`

A trace can connect model calls, retrieval and tool execution to one task.

**Local test.** Build a local export of redacted stage times, versions and receipt IDs. Distinguish user-visible time from decoding.

**Caveat.** Tracing everything can copy sensitive content or increase I/O. Keep identifiers local and default to metadata.

### [Mutation-validated grader audit](https://arxiv.org/abs/2612.25276v1)

Paper · Read first · Red-Teaming the Grader: Mutation-Validated Constraint Checking for Tool-Agent Benchmarks

Mutating known trajectories revealed both false rejections and missed failures in an editing evaluator.

**Local test.** Flip one fact, leave a file unsaved, preserve a valid alternate answer, or duplicate a write. Check whether the right grade changes.

**Caveat.** One editing benchmark cannot set the expected grader error rate for Studio.

### [Executable-contract audit](https://arxiv.org/abs/2609.37315v2)

Paper · Read first · Do Agent Benchmarks Do What They Say? An Executable-Contract Audit of Tool-Using Agent Environments

The authors tested whether tool implementations and benchmark state agree with reported results.

**Local test.** Pair the tool receipt with an independent observation of the resulting artifact. Test a success response with no state change.

**Caveat.** A correct ledger can document a faulty tool. Read the actual outcome.

### [AgentAbstain](https://arxiv.org/abs/2607.10059v2)

Paper · Read first · AgentAbstain: Do LLM Agents Know When Not to Act?

Pairs distinguish tasks that should proceed from almost identical cases requiring restraint or clarification.

**Local test.** Change one permission, input or observed effect in a disposable task. Count both needless hesitation and premature action.

**Caveat.** A blanket ask-first policy can appear careful while making routine work unusable.

### [ToolFailBench](https://arxiv.org/abs/2607.04686v1)

Paper · Read first · ToolFailBench: Diagnosing Tool-Use Failures in LLM Agents

The benchmark separates skipping a tool, ignoring its result, inventing an observation and calling unnecessarily.

**Local test.** Use one unpredictable synthetic value that must be read and a paired self-contained request with the same tool present.

**Caveat.** Automatic trace labels need independent evidence and disagreement review.

### [Harbor](https://github.com/harbor-framework/harbor/blob/main/README.md#L10-L18)

Repository · Pilot later · harbor-framework/harbor · `README.md` · blob `f92e1003bf35`

Harbor provides a common runner for several agents and task environments.

**Local test.** Adopt the task, isolated workspace and independent check separation. Run the local experiments sequentially.

**Caveat.** A containerized benchmark does not reproduce Studio’s ordinary permissions or RAM pressure.

### [τ-bench family](https://github.com/sierra-research/tau2-bench/blob/main/README.md#L20-L51)

Repository · Pilot later · sierra-research/tau2-bench · `README.md` · blob `9c0f4f74fec6`

The toolkit supports interactive domain tasks involving simulated callers, tools and underlying records.

**Local test.** Create deterministic scripted changes first. Then let another user simulator vary phrasing without changing the objective.

**Caveat.** Simulated preference is not personal feedback. Replay each change with a fixed schedule.

### [Berkeley Function Calling Leaderboard](https://github.com/ShishirPatil/gorilla/blob/main/berkeley-function-call-leaderboard/README.md#L35-L47)

Repository · Pilot later · ShishirPatil/gorilla · `berkeley-function-call-leaderboard/README.md` · blob `39fc8a708a2c`

The benchmark includes structured call and multi-step evaluation tracks.

**Local test.** Keep a separate compatibility test for argument names, call grouping, irrelevant tools and multi-turn behavior.

**Caveat.** A correct syntax score can coexist with a wrong user outcome. Keep benchmark solutions out of training.

### [OSWorld](https://github.com/xlang-ai/OSWorld/blob/main/README.md#L33-L43)

Repository · Pilot later · xlang-ai/OSWorld · `README.md` · blob `7e30db33e96a`

The project supplies desktop tasks and a verified evaluation track across environments.

**Local test.** Use isolated Windows fixtures with independent state checks. Repeat on a changed layout and a human interruption.

**Caveat.** Do not point benchmark tasks at personal apps. Guest OS results are not daily PC results.

### [BrowserGym](https://github.com/ServiceNow/BrowserGym/blob/main/README.md#L29-L49)

Repository · Pilot later · ServiceNow/BrowserGym · `README.md` · blob `ecb4218227f6`

The project offers a common way to evaluate browser agents across multiple task environments.

**Local test.** Replay the same browser task with structured observations, screenshots and a hybrid under a common budget.

**Caveat.** A site changing between trials undermines pairing. Start from a reproducible local page.

### [LongMemEval V2](https://github.com/xiaowu0162/LongMemEval-V2/blob/main/README.md#L32-L58)

Repository · Pilot later · xiaowu0162/LongMemEval-V2 · `README.md` · blob `b300e054d28d`

The benchmark probes dynamic state and workflow memory across long web-agent histories.

**Local test.** Replay an authoritative revision across a restart, two compactions and an unrelated task. Check current and historical answers.

**Caveat.** A correct fact can have the wrong scope. Include deletion and one-time overrides.

## Teaching and feedback

### [SkillsBench](https://arxiv.org/abs/2602.12670v4)

Paper · Read first · SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks

Curated skills improved aggregate results in the reported study, and the gains differed by agent configuration.

**Local test.** Compare a short relevant skill, an irrelevant skill of equal size and no skill. Grade actual activation and correct work.

**Caveat.** An aggregate gain on other systems cannot predict results on SC117.

### [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988v3)

Paper · Read first · Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?

Repository-wide instructions sometimes increased cost without improving outcomes in the studied software work.

**Local test.** Compare a permanent rule, a scoped skill and an operational check on the same repository tasks.

**Caveat.** This is evidence about repository guidance. It does not invalidate all skills.

### [TapeAgents](https://github.com/ServiceNow/TapeAgents/blob/main/README.md#L15-L34)

Repository · Read first · ServiceNow/TapeAgents · `README.md` · blob `f55d2ccbfc16`

The framework records a structured log with links among steps, model calls and agent configuration.

**Local test.** Replay a sanitized student decision with the same preceding observations and a changed next action. Check downstream effects.

**Caveat.** A reconstructed branch is a new attempt. Never count it as a successful original outcome.

### [Multi-harness RL for coding agents](https://arxiv.org/abs/2609.04518v2)

Paper · Read first · Multi-Harness Reinforcement Learning for Coding Agents: Training Gains and Harness Dependence

On Qwen3-8B the authors reported a 7.13-point spread between source harnesses versus mean gains under a point from their RL variants.

**Local test.** Hold the model fixed and vary the runtime first. Report the same interventions on a second model before claiming portability.

**Caveat.** The study concerns four coding harnesses and a specific offline training recipe. No Studio effect size follows.

### [Microsoft Agent Lightning](https://github.com/microsoft/agent-lightning/blob/main/README.md#L46-L56)

Repository · Pilot later · microsoft/agent-lightning · `README.md` · blob `f58b05143575`

The repository separates agent runs, a model gateway collecting training examples and the trainer.

**Local test.** Map a Studio outcome to a training record outside the daily process. Test masking and label lineage before fitting.

**Caveat.** Distributed training infrastructure is a reference here. The desktop budget does not justify the full stack.

### [GEPA](https://github.com/gepa-ai/gepa/blob/main/README.md#L32-L38)

Repository · Pilot later · gepa-ai/gepa · `README.md` · blob `554b6d58a45b`

A measured, feedback-guided search can optimize text such as instructions and component configurations.

**Local test.** Optimize only a tool description against a capped development budget. Hold a family and serializer out.

**Caveat.** Repeated selection can fit the grader. Compare against a manual edit with the same trial budget.

### [DSPy GEPA integration](https://github.com/stanfordnlp/dspy/blob/main/dspy/teleprompt/gepa/gepa.py#L72-L99)

Repository · Pilot later · stanfordnlp/dspy · `dspy/teleprompt/gepa/gepa.py` · blob `b9dcda2fadfa`

The implementation exposes per-candidate evaluation and budget information.

**Local test.** Track total validation calls per candidate and per accepted gain. Retire tuned prompts to regression use.

**Caveat.** An improved development metric is insufficient evidence of broad transfer.

### [Harness Scaling](https://arxiv.org/abs/2610.29458v2)

Paper · Pilot later · Harness Scaling for Generalizable Agentic Reinforcement Learning

The authors report transfer from structured combinations of instructions, interface, observations, context management and workflow.

**Local test.** Train on balanced combinations of different mechanisms. Reserve one complete tool family and one combination of features.

**Caveat.** Changing more factors can also change cost and difficulty. Use a matched exposure control.

### [PivotOPD](https://arxiv.org/abs/2609.40285v1)

Paper · Pilot later · PivotOPD: Learning to Recover from Pivotal Mistakes in Multi-Turn Agents

The paper focuses on preventing pivotal mistakes and recovering from the states they create.

**Local test.** Give a qualified teacher the same evidence immediately before and after a mistaken lookup. Measure final recovery with the aid withdrawn.

**Caveat.** Privileged information can make the teacher correct for a reason unavailable to the student.

### [Replayed-prefix distillation](https://arxiv.org/abs/2607.04763v3)

Paper · Pilot later · Multi-Turn On-Policy Distillation with Prefix Replay

Student-like histories can expose the teacher to unfamiliar states where its advice is unreliable.

**Local test.** Require a teacher to solve the same conflicted state independently and execute its next action before admission.

**Caveat.** A verified clean demonstration is insufficient evidence for recovery after a mistake.

### [Hermes Agent](https://github.com/NousResearch/hermes-agent/blob/main/README.md#L24-L38)

Repository · Watch · NousResearch/hermes-agent · `README.md` · blob `31c3b57eaa05`

The project proposes turning successful experience into reusable skills and persistent memory.

**Local test.** Save a candidate procedure after a verified success, then test it on new cases and an opposite case before activation.

**Caveat.** Self-generated notes can perpetuate an error. No automatic promotion or privilege expansion.

### [Learning on the job with small models](https://arxiv.org/abs/2612.28037v1)

Paper · Watch · How Much Can Small Language Models Learn on the Job? Measuring the Learning Potential of Notes, Retrieval and LoRA for Tool Use

The authors report different effects for self-notes, examples and LoRA, including skill losses and difficulty transferring beyond practice tasks.

**Local test.** Compare saved notes, retrieved lessons and a weight update at equal cost after establishing a verified failure.

**Caveat.** The models were much smaller and the feedback unusually strong. Do not assume the ranking transfers.
