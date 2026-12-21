# One Studio, context by conversation

December 21, 2026 · Local Windows application · RTX 4060 8 GB · 32 GB memory

[Previous controlled engine trial](studio-reading.md) · [Engine receipts](studio-engine-kit/live/measurements.json) · [Roadmap](local-AI-master-roadmap.md)

**The primary Studio application now owns the chat library and the paired phone connection regardless of text context.** The previous separate Reading and Archive workspaces were an experiment. Changing size no longer involves choosing one of those libraries or closing the application. A developer rollback preserves the earlier build. No data from an earlier workspace was imported.

## Operating behavior

Use the menu next to the local model, before the first message or between turns. Open a chat to inspect it without moving the GPU to its configuration. Sending work that needs the language model selects the corresponding engine. Only one local text engine is owned at a time. A busy request keeps its turn. A switch can incur model loading and a fresh read. A saved transcript and an exact reusable prefix have different lifetimes.

| Choice | Positions | Attention history | Batch | Use |
|---|---:|---|---:|---|
| Automatic | 135,168 then 266,240 | Q8 then Q4 | 4,096 then 7,168 | Default. Expands on estimated input pressure. |
| 32K | 32,768 | Q8 | 4,096 | Short sessions. Tools occupy a substantial share. |
| 64K | 65,536 | Q8 | 4,096 | Medium sessions. |
| 128K | 135,168 | Q8 | 4,096 | Fix this size for high cache precision and longer text. |
| 256K | 266,240 | Q4 | 7,168 | Larger documents. Longer initial read. |

The local engine is the idle-checkpoint variant of RustingStrata 1.8.6. It uses two draft tokens and the same abliterated SC117 Qwen4-35B-A3B UD-IQ4_XS weights and Q8 projector as before. Cache precision concerns working attention history. The language weights remain unchanged. No driver changes, model training, rentals or hosted inference.

Automatic uses previous token usage when available and a conservative estimate from retained text, the new request, attachments and tool outputs. It expands near 92,000 estimated positions to leave room before the 128K setup's normal automatic summary threshold. Once expanded it stays large for that chat until changed. This is an engineering starting point. Scripts, dense numbers, images and restored history can differ from the estimate. The available space includes system instructions, tools and future output. Very large attachments can still become file references. Selecting a smaller size can bring forward summarization. Choosing a larger one cannot reconstruct details already summarized.

## Live development checks

A synthetic chat received a short identifier. The operator changed the context between messages and asked for the identifier each time. All five responses recovered it. The observed context meter and engine settings matched at each step.

| Sequence | Engine input | Observed limit |
|---|---:|---:|
| New chat, 32K | 15,283 | 32,768 |
| Same chat after a page reload, 64K | 15,530 | 65,536 |
| Same chat, 128K | 15,647 | 135,168 |
| Same chat, 256K | 15,712 | 266,240 |
| Same chat, back to 32K | 15,742 | 32,768 |

The first reply took about 47 seconds in the UI. The four replies after changes took roughly 21 to 29 seconds each, including loading, reading and generation. Reopening the 32K chat in a new process preserved its selection and the correct answer. The engine loaded 15,738 positions but used zero of them on the changed 15,697-token prompt. This is why the menu reports the last engine request's actual reused and new positions separately from restart state. Different chats of the same size share a worker. A restart point per size does not guarantee a warm return to every conversation.

### An attachment that exposed a missed integration path

The first controller sized one send path. The shared agent loop used a different path. With an offline stand-in, a 601,984-byte attachment led to a short reference in the outgoing request. Checking both paths before compaction changed the observed request from 28,128 to 632,977 characters including other messages in this fixture. The larger choice was applied before assembly. These character counts are transport diagnostics.

A live 593,077-byte synthetic document then triggered Auto at 256K. The engine processed 116,721 input tokens and returned the requested code. A short follow-up in that conversation reused 116,893 of 116,910 input positions, processed 17 new positions and returned the correct code. Studio displayed approximately 137 seconds and one second of work respectively. The harness observed completion after about 139 and 2.3 seconds. After the idle interval the engine recorded a checkpoint of 116,906 positions.

One early automation attempt inserted a quarter million characters directly into the rich text editor and the test tab was stopped. Using the application's normal paste path created a folded text attachment. A separate sidebar check needed to expand the older conversations list before returning to its first chat.

### Media and return

A fresh synthetic clip showed blue, yellow and red shapes in order. The staged application sampled two sheets and the model named all three colors in order at 64K. The engine released the GPU when given the same lease and unload operation used by the image service. A 256K chat showed both image model choices. No generator was selected and neither renderer was rerun for this check. Returning to the earlier 32K chat preserved its size. The assistant looked up the original record before responding correctly in 57 seconds. A prior offline stand-in had inserted a conflicting answer in this temporary chat, so this last turn measures recovery with conflicting history. It is separate from the initial five live turns.

### Operational boundaries

The context control persists a per-chat selection in the local profile. The authenticated local UI and paired phone use the same service. A missing session cannot create a setting. A client cannot switch the setting through a live or queued reply. The server waits for active model work and for a renderer's GPU lease. The previous configuration stays available in the local rollback copy. No trial profile is opened from the production menu.

The synthetic exercise checked the attachment path, context persistence, the model request header and user-visible context counts. Package tests also cover settings, a failed context request, authentication boundaries, cancellation, image admission and concurrency. Chosen sizes share the same capabilities. This test did not independently exercise every tool, connected account or renderer at every size.

## Scope and follow-up

These are controlled checks of the packaged service and browser UI in a temporary installation with synthetic chats. Native WebView2 launch and shutdown were tested separately. The paired phone entry remained available. The physical iPhone, simultaneous real devices and sustained multiple large projects require further observation. The earlier [full 262,144-token cold read](studio-reading.md) used an engine harness. This application test does not establish reliable synthesis at every position or an increase in general reasoning ability.

Next, compare resumed and uninterrupted prompts on corrected and reordered documents. Measure useful work with an active media handoff, interactive state changes and foreground cancellation. Keep the separate weight and computer-use experiments and the sealed evaluation reserve intact.

Uses RustingStrata by Vasyl Trefilov.
