# Adding a model to the same agent

The application can ship separately from the weights. A supported profile is a tested combination of model files, engine and capabilities. A file called Q4 can use a different quantization, prompt template, projector or tokenizer. A download cannot specify an executable or change a permission.

## What Local recognizes

| Packaged profile | Model files relative to the Models directory | Selection and limits |
|---|---|---|
| sc117-v1 | Both SC117 UD-IQ4_XS abliterated shards and mmproj-Q8_0.gguf together under Qwen4-35B-A3B | Qwen4 35B. Existing installations in the original model directory still work. 32K, 64K, 128K and 256K modes as before. |
| inkling-64-v1 | Inkling-2-Mini-IQ4_NL.gguf or its tested abliterated counterpart and mmproj-Inkling-2-Mini-BF16.gguf together under Inkling-2-Mini | Inkling 2 Mini. One 64K preview slot. Honor an existing qualified variant selection. Prefer the original when both are available without a selection. The optional return engine applies to the original only. |

Studio verifies the exact file lengths and SHA-256 values in its release. The two profiles also require the supported RustingStrata build and compatible runtime. Runtime libraries can reside in the application engine directory under runtime or in the existing installation's runtime folder. Executables and libraries do not come from the model directory. The application does not scan personal files, download anything or import an account.

A fresh Local installation with an engine and runtime but no verified models stays on a cancellable setup screen and checks for files. Once it starts, reopen Studio after adding another model. A changed or missing target prevents a switch. If the saved chat's model is missing, the user must choose how to proceed. A new chat can use the only verified model. The selected model, model on the GPU and set of available models may all differ.

## What should improve together

| Studio provides once | Qualify separately for each model | Measure again on each hardware class |
|---|---|---|
| Task continuity, tool discovery, permission boundaries, foreground scheduling and source delivery | Template, tokenizer, role and tool syntax, sampling, output handling, projector, input limits and return support | Reading, generation, first useful output, activation and expert placement, available memory and switch cost |
| Search coverage, version checks, chart display, recovery after compaction, file readback and actual effect checks | Training deltas, variant identity, retention and stop behavior, including work that must continue | Maximum useful document at equal quality, inverse control after an edit, cancellation and restart |
| One conversation record with a model owner for each turn | Transition between two model templates at the same task state | Serialize the work, reclaim memory and preserve the correct child |

## Gate for a third or twentieth model

1. Pin the release, compatible engine and non-executable configuration. Verify redistribution rights before packaging. Record both the model's native specification and the capacity actually tested. Never inherit an earlier profile on the basis of display name alone.
2. Check exact template rendering with and without calls, schema variants, interruption, parser failure and a real tool result. Prove the projector, if claimed. Unverified capabilities stay unadvertised.
3. Use fresh project families under the same observations, with tasks where the correct next move is to act, look something up, ask or finish. Keep missing-evidence and supplied-evidence pairs together. Test the model outside Studio and in the agent. Compare the generic route with a model-specific candidate at equal settings before claiming a gain.
4. Test startup without any model, one profile at a time, both orders of a live cross-model switch, cancelled loads, recovery after a changed file, saved conversations and returning to the first model. Re-observe real artifacts before repeating a side effect. Test the paired phone independently.
5. Measure long-context use with early facts, late amendments, absent values and real documents. Then test cache reuse, changed evidence, media and restarts under pressure. One large allocation or one correct answer cannot qualify a daily switch.
6. Keep changed weights, prompt behavior and runtime optimizations as distinct treatments. Ship only the verified combinations, retain the previous catalog and rerun the old strengths. Keep the independent release families separate.

This is an engineering record. No app installer or weights are included. Only the two model families described above are represented by this implementation. New architectures still require an engine adapter and tests.
