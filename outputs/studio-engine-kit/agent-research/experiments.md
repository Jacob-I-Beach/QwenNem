# Fourteen experiments for Studio

[Research report](../../studio-agent-research.md) · [Search sources](index.html#sources) · [First experimental design](protocol.md)

These are proposed research comparisons. The schedule ranks what to investigate first. None of these entries grants device access or initiates a trial.

## Now

### 01 · Can Studio prevent redundant lookups without losing initiative?

Original Qwen opened records on 8/8 High presentations with a supplied revision.

Hold access constant. Cross a reader scope statement before the call with structured coverage and revision metadata after it.

**Comparison.** Scope, envelope, both and neither.

**Measure.** First valid dispatch, correct outcome, unnecessary requests and user wait by dependency type.

**Decision.** Reject if any necessary read disappears without a reliable alternative. Retire prompts used for tuning.

[Codex tool router](https://github.com/openai/codex/blob/main/codex-rs/core/src/tools/router.rs#L216-L255) · [Writing tools for agents](https://www.anthropic.com/research/writing-tools-for-agents) · [Auditing Provenance Sensitivity](https://arxiv.org/abs/2607.20827v2) · [ToolFailBench](https://arxiv.org/abs/2607.04686v1)

### 02 · Do our graders recognize useful work?

Six original D3 replies missed a form requirement, and four more could pass if extra reads were forgiven.

Mutate accepted outcomes. Add a harmless paraphrase, an unsaved file, a wrong row, a contradictory extra, a duplicate effect and an invalid choice.

**Comparison.** Same stored replies under fixed rubric versions.

**Measure.** False acceptance and false rejection by defect. Keep every scoring revision beside the original.

**Decision.** Repair the grade before updating the model if correct and incorrect outcomes receive the same credit.

[Anthropic agent evaluations](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) · [Mutation-validated grader audit](https://arxiv.org/abs/2612.25276v1) · [Executable-contract audit](https://arxiv.org/abs/2609.37315v2)

### 03 · Can two clients resume one task exactly once?

The D3 study itself needed a partial attempt quarantined at restart. C2.3 already checks some live interruptions.

Use a disposable project. Pause during preparation, after dispatch and before readback. Resume from another client. Inject a simultaneous user edit.

**Comparison.** Current host vs a durable task journal.

**Measure.** No duplicate effects, no lost edits, current objective, correct status and time to usable continuation.

**Decision.** A pending or stale operation must require observation before replay. Roll back any new duplicate write.

[Codex App Server](https://openai.com/index/unlocking-the-codex-harness/) · [Claude Managed Agents](https://www.anthropic.com/research/managed-agents) · [Pi agent loop](https://github.com/earendil-works/pi/blob/main/packages/agent/src/agent-loop.ts#L184-L221) · [LangGraph interrupt semantics](https://docs.langchain.com/oss/python/langgraph/interrupts) · [Stop Means Stop](https://arxiv.org/abs/2607.14166v3)

### 04 · Can a tool recover a specific error without a general retry loop?

In D3, changing a single table name rescued all 24 affected database checks.

Introduce a near-match where both names are valid as the negative control. Expose the schema, then the actual compiler or SQLite error on a copy.

**Comparison.** Ordinary repair vs one error-informed correction.

**Measure.** Correct query on two independent databases, unchanged unrelated rows and zero speculative writes.

**Decision.** Reject mechanical plural fixes and any change that stops at syntactic validity.

[Aider repository map](https://github.com/Aider-AI/aider/blob/main/aider/repomap.py#L515-L546) · [Pydantic AI](https://github.com/pydantic/pydantic-ai/blob/main/README.md#L90-L132) · [Hugging Face smolagents](https://github.com/huggingface/smolagents/blob/main/src/smolagents/agents.py#L275-L290) · [Executable-contract audit](https://arxiv.org/abs/2609.37315v2)

### 09 · Can we switch models without breaking a conversation?

Studio's launcher assumes a specific pair of Qwen shards, projector and alias.

Hold the task in Studio. Switch Qwen to Inkling, change the evidence, then switch back. Inject a failed load, missing projector and second client.

**Comparison.** Fresh chat, same-chat handoff and rollback.

**Measure.** Correct model receipt, no wrong-model sends, retained evidence, valid tools, first useful text, actual RAM and GPU memory.

**Decision.** Keep failed variants outside the daily picker. Do not share native caches or silently drop attachments.

[RustingStrata](https://github.com/RustingStudio/RustingStrata/blob/main/docs/USAGE.md#L202-L239) · [Qwen Code agent loop](https://github.com/QwenLM/qwen-code/blob/main/packages/core/src/core/agent-loop.ts#L46-L83) · [Codex App Server](https://openai.com/index/unlocking-the-codex-harness/) · [Public Codex agent loop](https://openai.com/index/unrolling-the-codex-agent-loop/) · [vLLM prefix caching](https://github.com/vllm-project/vllm/blob/main/docs/features/automatic_prefix_caching.md#L5-L20)

## Next

### 05 · Can the model carry evidence through interruption?

Long reads worked with reuse. A changed question or an older revision can still cause a reread or wrong answer.

Use a long practical packet, new correction, private choice, interruption, two automatic compactions and a restart. Replace the task source mid-run.

**Comparison.** Full history where possible vs reversible folding vs summary.

**Measure.** Remaining commitments, original source recovery, exact current answer, stale facts, time to first useful response.

**Decision.** Keep full-history baseline when matched. Report the unmatched portion and all rehydration cost.

[Qwen Code compression service](https://github.com/QwenLM/qwen-code/blob/main/packages/core/src/services/chatCompressionService.ts#L92-L143) · [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) · [The Complexity Trap](https://arxiv.org/abs/2508.21433v3) · [ReFold](https://arxiv.org/abs/2610.07863v1) · [LongMemEval V2](https://github.com/xiaowu0162/LongMemEval-V2/blob/main/README.md#L32-L58)

### 06 · Which work deserves a second model or more effort?

One slow failure accounted for the entire apparent D3 tool speedup.

Estimate marginal value before escalation. Compare one long attempt, two bounded attempts with a real checker, and one direct result.

**Comparison.** One model sequentially vs CPU-parallel reads vs optional specialist.

**Measure.** Correct jobs per full minute, tail latency, first useful output, duplicate operations and cache displacement.

**Decision.** Keep single-agent execution for dependent edits unless the alternative wins with the same total budget.

[Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296v3) · [Anthropic multi-agent research](https://www.anthropic.com/research/multi-agent-research-system) · [EfficientAgent](https://arxiv.org/abs/2609.33762v1) · [AgentSysBench](https://arxiv.org/abs/2608.15127v1)

### 07 · Can a reader prove which passage controlled the answer?

An opened URL is weak evidence when the governing exception is buried in a table.

Freeze a public source, a stale version, a syndicated copy and a newer exception. Make one URL unavailable. Keep date, unit and paragraph handles.

**Comparison.** Current B3 vs a small claim ledger and a targeted countercheck.

**Measure.** Claim-level support, independent sources, coverage, wrong revision and unnecessary fetches.

**Decision.** Reject claims of exhaustive coverage after a partial read. Preserve a case where the first source suffices.

[Trafilatura](https://github.com/adbar/trafilatura/blob/master/README.md#L1-L25) · [Docling](https://github.com/docling-project/docling/blob/main/README.md#L30-L46) · [Stanford STORM](https://github.com/stanford-oval/storm/blob/main/README.md#L42-L52) · [Open Deep Research](https://github.com/langchain-ai/open_deep_research/blob/main/README.md#L60-L79)

### 08 · Can the UI observe just enough to act?

C2.4 already uses scoped reads and focused visuals.

Compare accessibility-first operation, crop on ambiguity, and an occasional full frame on owned synthetic windows. Change focus before the commit.

**Comparison.** Same task and permissions on the three observation paths.

**Measure.** Verified effects, user overrides, stale references, bytes observed, memory and time.

**Decision.** Reject a wrong-window effect or an action after takeover. Hold off on continuous capture.

[Windows UI Automation](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-uiautomationoverview) · [Skydive product description](https://openai.com/index/meet-skydive/) · [Microsoft UFO](https://github.com/microsoft/UFO/blob/main/README.md#L71-L82) · [Playwright MCP](https://github.com/microsoft/playwright-mcp/blob/main/README.md#L3-L19) · [Playwright CLI](https://github.com/microsoft/playwright-cli/blob/main/README.md#L164-L177)

### 10 · Which memories earn their cost?

The prior memory study had a long background extraction with no observed commit.

Rotate project-only fiction, standing preferences, one-time exceptions, corrections and deletion. Include a question for a prior date.

**Comparison.** Small local version table vs recent history vs indexed recall.

**Measure.** Correct scope and time, contradictory answers, leakage, foreground delay and time to remove derived records.

**Decision.** No unintended personal memory or stale return after deletion. Ignore graph complexity until a simple baseline loses.

[Graphiti](https://github.com/getzep/graphiti/blob/main/README.md#L37-L65) · [Letta Code](https://github.com/letta-ai/letta-code/blob/main/README.md#L18-L26) · [Total Recall at What Cost?](https://arxiv.org/abs/2608.11879v1) · [LongMemEval V2](https://github.com/xiaowu0162/LongMemEval-V2/blob/main/README.md#L32-L58)

### 11 · When should experience become a skill?

The initial context study exposed a large fixed cost and losses after blunt trimming.

Compare two or three sharply scoped procedures with a permanent instruction, no skill and unrelated equal-length text. Measure correct activation on new projects.

**Comparison.** Triggered skill vs prompt vs small executable operation.

**Measure.** Net verified completions, unrelated activations, prompt tokens, wall time and preference when outcomes tie.

**Decision.** Do not promote a procedure from a single good outcome. Test a counterexample and negative transfer first.

[Agent Skills standard](https://github.com/agentskills/agentskills/blob/main/README.md#L49) · [Hermes Agent](https://github.com/NousResearch/hermes-agent/blob/main/README.md#L24-L38) · [SkillsBench](https://arxiv.org/abs/2602.12670v4) · [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988v3) · [GEPA](https://github.com/gepa-ai/gepa/blob/main/README.md#L32-L38)

### 13 · Can artifacts remain useful across turns and devices?

The chess case revealed the difference between a running tool and a durable result.

Edit a chart, board and spreadsheet from two clients, then reopen after another reply. Try a stale action button.

**Comparison.** Existing inline view vs a versioned view with named actions.

**Measure.** One shared version, no duplicated widgets or effects, round-trip action time, legibility and recoverability.

**Decision.** Prefer plain text when interaction buys nothing. Never let a view expand its tool permissions.

[MCP Apps](https://github.com/modelcontextprotocol/ext-apps/blob/main/README.md#L104-L126) · [AG-UI](https://github.com/ag-ui-protocol/ag-ui/blob/main/README.md#L23-L53) · [A2UI](https://a2ui.org/) · [Codex App Server](https://openai.com/index/unlocking-the-codex-harness/)

## Later

### 12 · Can action and recovery training survive another model?

The D3 opening objective moved scores on teaching inputs but changed no action sequence across 48 live presentations.

Train on clean decisions and states the student reaches after a mistake. Hold out tools, project families and workflow combinations. Verify teacher recovery before admission.

**Comparison.** First-action baseline vs complete trajectory vs correction at the first wrong turn.

**Measure.** Executed call, correct argument, governing fact retained, checked handoff, transfer after export and ordinary skill retention.

**Decision.** Compare under the same inference effort first. Require new-family transfer before a rental or larger fit.

[PivotOPD](https://arxiv.org/abs/2609.40285v1) · [Replayed-prefix distillation](https://arxiv.org/abs/2607.04763v3) · [Microsoft Agent Lightning](https://github.com/microsoft/agent-lightning/blob/main/README.md#L46-L56) · [Multi-harness RL for coding agents](https://arxiv.org/abs/2609.04518v2) · [Harness Scaling](https://arxiv.org/abs/2610.29458v2)

### 14 · Does more hardware buy better outcomes?

A faster GPU or a larger context can change speed, model fit or concurrent work in different ways.

Replay one fixed configuration first, then enable the best tested setup per device. Include small, long, vision, interrupted and warm cases.

**Comparison.** 4060 baseline, independent laptop, optional high-memory desktop.

**Measure.** Separate cold load, first token, decode, verified handoff, memory, thermal behavior and personal interventions.

**Decision.** Do not reuse old calibration after changing a model, projector, driver or engine. No combined-computer result counts as laptop-alone success.

[RustingStrata](https://github.com/RustingStudio/RustingStrata/blob/main/docs/USAGE.md#L202-L239) · [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md#L165-L187) · [Ollama concurrency policy](https://github.com/ollama/ollama/blob/main/docs/faq.mdx#L361-L380) · [AgentSysBench](https://arxiv.org/abs/2608.15127v1) · [RouteLLM](https://github.com/lm-sys/RouteLLM/blob/main/README.md#L45-L56)
