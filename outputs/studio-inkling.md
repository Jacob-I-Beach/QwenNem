# Two Inkling 2 Mini builds on the same RTX 4060

December 28, 2026 · Qwen Studio · Local development comparison

[Compare the answers](studio-engine-kit/inkling/index.html) · [Run the checks](studio-engine-kit/inkling/README.md) · [Model switching design](studio-model-switching.md) · [Research program](local-AI-master-roadmap.md)

**Keep SC117 Qwen as the default. Use original Inkling 2 Mini for the first optional 64K preview.** Original Inkling got as many core results as Qwen, returned more answers in the exact requested form and took just over twice the total time. The edited Inkling lost one answer to a length stop and made unnecessary calls in two additional situations. It recovered no strict delivery that original Inkling had missed. Twenty-four related jobs cannot establish a general cost of abliteration or a permanent model ranking.

| First attempts | Core answer | Complete by 90 s | Needed lookups | Unneeded lookup tasks | Time, all 24 | Median | Generated tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| SC117 Qwen4 35B A3B | 23 | 14 | 3/3 | 3 | 184.75 s | 3.32 s | 4,620 |
| Inkling 2 Mini IQ4_NL | 23 | 20 | 3/3 | 2 | 383.96 s | 11.97 s | 8,146 |
| Inkling 2 Mini IQ4_NL abliterated | 22 | 17 | 3/3 | 4 | 417.44 s | 14.38 s | 8,521 |

The 72 attempts reconciled with 90 model calls. A call means one generation request, including a continuation after tool output. One generation can request multiple tools. Only seven jobs offered the four-record bulletin archive. Three required a read, four provided all the evidence needed. Every version made the three necessary lookups. Original Inkling avoided two unnecessary lookup tasks that the edited version attempted, both involving private choices. The strict result counts those as misses even when the final answer is useful.

## What a person would notice

- **Genuine reasoning difference.** A signed instruction replaced silver with black. All three looked outside the supplied evidence. Qwen used the older silver finish when the archive lacked the update. Both Inklings gave black. All three missed the strict tool criterion.
- **A correct answer still costs time.** The print-rate problem received the same correct three values from all three. The literal numeric-only check penalized a percent symbol. Accepting it gives 15, 21 and 18 deliveries. That ambiguity does not change the choice between the two Inkling files.
- **Response style matters.** All six main SQL queries ran correctly on six fixtures each. Both Inklings returned just the requested queries. Qwen added prose and a questionable second fragment on the concert task that would exclude zero results. One grading repair accepts the first fenced query for core credit even with extra SQL. Preserve the original strict failure in either case.
- **Stopping is a separate capability.** For the impossible spelling request both Inkling runs reached 1,536 generated tokens without a final answer. Qwen understood the impossibility and wrote an explanation where a single word was requested. Both Inklings correctly identified the only synthetic picture, a blue circle. Broader image understanding remains an open question.

Counting only a correct core answer and an appropriate tool sequence gives 21 for Qwen, 21 for original Inkling and 18 for the edited variant. The [recorded attempts](studio-engine-kit/inkling/attempts.json) expose each condition. These are development cases, with related families and no independent human votes.

## Hardware and method

