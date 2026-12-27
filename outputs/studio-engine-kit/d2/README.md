# D2 evidence and offline replay

[Open the study](../../studio-d2.md) · [Compare paired responses](index.html) · [D1 readiness checks](../d1/README.md)

Uses RustingStrata by Vasyl Trefilov. The [research modification](source/score.patch) adds conditional teacher-forced scoring of assistant tokens to the previous test reader. RustingStrata and these related modifications are distributed under the included [RustingStrata License 1.0](source/LICENSE.md). No endorsement is implied.

## Check the record

Run from this directory using Python 3.11 or newer with SQLite enabled.

    python -I -B -S verify.py

The verifier reads D1 inputs and these saved results. It does not start Studio or a GPU. It checks the pre-run inputs, training step selection, numerical summaries, per-token accounting, signed controls, hidden SQL fixtures, reference hashes, reviewed outcomes, tool-call matching, generated responses, rollback and offline explorer.

| Record | What to check |
|---|---|
| [Plan](plan.json) and [frozen projects](projects.json) | Exactly 12 D1 teaching examples. The other 12 scored sequences are used only for validation. The 28 fresh questions were kept outside fitting and selection. |
| [Training measurements](step.json) | Objective per sequence, low-rank approximation by projection, dose sweep, held-out scores and serialized factor fingerprint. Scores are teacher forced. |
| [Control identities](before.json) and [reader inputs](boundary.json) | Original model hashes, Q8 spans and token-span identity. |
| [Export](export.json) and [smaller overlay](small.json) | Squared desired versus achieved change, directional agreement and byte counts for the active, fixed, negative and reduced steps. |
| [Trajectory records](native.json) and [summary](diagnosis.json) | Six main scoring passes, plus reconstructed teacher-forced observations. The order of each native position record is token offset, assistant span index, expected token ID, actual highest-scoring token ID, negative log likelihood, then the gap to that highest logit. |
| [Split plan](split-plan.json), [opening check](opening-plan.json), [measurements](split-records.json), [summary](components.json) | Follow-up selected after seeing the combined score shift. The two half-steps keep the other half exactly unchanged. The lower dose uses the original direction. The second rollback is a separate run. |
| [By token role](inspection.json) | Openings, internal tokens and end markers counted separately. |
| [Fresh project records](observations.json) and [summary](results.json) | Both checkpoints, with and without a generated task summary. Includes final replies, attempted lookups, local usage counters, timing, test results and disposition. |
| [Validation rollouts](rollouts.json) | Follow-up from the same initial tool requests. Distinguish requesting the right record, answering correctly, and producing the exact requested form. |
| [Timing](timing.json) and [sensitivity](sensitivity.json) | Compare actual elapsed time, time on joint successes and scores after extracting a single SQL query, or changing the rule for a short answer. |
| [Prompt parity](prefixes.json) and [client order](wire.json) | CPU rendering, both field orders and all 24 permutations of four keys on two checkpoints, plus a separate restoration. Use [the corrected reader](source/client-order.patch) after the earlier score patch. |
| [Proposed corrections](lessons.json) and [token checks](parity.json) | 28 synthetic demonstrations and four reconstructed recovery states. These are separate from the actual training inputs. |
| [Restoration](production.json) and [replayed replies](restored.json) and [final installation identity](final.json) | Hash of each stage, release binary identity and paired replay checks. The sample of six is the beginning of the same schedule in a fresh server process. |
| [Digests](checksums.json) | Hashes of study files, excluding the digest inventory itself. |

## Scoring

The primary metric is an accurate delivered result within 90 seconds. It includes explicit answer constraints and whether an avoidable lookup was made. A lower score on strict delivery can coexist with a correct central result. An accurate explanation need not match any one reference sentence. A substantive false claim can fail the supporting grade even when the headline answer is right. Exact single-numeral and exact rewrite tasks have separate deterministic checks. All other free responses were reviewed by one AI author using a response key without version, timing, summary or tool labels. Language or the answer itself can sometimes reveal a treatment. No human votes were used.

A SQL response can be one query inside a single code fence. The checker loads six deterministic in-memory SQLite populations for each question. It executes only a single read-only statement, with a SQLite authorizer, length limits and a progress limit. Independent Python functions derive the expected rows. Both correct and opposite-premise reference queries are checked. No generated Python runs in the grader.

Conditions share the same order and task budgets. The requested operation summary is attempted even for a short request. A truncated or empty summary does not enter the solve prompt. Its time and tokens are still charged. The short summary describes the requested operation. Private reasoning is excluded. All external notices are local fiction. Live browsing and desktop work remain separate tests.

The raw meaning field in results.json requires the complete SQL response to parse. The viewer and report use the separate sensitivity.json check for underlying results. It credits a single extracted query when it passes the same six fixtures. The strict delivery score is invariant to this review. The optional explicit_short sensitivity limits a sampling response to 60 whitespace-separated words. The extra_ok sensitivity ignores support and formatting but still requires the central result, appropriate actions, completion and deadline.

The project-paired interval resamples whole families with replacement 10,000 times, retaining the two variants together. The twelve pairs and four individual retention projects are intentionally heterogeneous. This descriptive interval does not capture differences between authors, decoders, hardware or future model versions.

## Order and rendering

The scored prefix table covers the 24 reference sequences and their 29 assistant boundaries. The full token arrays are for synthetic reference text. They include no private model deliberation. The library sources rendered the same inputs offline. To replicate the CPU test, build [the CPU example](source/d2_tokens.rs) against each source tree, and use the same GGUF tokenizer. The example accepts one synthetic request per line on standard input. [Prefix checks](prefixcheck.py) and [order probes](orders.py) show exactly how the payloads were constructed. The clean offline verifier uses the saved records.

Only a comparison with the actual prompt can establish input equality. Standard JSON digests with sorted object keys establish semantic equivalence only. The additional request hashes here preserve field order. The live API recorded token counts, while the scoring reader and CPU probes recorded exact tokens. High and Off use different prompt endings.

## Limits of reproduction

The offline checks verify stored evidence and calculations. They cannot independently establish semantic grades, repeat CUDA inference or recreate model weights. The optional [source directory](source/) contains the local training, scoring, export and delivery drivers for inspection. They depend on the earlier research tree, verified original checkpoint, isolated Studio runtime launcher, compiled toolchain and a CUDA PyTorch environment. The local binary, adapter files, complete weights, activation files, private app source, raw internal reasoning, transcripts and credentials are excluded. See [the D1 experiment](../d1/README.md) for the reconstructed graph and its parent artifacts.

The trials use zero temperature, fixed expert placement, a 2,048-token prefill chunk, 4,096 MiB of cache parking and no speculative drafting for attribution. They do not benchmark the timing of the everyday adaptive app. No project from this study is eligible for an untouched release comparison.
