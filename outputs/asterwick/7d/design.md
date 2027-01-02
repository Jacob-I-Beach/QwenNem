# Where should a local assistant spend its next second?

Asterwick · Phase 7D · Design and controls for the next application trial

[Results](../../asterwick-7d.md) · [Working replay](README.md) · [Specialist research review](research/review.md) · [Live protocol](next.md)

## Why the owner of a fact matters

A model can propose an action. The host can know it sent a request. A file system can show the resulting bytes. A person can decide whether this was what they wanted. No single observation answers all four questions. The useful design question is which component has the cheapest **reliable** answer at the point of a decision.

| Fact or capability | Authoritative owner | When it expires | What travels across a model change |
|---|---|---|---|
| Active executable, model variant, context allocation and recent rate | Broker and measured worker | Exit, new launch, different route or window | Current observation only after revalidation |
| Standing preference | Explicit user decision in its original scope | Override, revision, deletion | A scoped reference, kept separate from project fiction |
| Goal, file, intended operation and remaining choices | Latest user turn plus project state | Correction, withdrawal or project change | Versioned objective and its open issues |
| Source and specific field | Immutable edition, visible passage, units and denominator | New edition, failed recovery or corrected extraction | Pointer to the original plus an explicit gap on failure |
| Permission | Human decision and live gateway | Change of scope, deadline, use or revocation | A history of the decision. A new worker does not inherit a grant. |
| File effect | Target owner's current read and dispatch receipt | New write, manual change or unresolved acknowledgment | Separate observations for attempt, confirmation and current contents |
| Model computation | Compatible runtime state | Incompatible input, owner, build or schema | Reuse only within the verified identity |
| Reusable procedure | A scoped, versioned rule with tests | Counterexample, new interface, revocation | Its purpose, conditions and rollback entry |

