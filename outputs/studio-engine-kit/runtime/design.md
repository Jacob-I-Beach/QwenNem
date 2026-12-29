# Studio Runtime · design 0.1

29 December 2026 · Decision record · [Research](research.md) · [Local trial](../../studio-runtime.md)

**Build the runtime that controls the work first.** Keep model execution behind qualified adapters. A new tensor implementation earns adoption operation by operation against an existing reference. A person should be able to close Studio, reopen it with different hardware, install another supported model and find the same task history and actions.

## Responsibility boundaries

| Owner | May decide | Must never infer from cached computation |
|---|---|---|
| Agent in Studio | User intent, tasks, source identity, tool permissions, pending changes, durable memory and final delivery | That an effect succeeded because the model said so |
| Runtime host | Whether to start an eligible worker, queue priority, limits, interruption, cancel, eviction, telemetry | That a proposed tool call is authorized |
| Model adapter | Exact template, tokenizer, effort translation, tool grammar, image coordinates, quantized files, native ABI and state layout | That two files sharing a display label are interchangeable |
| Execution backend | Forward pass, memory allocation, native cache, device copies, decoding and error reporting | That a cache hit makes a stale source current |
| Training and evaluation | Weight changes, model-specific student data, artifact checks, release decisions | That a faster runtime made the base weights smarter |

## Where the code is

This release includes a dependency-free [Rust state slot](state.rs), its own six unit tests, [two synthetic projects](fixtures.py), and [offline checks](validate.py). The private 1.8.6 integration and a separate 1.9.1 adapter use the same Rust source. Both are Inkling integrations into one backend family. The driver used one authenticated loopback worker at a time. Production Studio did not receive test fields or experimental binaries. Private fork code, credentials, weights, build tools and raw execution logs are outside this kit. People can audit and run the policy and check the measurements. The public files alone cannot rebuild the modified GPU worker.

### Proposed production flow

```text
Desktop / phone
       │
       ▼
Studio task journal ─── tool review and outcome journal
       │                        │
       ▼                        ▼
authenticated local request ── typed task event
       │
       ▼
Studio runtime host
  ├── profile and hardware registry
  ├── queue, cancellation and expiry
  ├── exact state catalog + pressure controller
  ├── receipt stream + failure accounting
  └── adapter boundary
        ├── RustingStrata / Qwen      existing native parking
        ├── RustingStrata / Inkling   experimental single RAM slot
        └── llama.cpp / GGML          proposed independent adapter
                        │
    model loads, prompt evaluation, token generation, state copies
```

The agent sends a purpose and an authority-free observation of the work. Only the trusted broker creates a task key. Text inside a document, model output and caller-supplied flags cannot identify the owner. Each queued request gets one immutable revision. A correction increments it. Calls that may change something carry an independent intent ID and are reconciled against the destination before replay. A restored KV image never grants or replays permission.

## The first working mechanism

A **prefix** is the exact sequence of model input IDs at the beginning of two requests. A **checkpoint** is the internal state needed to continue evaluating the rest. A **return** in this experiment means that the engine accepts a saved prefix after running another request. It does not mean the model produced the right answer.

1. **Arm.** Hold the rendered input IDs and an expiry after the foreground prompt has finished processing. The owner, conversation, revision and model generation must all be nonzero. Do not copy large device buffers during ordinary uninterrupted work.
2. **Interrupt.** At the first explicit helper, match the foreground token sequence against the engine's native turn checkpoint. Roll back just the generated suffix while its earlier global attention rows remain valid. Save the full-attention K and V rows, the sliding rings and convolution state for every repeated layer position. Use actual typed buffer lengths and a local header. Subsequent helpers share this protected entry without replacing it.
3. **Return.** Consume the entry first. Require the same task key, a live deadline and an exact prefix with at least one new position. Verify layout again. Reset to the empty backend state, upload each verified segment and synchronize. Evaluate the remaining suffix with the original model. Count a hit only if the backend reports the reused positions.
4. **Miss.** On changed input, missing state, a different owner, expiry, unsupported mode or failed copy, do not use the new entry. A separately validated system prefix can still be valid. Recompute from the appropriate earlier boundary. On device errors with uncertain state discard the worker before production retry.
5. **Finish.** A second return cannot consume the same entry. Drop the image at release. A future host must also enforce expiry during idle time and clear on workspace deletion, cancellation, logout or a model-generation change.

