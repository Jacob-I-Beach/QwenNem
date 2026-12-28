# Research and recovery on a local assistant

December 28, 2026 · Qwen Studio for Windows · CPU engineering and retrospective analysis

[Interactive timing explorer](studio-engine-kit/research-recovery/index.html) · [Replay the checks](studio-engine-kit/research-recovery/README.md) · [Previous switch study](studio-lean-opening.md)

**The largest measurable cost was decoding after the relevant evidence was already available.** In a recorded research follow-up, two late generations used 371.32 seconds. The earlier compaction call took another 149.71 seconds. The visual reader had access to the right chart before the user interface could display it. The remedies target evidence routing, truthful local capability discovery and delivery quality. No new model inference or GPU experiment was performed.

## What the clock measured

The study reconciles 16 model API responses with local receipts and the elapsed clocks of two turns. The original endpoint served a 64K Inkling model at High. The figures exclude unrelated work from the foreground token sums. Internal helper computation that overlaps a tool or permission interval is not added twice.

| Time | First answer | Research follow-up |
|---|---:|---:|
| Reading inputs | 74.257 s | 206.397 s |
| Generating tokens | 68.221 s | 658.968 s |
| Other time within model requests | 33.231 s | 4.581 s |
| Recorded tool execution, overlaps merged | 0.062 s | 9.585 s |
| Remaining time inside tool windows | 14.873 s | 184.996 s |
| Outside these intervals | 1.349 s | 2.518 s |
| **Elapsed** | **191.993 s** | **1,067.045 s** |

The tool-window difference includes setup and decision latency. The log does not establish how much belonged to the operator or to classification. The follow-up used 13 foreground model requests and 14 tools. It accumulated 303,406 input positions, of which 269,148 were reused. The sum spans repeated requests. It does not indicate a single input larger than the configured window. The two late decode rates were 13.41 and 14.01 tokens per second. Session-wide user experience and raw generation speed answer different questions.

## What changed

**Visual delivery.** The media receipt referred to a Windows scratch filename. The web client could not resolve it and displayed the path. The new paired Local flow retains the exact public image bytes with a content identifier and conversation binding. It uses authenticated, bounded retrieval, a full-resolution viewer and a source link. For a related chart, a matching table can fold only after successful image decoding. Explicit table requests, failures and unrelated tables keep their content. Retrying, switching profiles, interruption, duplicate receipts and stale fetches have independent regression checks. The media store has a 192 MiB or 512-entry limit. Oldest records can be evicted. A separate content-addressed scratch copy for the model's file reader expires on later image downloads. These are separate lifecycles.

**Operational judgment.** The local environment tool can report both installed variants without loading the alternate model, scanning a workspace or exposing paths. Self-comparisons get separate guidance for installed facts and public performance evidence. Read-only requests, private data, supplied evidence and no-tool constraints stay scoped. File size does not predict the fastest choice on a particular machine. The [Qwen release](https://huggingface.co/Qwen/Qwen4-35B-A3B) and [Inkling release](https://huggingface.co/thinkingmachines/Inkling-2-Mini) describe different configurations and evaluation protocols. A [published comparison chart](https://qianwen-res.oss-cn-beijing.aliyuncs.com/qwen4-35ba3b/score.png) is evidence for that chart’s conditions. A matching number under a different benchmark revision does not certify a matched test.

**Research.** Relevant figure and structured-file links are identified early, explicitly marked as leads. The reader preserves section labels and factors out repeated long headings. A deep-read prototype reduced nine saved receipt bodies from 20,108 to 15,433 tokens, but it could discard late qualifications. That prototype was rejected. The final replay retained every returned block and used 18,965 tokens, a 5.7% reduction. This is a tokenizer measurement of fixed results, not evidence that an assistant will choose fewer reads. A separate same-turn duplicate guard returns versioned recovery information for large repeated excerpts. Explicit refresh and cursor requests remain available.

**Recovery.** A bounded source index in Studio's existing compaction handoff keeps validated locations, revision fingerprints, dates, partial coverage and retrieval cursors from paired calls and results. It does not carry execution authority. A later failure retires stale success metadata. A repeat can recover the original cursor. A second compaction in the same live chat can retain a source index that this host actually issued. A restart, a different chat and arbitrary quoted text are different conditions. The source index does not turn the whole web into persistent memory.

## Context engineering

The installed Inkling file declares 1,048,576 positions and the [first-party model card](https://huggingface.co/thinkingmachines/Inkling-2-Mini) describes up to one million. The current Windows preview allocates 65,536. The default automatic trigger is the lower of 85% of capacity or capacity minus 20,000 summary positions and 13,000 for automatic headroom. This gives 32,536 on the current profile. The observed estimate of 33,874 is above that boundary, so the compaction did not establish a model rejection. The buffers remain unchanged pending pressure tests.

Two earlier checkpoints yield a measured incremental storage slope of 17,408 bytes per additional position after accounting for token IDs. This projects about 1.06 GiB more state at 131,072 than 65,536 positions. It excludes other working memory and runtime growth. A mostly empty large window can behave differently from a filled one. Profile the number of experts left resident when the window grows.

[CPU-prepared fixtures](studio-engine-kit/research-recovery/plan.json) include a range up to 131,107 input positions. Their answers depend on a distant fact, a signed revision and recognizing a missing item. The long test requests 135,168 positions to reserve output room. The recent 64K restart-prefix feature is gated to its qualified profile. The experimental larger reading run cannot qualify 128K checkpoint restoration by itself.

## Engine research and next gate

The optional build has separate trials for an unnecessary backend initialization on an absent calibration file, a shared host activation conversion, and diagnostic worker/prefill counters. The shared conversion matched 90,368 scalar outputs over 320 generated CPU fixtures, including IQ4_NL and Q8. That result applies to the selected arithmetic only. Production engine files remain unchanged.

Next measure the same install, a no-feature rebuild, each candidate separately, and the combination. Keep model identity, sampling and output checks fixed. Record time to first useful token and completion, effective worker and prefill settings, peak memory and expert-pool pressure. Time diagnostics separately. Begin with the shorter prompts, then test the larger window. Hold back changes that increase throughput while spoiling the answer or imposing unacceptable memory pressure.

## Research context

OpenAI describes [runtime tool discovery](https://developers.openai.com/api/docs/guides/tools-tool-search) designed to keep a stable prefix while adding details when needed. Anthropic describes [context engineering and compaction](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) with an emphasis on preserving consequential detail. The [vLLM documentation](https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/) describes prefix reuse and its block boundary. These are design references. Studio uses its own local implementation. The [Inkling launch report](https://thinkingmachines.ai/news/inkling-2-mini/) describes repeated middle-layer computation and its tradeoffs. Those characteristics motivate separate reading and decoding tests.

Uses RustingStrata by Vasyl Trefilov.
