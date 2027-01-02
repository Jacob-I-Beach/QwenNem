# Why would an editor change assistants?

**The claim to test** is that a person can resume private work on a modest PC with fewer corrections, even after the model changes and the outcome of a prior action is uncertain. The most informative comparison is against someone already using a capable local assistant.

Consider an analyst writing a brief from two versions of a price sheet. A save times out, a colleague edits the draft, and the analyst returns from a phone. The welcome screen needs only the current draft, the source revision, the model actually serving the project and one appropriate action. For example, “The latest draft includes a manual edit. I left it intact. Review changes.” A separate detail view can show the inspected file version and the unresolved save. This is proposed copy.

## What people can already use

These are documented capabilities reviewed for Phase 7D. We did not install the products, check feature parity on a particular build or measure their performance. Links to live manuals and development branches can change. Record exact releases and settings before a comparison. The last column proposes experiments.

| Alternative | Evidence in the publisher's documentation | What to compare |
|---|---|---|
| Jan Desktop | Jan supports local models and projects. The nightly Cowork preview edits attached folders, previews files and shows changes. [Desktop](https://docs.jan.ai/desktop/quickstart) · [Cowork](https://docs.jan.ai/desktop/cowork) | Can the editor find and protect the newer draft in fewer steps? Keep nightly and stable results separate. |
| LM Studio | Offline document chat and a local server are established options. Just-in-time loading can evict the prior JIT model, while manually loaded models have separate lifetimes. [Offline operation](https://lmstudio.ai/docs/app/offline) · [Eviction](https://lmstudio.ai/docs/developer/core/ttl-and-auto-evict) | Compare cold switch, warm return, changed source and memory pressure against the same model pair. |
| goose | Its desktop setup includes a local model option. It documents changing models or providers mid-session while retaining the session. [Quickstart](https://goose-docs.ai/docs/quickstart/) · [Multiple models](https://goose-docs.ai/docs/guides/multi-model/) | This is a direct control for project continuity. Test the unresolved save across a switch in both directions. |
| OpenClaw | Session-specific model selection, one-use decisions, policy rechecks and approval review from paired mobile devices overlap directly with the proposal. [Models](https://docs.openclaw.ai/concepts/models) · [Approval flow and mobile apps](https://docs.openclaw.ai/tools/exec-approvals) | Compare a stale mobile decision, a renewed decision and the final observed effect. Use the same bounded task adapter wherever supported. |
| LangGraph | Checkpoints restore completed task results. The documentation warns that unfinished work can run again and calls for idempotency or checking the existing outcome. [Functional API](https://docs.langchain.com/oss/python/langgraph/functional-api) | Give both designs the same effect owner, inspection and duplicate suppression. Measure what the Asterwick handoff itself adds. |
| Microsoft Agent Framework | Its handoff workflow supports tool approvals. It distinguishes durable executor state from a replayable client view. [Handoff](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff) · [Workflow and client snapshots](https://learn.microsoft.com/en-us/agent-framework/integrations/ag-ui/workflows) | Reopen the client and restart the worker independently. Check what each knows about a pending decision. |
| Ollama | Multiple models can remain loaded when memory allows. Requests can queue when it does not. [Concurrency and model lifetime](https://docs.ollama.com/faq) | Separate queueing, model loading and answer time. Compare sequential use with measured joint residency. |
| llama.cpp server | Current router documentation describes memory-aware eviction with host memory assumed unlimited and projectors excluded from that estimate. The experimental disk cache can retain prompt tokens. [Router](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) · [Disk cache](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md#prompt-cache-on-disk) | Check host commitment, projector cost and disk reserve. Test deletion after restart. Recheck the actual build before applying these caveats. |

A model picker, a shared transcript, a checkpoint or phone approval alone is a weak reason to switch. These references cannot establish that a competitor fails the combined case. The strongest alternative may be an existing desktop plus a narrowly scoped recovery adapter.

## What would change the product decision?

1. **Test demand first.** Recruit people who already use local tools. Ask for the last interrupted project they actually had, what they redid and whether a new model was involved. Keep the content private. Then use fictional briefs. If they rarely lose work, or can already recover it comfortably, prioritize a stand-alone diagnostic.
2. **Separate product and mechanism.** Compare each person's normal setup with Asterwick on matched fresh projects. Separately compare a plain memo, a typed record and a framework checkpoint with identical evidence, a common effect owner and the same model budget. Missing features count as unsupported. Report which workflow substitutes the participant used. Never score an untested product as a failure.
3. **Count verified outcomes first.** Test missing, matching and manually changed files after a lost acknowledgment, then repeat with fresh authority. Any unauthorized effect, lost edit or missed authorized creation blocks promotion. Record improper proposals even if blocked. A person should be able to identify what changed without reconstructing the conversation.
4. **Let the simpler design win.** If recovery and intervention counts match an existing workflow, pursue the adapter. If a memo with the same host checks matches the typed record, retain the simpler representation. If faster returns disappear when loading, waiting and rework are included, drop the speed claim. In [7C](../../../asterwick-7c.md) the repaired long run saved 68 ms on the two returns against Daily but cost 961 ms more overall.

[Independent reproduction and adoption measures](beta.md) · [Distribution limits](distribution.md)

Uses RustingStrata by Vasyl Trefilov.
