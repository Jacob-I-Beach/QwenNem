# What limited Qwen on the RTX 4060?

December 13, 2026 · 8 GB desktop RTX 4060, Windows 11 · [Interactive results](../../outputs/Qwen4-clarification-4060/explorer.html) · [Recorded timings](../../outputs/Qwen4-clarification-4060/gpu-requests.json) · Kernel summaries *(separate artifact)*

**The best input setting depended on the job.** Increasing the number of tokens processed in a batch from 2,048 to 4,096 brought the first visible answer on a 131,072-token request forward by 27.37 seconds. The same answer segment generated more slowly. The ordinary profile remains at 2,048 with eight CPU workers. A large batch is a candidate for document-heavy sessions. No hardware modification, external inference or driver change occurred.

## Direct application measurements

These runs used the original RustingStrata executable, original abliterated IQ4_XS weights, 135,168 positions, Q8 attention cache, eight CPU workers, MTP 1 and automatic expert placement. Each ran in an isolated local text server with no image projector or parked-slot RAM. It did not load private chat history. Cold means an empty prompt slot rather than a flushed Windows filesystem cache. A genuine follow-up used the preceding answer and reused the intact slot. All figures below are measured without CUPTI.

| Input | Batch | Read tokens/s | First visible answer | Output tokens/s | Follow-up first text |
|---|---:|---:|---:|---:|---:|
| 4,096 | 2,048 | 787 | 5.22 s | 44.7 | 0.36 s |
| 4,096 | 4,096 | 1,033 | 3.99 s | 49.8 | 0.35 s |
| 32,768 | 2,048 | 972 | 33.74 s | 59.2 | 0.38 s |
| 32,768 | 4,096 | 1,242 | 26.42 s | 52.4 | 0.39 s |
| 131,072 | 2,048 | 697 | 188.20 s | 55.9 | 0.50 s |
| 131,072 | 4,096 | 816 | 160.84 s | 50.7 | 0.51 s |

Read throughput on the longest request rose 17.0%. First-text latency fell 14.5%. Total elapsed time for the capped response fell from 191.07 to 163.99 seconds. Decode throughput fell 9.3%. A long warm follow-up in each condition reused 131,232 tokens and processed 32 new tokens. There is one adaptive pass per length per setting. The same synthetic archive was used in the same order. These measurements are a screen, without randomized replication or full quality evaluation.

Each of the fourteen full cold-answer trials across all configurations returned all three codes. Each corresponding follow-up returned the right bridge code and site. Individual model outputs did change across adaptive configurations. The cold answer was limited to 160 generated tokens, so this is not evidence of a complete report or general 128K comprehension. Counting probes generated a 256-token slice of a known numeric sequence. These had identical byte hashes and were exact prefixes, including an incomplete trailing number. Such a predictable task is particularly favorable for drafting. Those speeds are not general chat estimates.

## What changed inside the GPU