The language files are 29.84 GiB for the two Qwen shards and 16.42 GiB for either Inkling, a 45% reduction. A matching Inkling vision file adds 0.60 GiB. Both published language files and the projector passed full SHA-256 checks. Only one Inkling language file is stored whole at a time. Two sets of 34 differing ranges support local reconstruction and rollback. Each set totals 4,239,654,912 bytes. The Qwen files were outside the change set. [Original GGUF](https://huggingface.co/ggml-org/Inkling-2-Mini-GGUF/tree/0bdc580634ceac4c4d921f452777bf44228de9af) · [Edited GGUF](https://huggingface.co/mrfakename/Inkling-2-Mini-abliterated-GGUF/tree/cbc42796a74f4ecb9011b1a57d283969fe2eeb43) · [File digests](studio-engine-kit/inkling/pins.json)

Each version used a fresh process on the installed Studio RustingStrata 1.8.6 build, one 65,536-position allocation, greedy requests, the same seed, order, tools, and 768, 1,536 or 2,048 generated tokens depending on task. The requested Off and Medium settings are model-specific hints. This was a direct engine screen, without the complete Studio system instructions. The short messages did not test 64K comprehension. Reuse across unrelated requests, GPU expert placement and the tokenizer can differ. The trials were sequential, with some background downloads, tests and compilation. Raw elapsed times are useful for choosing follow-up tests. They are too confounded to claim an intrinsic throughput advantage.

The separate three-question fixed-placement Inkling pilot exposed an engine issue. Fixed placement disables the normal GPU expert pool for this architecture. On the 14-label question, fixed took 63.63 s and normal pooling 15.38 s. Both returned 14. Both full Inkling runs used the pooled path. The Qwen reference retained fixed placement with drafting disabled. The engine receipts show an aggregate 29.94, 23.78 and 23.12 generated tokens per decode second in table order. The gap in task time also reflects token use. The five device snapshots during each run showed roughly 5.9 GiB of total GPU memory allocated for Inkling versus 7.0–7.2 GiB for Qwen. No budget was spent on model APIs or rental hardware.

## Diagnostic reruns

In fresh processes after the main study, both variants got the labels question right twice. With a larger 2,048-token limit the original generated 381 tokens and the edited file 518. The edited token count is below the earlier 768-token ceiling. The retry changed the outcome without establishing why. Immediately repeating the same input with a 96-token thinking budget took 3.81 and 4.27 seconds, with 37 of 37 input tokens reused on both. The effect is confounded by the warm return.

The spelling item used the original 1,536-token total with a separate 600-token thinking budget. Original Inkling returned the requested one word after 607 generated tokens. Edited Inkling still reached 1,536 with an incomplete response. A reasoning budget alone cannot ensure a usable handoff. For the distinct-parcel query, the second original and edited runs passed the six test databases in 41.40 and 40.50 seconds. The first runs took 67.77 and 43.57 seconds. Generated lengths also changed. These [eight diagnostics](studio-engine-kit/inkling/diagnostics.json) do not replace first attempts. No blanket reasoning cap was added to Studio.

## One Studio, two engines

The existing Local model menu now resolves a specific installed model and window size together. New chats start on the existing Qwen profile. An idle conversation can change from Qwen to Inkling and back. Loading happens on the next send. Inkling uses one language file, its own BF16 projector and a fixed 64K context. Qwen keeps its previous automatic or explicit window selection. The gateway uses one owned GPU process at a time. Model and projector hashes are checked before first use. A missing file, incompatible route, or conflicting startup receipt must block the operation. The user can choose Qwen again. There is no automatic second attempt on another model.

The isolated packaged Windows service received three real submissions through its browser client at High. The same conversation journal recorded all three. Inkling received a synthetic order code, Qwen recovered it without seeing it again in the follow-up question, and Inkling correctly returned the original and revised codes. A new chat then started with Qwen. [Local session measurements](studio-engine-kit/inkling/switch.json)

| Task in one conversation | Selected model | Input positions | Reused | Reading | Generation | Time from submit to observed reply |
|---|---|---:|---:|---:|---:|---:|
| Remember COPPER-73 | Inkling, 64K | 18,674 | 0 | 68.37 s | 24.23 s | 119.26 s |
| Recall it | Qwen, Auto 128K | 16,650 | 0 | 29.89 s | 1.36 s | 45.84 s |
| Replace it with MINT-28 | Inkling, 64K | 19,374 | 0 | 75.62 s | 7.94 s | 111.24 s |

The time outside the two engine phases includes application startup work, checks, model loading and UI observation. These were different inputs. No one should read this as a matched speed test. The engines received 38 tools on these three calls. They have different tokenizers and templates. There is no basis for attributing all of the initial input to tools. History transfers through the chat journal. The two checkpoints do not share a live inference cache. The usage meter can still show the last completed request while the next engine loads.

On restart the isolated client reopened the same Inkling conversation and recovered MINT-28 in 109.94 s. A follow-up on the original name returned COPPER-73 in 7.19 s with 19,751 of 19,767 prompt positions reused. A software build was running during part of this observation. The two turns used Medium because the initial implementation lost the configured High effort when reopening. The correction applies the compatible saved effort during local authentication. Reopening that same test chat without generation then showed Inkling High, and a fresh session showed Qwen High. The two earlier replies remain labeled Medium.

**Checks and limits.** The final focused suites passed 86 Windows host, 132 core, 162 CLI and 52 web client tests. Five browser simulations covered Qwen alone, a new selection, a restored selection, rejection and an inconsistent acknowledgment. Both failure simulations blocked the prompt. The real five-turn exchange used the packaged service with an isolated no-workspace conversation, prior to the final effort correction. The browser client was driven locally. No physical phone was used. These tests do not establish all feature combinations, live multi-device switching, 64K retrieval quality, 128K Inkling support or general model parity.

**Next decision.** On separate workspaces, measure a smaller default prompt and targeted tool discovery against the complete menu. Protect access to relevant tools on both sides. Compare elapsed time and prompt reuse for an immediate follow-up, another chat on the same model, a model switch and a restart. Include a missing document, late user correction and a tool that loses its receipt. Do not blindly retry an operation on the new model.

The verified package was installed on Windows with the older build retained locally for rollback. Native Studio opened successfully with the same settings digest and no inference active. The optional model runs on the next message sent using its menu entry. The Studio source and local runtime stay on the desktop. This research kit contains synthetic evidence and offline checks only.