The distinction between an episodic record, curated facts and context selected for the next request also appears in work on agent memory. The [LangGraph persistence guide](https://docs.langchain.com/oss/python/langgraph/persistence) distinguishes thread checkpoints and cross-thread stores. The [Anthropic memory discussion](https://www.anthropic.com/research/components-of-agent-memory) examines movement between logs, consolidated representations and selected context. Our narrower test isolates a versioned task and its outstanding effect. It does not establish a complete memory system.

## The four branches still have separate jobs

- **Model.** Test whether it selects the right next operation and makes a defensible claim at a known information state. Measure how much changes when the same observation is expressed differently.
- **Agent.** Decide which tools exist and where they are permitted. Bind the user's current request to the correct operation. Record actual observations and effects. Count both interventions and lost legitimate actions.
- **Runtime.** Maintain safe ownership. Measure read, decode, transfer, waiting, peak resident usage, memory commitment and evictions independently. Keep a normal hardware profile as a control alongside larger capacity options.
- **Representation.** Decide what information is retained and what is recoverable after reduction. A compact instruction can carry the correct noun yet lose a date, denominator or approval boundary. A latent representation needs independent counterfactual controls and cannot grant permission.

## One task across devices and models

The [journal](journal.py) serializes a host-owned current state and records a small event history. It doesn't infer an objective from a conversation. A real host must bind each callback to the original owner, instance, sequence, operation and target. It must never restamp an old observation with today's version. The expected version is supplied to the writer. Previously seen generation IDs cannot revert, but the journal cannot identify a dishonest host passing an unseen stale generation as new.

The two simulated clients share an instance and sequence. A writer uses a short immediate transaction to check that sequence and reserve one dispatch. Readers can see committed state. A different connection holding a writer transaction produces a busy outcome in a dedicated negative test. SQLite serializes writes to a given database. [SQLite isolation](https://www.sqlite.org/isolation.html) [Transaction behavior](https://www.sqlite.org/lang_transaction.html)

A successful reservation doesn't make an external action atomic. The live target must recheck its generation, enforce a conditional write or provide a stable operation ID. If an acknowledgment is missing, read back the effect. If a prior attempt can still arrive, reconcile before proposing a retry. If dispatch failed, create a new revision and seek a fresh decision. The [Temporal activity guide](https://docs.temporal.io/activity-definition) describes why repeated delivery must be considered when an effect and its reporting can be separated. The [MCP task lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/tasks) explicitly separates a terminal cancellation from the underlying execution's eventual outcome. This prototype uses neither service.

The record keeps stop state and late effects separate. A later acknowledgment retires the freshness of a pre-acknowledgment observation without erasing the earlier manual edit. No read follows a stop unless independently permitted. The ordinary deletion transition refuses to discard an unresolved effect. This is a test of a proposed recovery contract. A production delete feature still needs a separate, explicit purge policy and checks for derived storage, copies and backups. SQLite row deletion is no promise of physical erasure.

Compaction removes the detailed event sequence and retains the materialized task, current and stale references, latest grant history, unknowns, effect information and open questions. Grants are invalidated on compaction as a conservative policy. This can cost a renewed review even when a user would prefer to continue. Measure that cost before choosing the product behavior. The real evidence archive remains separate. An older receipt can be useful for a historical question while being unusable for a current action.

## How the next input is selected

The [attention experiment](attention.py) begins with an explicit active topic and an externally classified need. It isolates scope from the problem of inferring scope. A model comparison needs current model identity. A side conversation about unrelated work doesn't. The active projection retains its latest constraints, controller, pending actions and missing choices. It includes optional references up to a byte allowance. When required fields exceed the allowance it refuses instead of silently dropping them. The active topic is selected by an ID. Natural topic recognition remains a live test.

With invented inputs, the complete two-topic object used 11,930 UTF-8 bytes. The smaller model-comparison view used 302. The returning gallery view used 1,643 and disclosed that 28 of 32 optional references were omitted. These are different representations and coverage, not a compression ratio for the same information. A later query asking for every exception must recover the omitted material. The UI should show how to return to the original, undo the topic switch and inspect which observations were actually used.

The routing reference returns a small menu from explicit available capabilities. It never creates a tool, escalates access or carries a private service into an unrelated request. The original full catalog remains available behind discovery. The [advanced tool use study](https://www.anthropic.com/research/advanced-tool-use) makes delayed schema delivery an interesting hypothesis. The [context engineering guidance](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) describes on-demand source retrieval. Both have a cost when the next necessary tool or passage becomes unavailable. Earlier local trials already showed initiative losses. Recheck those controls under the real provider.

## Work in progress and stopping

The [clock replay](progress.py) keeps a model request, a running operation, automatic review and pre-execution waiting separate. A 12-second overlapping example totals 5.4 s of model work, 3.3 s executing, 0.9 s of review and 2.4 s of other waiting. The first interval includes the review. Counting both in full would inflate elapsed time. A command with an explicit unattended pager, quiet output and a matching prompt earns a possible-pager flag. No keystroke, command rewrite or retry follows. Windows documents the interactive prompt. [Microsoft command reference](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/more)

The same pair of confirmed milestones earns a finish-review signal at ten seconds under two futures. In one the conclusion holds. In the other an amendment arrives. A second negative control supplies a mistaken verifier twice. It still earns the signal. Therefore the design exposes a point where one can test stopping. The last two seconds are observed work at risk, never a measured saving.

We need to keep apart an unsupported conclusion, correct work spoiled by extra reasoning, and correct work delivered too slowly. [Thinking Past the Answer](https://arxiv.org/abs/2606.02835) distinguishes wasted continuation from a changed decision. An oracle that can identify the first correct prefix after the fact is unavailable to the runtime. Use a held-back continuation to measure spoiled answers and compare short and long attempts with the same total time.

## Learning, evaluation and distribution

A status label can be right while the operation is wrong. Evaluate observable state transitions and the final external result. [ToolSandbox](https://arxiv.org/abs/2408.04682) motivates checking milestones in a changing environment. [τ-bench](https://arxiv.org/abs/2406.12045) motivates checking final state and repeated reliability. [Agent evaluation methods](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) distinguish the outcome from the transcript. Our [grader audit](assessment/README.md) tests both overly strict and overly forgiving shortcuts.

A successful demonstration does not automatically deserve permanent memory. Practice the [skill experiment](learning/README.md) with conflicting units and changed applicability. Keep the [candidate lessons](teaching/README.md) separate from the [prospective release population](assessment/plan.md). A shipped skill would need an independent check, a counterexample, a version boundary and an explicit off switch. A learned parameter change also needs a validated export and retention check.

The [model picker reference](product/README.md) requires exact identities and observed budgets. The [competitive review](product/alternatives.md) considers existing model switching and task continuity. The [outside test](product/beta.md) asks whether a person can complete the same interrupted edit with less effort than in their normal setup. Licenses, packaged artifacts, private use of an integration and public distribution remain separate reviews.

Uses RustingStrata by Vasyl Trefilov.