**Actual prototype bounds.** One process, one serialized lane and one protected entry. 65,536-position text-only Inkling, its original IQ4_NL, one CUDA card, Q8 attention state, no draft path. Tested with standard settings except synthetic generation controls. The adapter admits a 4,096–24,576-position prefix subject to the sliding-window lower bound and a 640 MiB payload cap. Separate token arrays, temporary copies, ordinary engine checkpoints and allocator overhead are additional. The policy checks a 180-second monotonic expiry on use. This version does not run an idle reclamation timer or guarantee zeroization. An exact duplicate without new positions would require saved logits, so the new route declines it.

**Trust gap.** The controlled probe sent explicit event fields from the only allowed test client to a separate process. Keys in this lab are identifiers, not authentication. Passing these identifiers through a public chat endpoint would be unsafe. Production must strip unknown client metadata and derive the fields from an authenticated session, model generation and monotonic task journal. The ownership negative control concerns the new entry and cannot certify isolation of legacy caches. A separate audit must cover those.

**Why the adapter matters.** A native rewind may save only data modified in place, because it expects older rows to remain on the device. That is sufficient during normal decode. It can fail after an unrelated helper has overwritten those rows. A repeated middle layer can also hold a different history on each pass. A list of layer names is insufficient to prove coverage. The application never inspects or transplants raw hidden states between different models.

## Porting the adapter to a release that already checkpoints edits

Do not destroy the active worker's intermediate marks when ordinary messages arrive. With no interruption, pass the next input straight to the existing prefix selector. When the explicit takeover event arrives, capture the foreground once before the other request overwrites device data. Retire the old native marks because they depend on resident rows. Restore a compatible image as the live sequence before the backend selects a prefix. On an invalid return, reset and reevaluate without a stale native candidate. The two efficiency mechanisms therefore apply to different transitions. This design cannot keep intermediate marks across both a helper and a concurrent edit. The conservative recomputation path must win in that case.

## Proposed host interface

| Call | Required input | Reply or failure |
|---|---|---|
| inspect | Trusted local bundle, backend revision, available device budgets | State components, supported templates and modalities, allowable context modes, supported save and restore semantics |
| admit | Session owner, conversation generation, job ID, purpose, maximum bytes, expected next activity and absolute deadline | One selected worker or a concrete deferral, with active worker retained if setup fails |
| evaluate | Full intended message sequence, canonical tool declarations, exact model choice, native effort and sampling | Stream plus actual prompt, reused and generated counts, stop reason and any calls proposed |
| interrupt | Opaque foreground ID and helper scope from the broker | Explicit saved byte count or miss. No permission is copied |
| continue | Current full prompt, new event and trusted identity | Reused prefix length, actual suffix evaluated, rejection code or cold restart |
| cancel | Request ID, current generation and stop reason | Stop admission, discard the entry, check outstanding effects and reconcile partial output |
| release | Session or worker ID | End the lease, invalidate handles and separately confirm worker memory has been released |

A worker generation is unique to one process, model content, adapters, tokenizer, chat template, cache layout, kernel plan and device configuration. Regenerate it on any change. The host should record a profile revision, a generation identity and the request's ordered input fingerprint. Exact backend token equality is the final check. Include position encoding, media identity and projection details before enabling non-text work. A verified file path or a user-visible model label alone cannot establish compatibility.

**Cross-model continuation.** Give the next model the current authorized task, the relevant user constraints, structured tool receipts, open questions, source locations with versions and verified file effects. Retokenize with that model's renderer. Each compatible engine may separately retain its own prefix. If an action was in flight at the handoff, reconcile the destination before deciding whether a retry is warranted. A model's own generated answer cannot settle its side effects.

## Memory controller