The controlled comparison fixed placement and limited the engine to 512 expert slots, approximately 837 MiB. The deployed engine source describes [staging nonresident experts for each group of tokens](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/gpu_model/prefill.rs#L1-L4) and a [tradeoff between batch memory and expert capacity](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/gpu_model.rs#L1217-L1223). The controlled experiment separates the batch-size effect from changes to the number of resident experts.

For 32K, 2,048-token batches read at 959 tokens/s and 4,096-token batches at 1,204 tokens/s. A 34.2-second read became 27.2 seconds. Both returned exactly the same answer bytes. The two 4K full reads in each condition also gave matching answer hashes, with a 20.3% median rate gain. Neither change established a generation improvement on the controlled counting prompt. The fixed comparison qualified for the subsequent 128K adaptive trial under the [10% criterion](../../outputs/Qwen4-clarification-4060/replication-plan.json).

Independent one-token tracing probes measured the following. These are different calls from the application timings. Times are unions of activity intervals within a category. Summing rows can double-count overlap. Amounts copied are cumulative traffic over a whole request, not required simultaneous VRAM.

| 32K trace with 512 expert slots | 2,048 batch | 4,096 batch |
|---|---:|---:|
| All measured GPU activities | 213,240 | 116,360 |
| Host to device traffic | 199.08 GiB | 106.96 GiB |
| Host to device copy intervals | 17.32 s | 9.28 s |
| All copy or memset time outside traced computation | 11.99 s | 5.35 s |
| Integer matrix-multiply family | 9.64 s | 8.78 s |
| Floating-point matrix-multiply family | 0.25 s | 0.23 s |
| Attention kernels | 4.39 s | 4.34 s |

Fewer batches reduced explicit transfer volume by about 46%. The reduced time spent copying without concurrent kernels is consistent with much of the observed gain. The trace does not attribute every byte to a specific layer or distinguish every CPU stall. A separate synchronization-heavy [stage diagnostic](../../outputs/Qwen4-clarification-4060/gpu-stages.json) attributed 4.20 of 6.33 seconds to the MoE region across 4,091 of the 4,096 input positions. The engine timed the remaining positions outside that instrumented region. Synchronizing individual stages changes normal overlap.

**The reverse tradeoff appeared during generation.** The adaptive configurations initially exposed 1,127 slots with 2,048-token batches and 789 with 4,096. The engine reported 629 versus 1,160 MiB of prefill scratch on these boots. The long answer's expert hit rate fell from 53.1% to 43.3%. A hit is an expert served by the GPU according to the engine counter. It is not a percentage of arithmetic or wall time. These data identify a plausible mechanism for the slower generation. More repeats and a direct placement intervention are needed for causal attribution.

## Controlled CPU experiment

The engine's [expert-combination kernel](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/cuda/kernels.cu#L6196-L6224) can wait for the CPU expert worker. I varied only the configured worker count in three 512-slot trials, all with 2,048-token chunks. Two traced generation slices per process generated identical output and showed the same 3.92% expert hit rate.

| Workers | Median output tokens/s | Mean combine time per call, median across slices | Process CPU core equivalents |
|---|---:|---:|---:|
| 4 | 42.88 | 722 µs | 5.4 |
| 8 | 45.92 | 633 µs | 8.8 |
| 12 | 46.32 | 624 µs | 12.2 |

The small eight-to-twelve difference is outweighed by the extra CPU use for now. With normal placement and eight workers, the same counting prompt reached 69.6 then 83.6 tokens/s as the expert hit rate rose from 67.1% to 78.1%. The combine region occupied 27% then 15% of those windows, versus approximately 59% under fixed placement with eight workers. This region includes useful work and possible waiting. The trace cannot measure the wait alone. The normal-placement condition also had more slots. It does not isolate adaptation alone.

## What this means for GPU-Unlock

With 4,096-token chunks and 512 fixed slots, the attention category rose from 1.8% of the traced 4K window to 15.8% at 32K and 36.9% at 128K. The longest read spent about 60.1 seconds in the main attention category and 17.7 seconds in the additional qsa_score kernel. The latter is accounted for separately. The same trace recorded 407.4 GiB of explicit host-to-device transfers, 34.7 seconds in integer matrix-multiply kernels and about 0.92 seconds in the floating-point matrix-multiply category. The long trace used a single output token to isolate input processing.

The [CUDA dispatch](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/cuda/mod.rs#L814-L874) can use different arithmetic for the same weight files. Switching the supported execution policy toward floating-point matrix multiplication changed the corresponding kernel share from 0.6% to 34.2% of the 2,048-chunk 4K trace. Median input throughput on the two uninstrumented full 4K reads was 6.8% lower. The floating path also produced a different reply hash while retaining the codes.

Kernel names do not measure the exact instruction mix or acceleration eligibility. Attention also contains non-matrix work, memory movement and synchronization. A hypothetical doubling of all attention and floating matrix kernel speeds with no hidden time would account for about 30.5 seconds of that fixed-slot long trace. This deliberately optimistic sensitivity is not a hardware prediction. No unlock was attempted. First investigate attention at long lengths and CPU/GPU overlap for generation. Keep the actual 4060 in its stock configuration.

## Next experiment

Test a runtime that uses the larger temporary input allocation for long reads and returns some of that space to frequently reused experts before decoding. Preserve the recurrent state, prompt KV cache and token history. Measure reallocation time, cache refill, graph rebuild and the risk of a new prefill on the follow-up. The present [VRAM control](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/gpu_model.rs#L1880-L1903) can resize a loaded expert cache only up to its initial capacity. A true phase switch requires engine work. Compare it with both static settings and the simpler strategy of choosing a profile once at session start. Repeat on distinct document families and realistic code or tool outputs. Retain the current daily settings until that comparison.

## Measurement integrity

The activity collector used the [NVIDIA CUPTI activity API](https://docs.nvidia.com/cupti/13.0.1/main/main.html) in child benchmark processes only, with components checked against [NVIDIA's redistribution manifest](https://developer.download.nvidia.com/compute/cuda/redist/redistrib_13.0.2.json). The first input builder timed out in CPU detokenization both with and without instrumentation. It was replaced by complete synthetic lines with exact token-count checks. The original 128K archive remained byte-identical. The first set of trace records was invalid because the reader cursor was not initialized. Those records were discarded, the collector was corrected, and the runs were repeated. The corrected 24 windows contained 2,563,399 analyzed activities with no reported drops or invalid records. For generation windows, activity before the first visible chunk marker was excluded. Ungraded preparation, failed collectors and ordinary-model restoration calls are outside the 69 recorded benchmark requests.

The agent phase and GPU phase used different procedures. No public search, chat content or personal files entered these benchmark requests. The ordinary model was temporarily unloaded during the backend phase and restored after each group. Disk-headroom checks remained active. No system protections, drivers, model weights or persistent GPU settings were changed.

[Request-level evidence](../../outputs/Qwen4-clarification-4060/gpu-requests.json) · [Summary and comparisons](../../outputs/Qwen4-clarification-4060/gpu-summary.json) · [Trace analysis](../../outputs/Qwen4-clarification-4060/gpu-findings.json) · [Resource samples](../../outputs/Qwen4-clarification-4060/gpu-sensors.json) · Run lifecycle *(separate artifact)* · [Scope and limits](../../outputs/Qwen4-clarification-4060/backend-design.json)

Uses RustingStrata by Vasyl Trefilov.
