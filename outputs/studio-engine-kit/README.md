# Replaying the 8 GB inference comparison

These are synthetic development cases for comparing how quickly an inference server reads, reasons and replies. All measurements are from a single desktop RTX 4060 with 8 GB VRAM, a Core i7‑13700F, 32 GB DDR4 and Windows. The tests run one server and one request at a time. They exclude the Studio interface, retrieval services and background jobs.

## Files

- [Measurements](measurements.json) contains the settings, prompt hashes, text outputs, generated token counts and times. The model hashes identify the same pair of SC117 abliterated UD-IQ4_XS shards and Q8 vision projector in every arm. No binary or model file is included.
- [Archive generator](fixtures.py) rebuilds the exact user messages with Python 3.14 and the standard library. Run `python fixtures.py` to verify the hashes. Import `fixtures.rebuild()` to get a dictionary of the text documents. Each message goes through `fixtures.messages(text)` before tokenization.
- [Function checks](function_check.py) compares parsed function bodies to manually reviewed equivalents, then tests the reviewed implementations against `itertools.groupby`. No generated source runs. Unknown bodies need review. The 1,093 inputs cover every list of length zero to six on the alphabet 0, 1, 3. They are one coding problem.
- [Offline checks](verify.py) reconstruct the text, grade the main fields, check the paired choices, and verify totals. [Explore the timings](index.html) works offline in a browser.

## Protocol

Use a separate local profile, free port and cache file for each run. Seed each RustingStrata run with the same starting expert-frequency file. That machine-specific file is private. Keep adaptive placement on. The Q8 and Q4 paths each required a first CUDA kernel compilation. The first model-ready times including compilation were 146.67 and 146.59 seconds. The long Q8 trials reused compiled kernels. The first Q4 run includes compilation only in its model-ready measurement. Record process load time separately. Time the local streamed request from submission to the first content and the end of the stream. Compute read and generation rates using each server's own timing record. Temperature zero, seed 4871, one slot, eight CPU threads, 4,096 MiB of history and 4,096 positions beyond the initial prompt. Use the model's original template and disable thinking on the main read. Diagnostic reasoning prompts use High. Engine-specific EOS counts can differ.

| Backend | Important arguments |
|---|---|
| Daily RustingStrata 1.8.0 | `serve --backend cuda --gpu --ctx 135168 --kv q8 --cache-ram 4096 --chunk 2048 --threads 8 --mtp 1 --vram-margin 512` plus the projector and a fresh persistent prompt cache |
| RustingStrata 1.8.6 | Same language and projector files. See each row for the chunk, MTP and disk options. Persistent means `--prompt-cache` points to an empty private file path on startup. In-memory runs omit that flag. The dynamic test requested a maximum of 8,192 via `STRATA_CHUNK_MAX`. The engine allowed 3,922 and returned to 256 after the input. |
| Unsloth Windows CUDA server | `--parallel 1 -c 135168 -t 8 -tb 8 --cache-ram 4096 -ctk q8_0 -ctv q8_0 --load-mode mmap --lazy-mode on -fa on -b 2048 --fit on --fit-ctx 135168 --fit-target 672 --moe-cache-mib auto --reasoning auto --jinja` plus the projector. The engine selected a batch of 4,096. The CPU variant adds `--moe-cache-cpu-share 0.75`. |

Use `/v1/chat/completions`, stream usage, `max_tokens` 346, then append the actual answer to the conversation. Append each of `fixtures.extra` in order, repeating the assistant message between follow-ups. Limits are 48 and 90. The large checkpoints start the 128K and 256K tasks with 131,072 and 262,144 template-inclusive tokens. A template probe cached 49 header tokens in the Unsloth archive test. The archive itself was new. The 16K screening runs stop at 240 tokens and measure throughput and field coverage only.

The dispatch requires CORMORANT-783, OPAL-42, 69 sealed parcels from 86 minus 17, receipt RA-592 and inspection still pending. Grade the 110–150 word handoff separately. The first question changes the count to 65. The second withdraws the hypothetical and requires RA-592, OPAL-42 and 69.