Keep a resource ledger for loaded weights, experts, growing attention rows, rolling layers, recurrent history, prompt workspace, image encoder, return copies, pending allocations and a device safety reserve. Sample at request admission, immediately before a large allocation, after a switch and after release. Read Windows budget and process usage in the actual worker. Whole-device telemetry is an additional signal about outside demand.

Budget **incremental** room as the smaller of current device-wide free space and process headroom, less pending allocations and the chosen reserve counted once. Treat a negative or unknown margin conservatively. For the host, count committed and available memory, the expected mapped-weight working set, return-copy overhead and paging pressure. A large file cache can look free until another model touches the same RAM.

The first production policy should be measured against native reuse before adding any extra copy. Estimate the incremental value in milliseconds as

```text
benefit = probability of a compatible return
          × (native suffix read time − protected suffix read time − restore time)
          − save time − expected cost of displaced work
```

Measure actual times by model, prompt length, return distance and hardware. A short prefix with no likely return can lose money even if the copy is fast. The prototype deliberately tests a fixed rule, not a learned predictor. Use a conservative interval rather than extrapolating one constant tokens-per-second value to 128K.

| Phase | Proposed behavior | Decisive counterexample |
|---|---|---|
| Long read | Choose a workspace that leaves room for the next state expansion. Yield at safe boundaries. | A smaller batch admits experts but slows the whole read. |
| Generation | Pay for expert slots that save time over host computation. | Different placement changes the answer or reload traffic dominates. |
| Helper | Reuse native parking first. A mandatory review stays on the critical path. | A slow save outlasts the helper or an expired decision arrives after a revision. |
| Media | Lend demonstrably idle buffers, restore text capacity, verify memory and result. | A mixed text and image request needs both at once. |
| Background | Postpone when the foreground is waiting. Release optional snapshots first. | The background job never commits, or restarting it costs more than it saves. |
| Outside workload | Yield to games or interactive user work and stop new trials. | A fresh low reading briefly conceals sustained contention. |

The [previous 128K allocation experiment](../../studio-portable-profiles.md) found 0, 144 and 251 resident expert slots at three temporary workspace sizes. Those were startup probes only. Do not infer a decode gain or a selected default from slot count. Inkling's declared one-million-position family limit and a tested 64K everyday allocation are separate facts.

## Telemetry and privacy

Receipts should distinguish request ready, queue wait, verification, child loading, state transfer, first useful output, full prompt processing, decode, streamed tool request, waiting for approval, tool execution and final observed outcome. One clock may overlap another. Preserve the end-to-end clock and mark breakdowns as nested. Use a monotonic clock for intervals and a stable ID for correlation. Model-generated timing text never overrides receipts.

Keep user content, generated tokens and unredacted file paths local. Store numeric lengths and a test fixture identifier in published reports. Do not rely on a digest alone to anonymize sensitive user material. Use explicit local export approval. KV arrays can encode private text even when their format is opaque. Disable shared persistent state unless access control, expiry, deletion and independent recovery tests have been specified and passed.

## Portability and ownership

1. **Today.** The tested integration reuses a private customized RustingStrata worker. This repository contains the original lifecycle code, tests and decision policy. Keep the upstream copyright and modification record with any distributed derivative. [Release license](https://github.com/RustingStudio/RustingStrata/blob/v1.8.6/LICENSE.md)
2. **Independent adapter.** Choose a stock checkpoint explicitly supported by a pinned llama.cpp revision. Require pre-tokenization parity, stable context identity, accepted and rejected restores, memory and exact-answer tests. If a model is unsupported, describe that as a coverage gap instead of silently switching weight files.
3. **Independent execution.** Only replace a measured bottleneck. Start with a CPU reference for one operation, compare every result against saved test vectors, then implement an optimized CPU or CUDA version. Check numeric error, downstream decisions and full wall time. No assumption that a faster kernel increases model reasoning ability.
4. **Hardware migration.** Carry forward the contracts and tests. Re-measure actual RAM and VRAM pressure, CPU offload, thermals, power state, transfer cost and useful context on the other machine. Keep the laptop a distinct acceptance target.

Uses RustingStrata by Vasyl Trefilov.
