# Studio · Keeping image history and checking local identity

December 26, 2026 · Windows · RTX 4060 8 GB and 32 GB RAM · SC117 Qwen4-35B-A3B abliterated UD-IQ4_XS · No paid inference or new training

Uses RustingStrata by Vasyl Trefilov.

[Interactive comparison](studio-engine-kit/media-return/index.html) · [Measurements](studio-engine-kit/media-return/measurements.json) · [Reproduction kit](studio-engine-kit/media-return/README.md) · [Offline check](studio-engine-kit/media-return/verify.py)

## What 13,254 meant

A saved history was discarded when the engine switched between processing a request containing image rows and one containing only text. RustingStrata temporarily sets its draft-prediction head aside when it processes images. The two execution shapes require different sets of buffers. The earlier implementation reset the active state when changing shapes. A previously parked subset, the system and tool block, could still match the next request.

This is a causal reproduction with synthetic inputs. It establishes one specific failure mechanism that explains the historical symptom. It cannot reconstruct the exact historical requests, which were unavailable at the byte level.

| Diagnostic on the 4060 | Eligible history in uninterrupted request | Reused after a text interruption |
|---|---:|---:|
| Text, original engine with MTP 2 | 19,484 | 19,484 |
| Image, original engine with MTP 2 | 19,550 | 13,254 |
| Same image, original engine with MTP 0 | 19,550 | 19,550 |
| Same image, release engine with media return and MTP 2 | 19,550 | 19,550 |

Varying the system size moved the earlier fallback to 12,550 or 25,877. The number is a property of the rendered prompt. In the actual Studio reproduction the new capability declaration moved the Project system block from 13,254 to 13,346. A cache count below the current input is normal. The assistant header and newly appended content still have to be processed.

## What changed

Before changing draft shapes, the release can copy the eligible history into the existing RAM cache. It prefers pre-reply state when the engine would render a previous reply differently on a later turn. Retrieval still requires a matching engine owner, exact prompt and inline image keys and compatible buffer shapes. The extra snapshot must fit in the unoccupied portion of the parking budget. Otherwise the ordinary fallback remains. The single-slot implementation excludes distributed workers and synchronous disk caching. It preserves the earlier idle writer. The additional path never persists a headless visual snapshot to a text restart file.

The host uses the existing 4,096 MiB parking budget. This is a limit on the engine's parked states, not a limit on process working memory. The new path consumes additional RAM within that budget. The largest logged parked total in the paired 18-request sequence rose from about 842 MiB to 2,259 MiB. On a full cache the engine can decline a save. The image frontend may still have to prepare or re-encode visual input. A visual turn can therefore take materially longer than a pure text cache hit.

## Paired comparison

The same release binary ran twice with identical request fingerprints and the same settings except the media-return flag. Each arm got all 18 short expected answers. No image or text answer carried over incorrectly on the changed-input probes.

| Local operation | Off | On |
|---|---:|---:|
| Three image returns after a text interruption, median | 5.584 s | 0.187 s |
| Text return after an image | 4.500 s | 0.238 s |
| Changed image, blue to red | 6.048 s | 6.684 s |
| New question after the changed image and a text call | 4.871 s | 0.440 s |
| Changed text fact, east to west | 4.480 s | 4.569 s |
| Sum of 18 measured request durations | 75.339 s | 46.882 s |

The approximately 30× ratio describes one short interrupted operation. The observed total fell 37.8% for this deliberately interruption-heavy sequence. Some ordinary requests went the other way. Runs were sequential and the first arm briefly overlapped a CPU application build. The reliable evidence is the selected cache state, successful readback and unchanged inputs. Repeat under balanced loads for a speed estimate that generalizes.

## Ordinary Studio chats

I ran the packaged Windows service, chat client, actual tools and model with an isolated test profile. A synthetic source returned fixed numbers, keeping network availability outside the comparison. The normal permission classifier ran between the model's first decision and the tool-informed return. I compared fingerprints of every preceding message and the current tool schemas. All matched within each tested transition.

| Two follow-ups in a Project image chat | Earlier application | Updated application |
|---|---:|---:|
| Cached on first return | 13,254 | 16,176 of 16,180 previous tokens |
| Cached on second return | 13,254 | 16,452 of 16,456 previous tokens |
| Total native turn duration | 35.400 s | 25.901 s |

All eight updated follow-ups across Project and standalone chats, with and without images, retained the preceding input except the four-token suffix and returned the correct color and count. The two standalone text turns were a useful counterexample to a blanket speed claim. Their combined time was 16.037 s previously and 17.454 s after the update. The app comparisons include sampling, generated text, the new prompt and different cache histories. They test integration, not a clean speed ablation.

## Long return on this 8 GB card

The new engine read 131,262 positions cold, taking 146.062 seconds to answer the one-word color question. An unrelated text request consumed 5,328 positions in 4.072 seconds. The next question required the color and two labels from opposite ends of the register. The engine reported **131,257 cached positions out of 131,297 total** and returned all three correctly in 1.358 seconds. Only 40 positions of that input were outside the selected prefix. The largest logged parked total in this sequence was about 2,066 MiB. The cold load cost remains. The long sequence had no off-arm repeat. One successful retrieval with repetitive filler does not establish general reasoning at 128K.

## Local self-knowledge

A short stable line directs the native model to a read-only `studio_environment` tool. The first matched Project request grew from 15,897 to 15,992 tokens, a 95-token difference. The detailed information arrives on demand. Observations are bound to the current managed local engine and available session tools. The service does not inspect prior conversations, arbitrary local files, environment variables or the process list to answer a question. No personal paths, addresses, credentials or private content are included in the result. The human-readable activity label is “Checking the local model and session.”

Both new test conversations used the tool once. They then reused the fresh facts, including on a conflicting old-note question. The earlier application queried general telemetry and could not identify the precise engine. The earlier answer was appropriately uncertain. The new model responses identified Qwen4-35B-A3B, the abliterated UD-IQ4_XS variant, the CUDA child process running RustingStrata 1.8.6, and the separate mmproj-Q8_0.gguf file. They corrected an incorrect backend premise and described the 27 layers, widths 1,152 and 2,048, and patch size 16. Both noted that compatibility with another encoder is untested. Both distinguished available web tools from confirmed reachability and a named-window grant from passive desktop access. A following basic arithmetic question used zero tools in either session.

The host reads the actual child launch arguments, the recognized binary hash and a bounded vision header. It reports 334 tensors and 446,571,248 stored scalar positions, of which 415,893,744 have vision names and 30,677,504 have merger names. File labels identify the configured model. This is not an independent audit of every weight. A separate file provides no evidence that a different encoder could be substituted successfully. The receipt distinguishes this chat's configured capacity from the shared engine's loaded capacity. There is no new desktop grant. The local tool is unavailable on the cloud path.

## Limits and next experiment

The change addresses an image-history transition during an active session. The engine can still reread when content or tools change, a chat is compacted, a mode switches, a saved state is too large, a different owner intervenes, or Studio restarts. A new binary changes the on-disk checkpoint fingerprint, so expect a cold first read after updating. Static controls and short answers favor the measured pilot. Long runs, varied natural documents, multiple images, concurrent clients and actual user workload are separate tests.

Next vary the ability to recover the right source after a revision and the reliability of tools that report ambiguous outcomes. Compare leaving the parked budget fixed against different priority rules when the app is under memory pressure. Check whether a real multi-step application can finish with less delay and fewer user interventions. Keep the original model and the separate precision and training decisions intact.