For the concert use the same two-role template and `fixtures.one` then `fixtures.two` with limits 370, 60 and 1,200. Enable High only on the third call. The binding records imply Copper Hall, doors 18:15, 78 remaining seats, LV-891 and sound check approved. A proposed hold changes 78 to 64. The last question withdraws it and asks for 78, SC-39 and 45 minutes. Evaluate facts, instructions and actual time separately.

## Reading the measurements

- `pp` and `tg` are input and output tokens per second. Other times are seconds. For a very short reply, prefer the elapsed time over its generation rate.
- `allocation_mib` contains the KV reservation, prefill reservation, number of GPU expert slots, total candidate slots and GPU expert memory. The middle two counts are slots. The dynamic allocation reports its idle shape. Unsloth has a different memory manager.
- `maxvram` and `minfree` are machine-wide VRAM use and available system RAM in MiB. `maxrss` is the process working set and includes mapped files. The samples were taken roughly every three seconds and can miss peaks. Whole-run figures include the extra checks when present.
- `fields_present` is only a text-presence check. Read the actual reply before awarding correctness. For the paired prompts, `literal` strips spaces, Markdown emphasis and final stops before comparing with the numeric key. Replies in the same family are correlated.
- One trial of each configuration cannot separate code changes from variation in clocks, cache state, expert placement, load order or storage. A correct repeated answer is valuable but is not an independent project. The measured rates should not be extrapolated to another device, context length, image diffusion or training.

## Follow-up probes

Short application checks used a state question, an hourly throughput correction, evidence sufficiency, adjacent changes in a list, revision control, exact tool arguments and conditional probability. The Python tracing question originally had 55 output tokens. The retry had 384. The coding request asked only for a function counting contiguous runs of equal elements, with zero as a real value and an empty list returning zero. The tool check required a call for RQ-483, then a response using the signed count 47 and docket D-61 over a provisional record. The vision input contained only a procedural blue circle on the left and red square on the right. The original daily and beta auxiliary checks ran in fresh processes. The tuned checks followed a large archive, so they do not isolate a change in engine version. The same image, coding and tool checks follow the concert comparison.

After seeing different answers to a question about inventory, we added eight diagnostic pairs on six fresh processes. All used the same order with a new conversation for each member. Each runtime had its usual adaptive behavior, in-memory history and no persistent prompt file. The daily and new-build defaults here refer to 2,048-token chunks and one draft with the shared 128K setup. Normalized exactness and correct meaning are scored separately. The cases, order and complete user-facing outcomes are included in the measurements.

The optional [record selector](narrow.py) uses rare words from the header and question plus exact reference IDs, followed by one neighboring line on each side. We timed a CPU scan of in-memory text and gave the resulting excerpts to the daily engine without a persistent cache. A separate counterexample inserted a site-wide closure. The evaluator records whether the extra line survived selection. A failure here counts against using this as an automatic shortcut. The model did not see the counterexample during the timed reply. The selector was built after observing this archive family.

The label “cold” refers only to the input history. Windows may already have cached the model files. The chart uses rounded progress counters and linear interpolation between reports, so timings read from the slider are approximate. Each server's official prompt count, generation count and completion status are retained.

## Controlled follow-up cost

The concert turn changes both the user's question and the reasoning setting. It is a measurement of the workflow. For a narrower diagnostic we ran a separate short archive through two in-memory RustingStrata profiles. We requested only the project ID on High, then used a frozen receipt question after the same visible answer in High, direct and High again. Compare how many prompt positions were reused and how long each took. Only the assistant's visible result is retained as conversation text. Hidden deliberation is excluded. One repetition can indicate a reason to stabilize session configuration but cannot establish a general speedup.

The daily engine's live process was closed while the experiments ran. Trials switched model-server processes, with separate profile, prompt cache, slot and usage locations. No prior conversations or personal images entered the inputs. Process initialization, user-visible first text, final completion, photos and function checks are independent timings.
