# Replaying the Studio media-return trial

Uses RustingStrata by Vasyl Trefilov.

[Research report](../../studio-cache-identity.md) · [Interactive results](index.html) · [Numbers](measurements.json) · [Patch](media-return.patch) · [License](LICENSE.md)

## Offline evidence

Run `python -I -B -S -X utf8 verify.py` here with Python 3.10 or later and a compatible zlib build. This reconstructs the synthetic request fingerprints and recomputes the paired counts and comparisons. No inference, private profiles, media, network access, or model downloads are needed. The standalone HTML has no external dependencies.

The image is a generated solid square on white. The record exercises repeated inputs, a text interlude with a different template, a changed square, a changed fact, and an appended turn. The constant seed register for the longer check uses ordinary sentences and deliberately repeats vocabulary. Its length stresses cache preservation. It is a simple retrieval exercise, not a representative long-document reasoning benchmark.

## Engine setup

The original engine source is [RustingStrata 1.8.6](https://github.com/RustingStudio/RustingStrata/tree/55905881ac20e52de28438e4883c3a0daf41da86). Start with the Studio [idle checkpoint patch](../idle/studio.patch) at that revision and apply the additional patch in this directory. Both patches are modifications under RustingStrata License 1.0. The release preserves an eligible history before a change to or from the draft head's image-free execution mode. It restricts this continuation to inline image data. It allocates the extra snapshot only within the remaining parking budget. It leaves the background checkpoint writer and on-disk format alone. The additional patch was applied in a clean copy of the affected sources and compared byte for byte after normalizing line endings.

In a compatible checkout with LF endings and the upstream dependencies installed, use the corresponding absolute paths:

~~~sh
git apply --check /path/to/idle/studio.patch
git apply /path/to/idle/studio.patch
git apply --check /path/to/media-return/media-return.patch
git apply /path/to/media-return/media-return.patch
cargo test --locked --lib studio_checkpoint -- --test-threads=1
cargo build --locked --release --bin rustingstrata
~~~

Use a separate local test server and dedicated state directory. Keep the same owner, weights, tokenizer, GPU, context, sampling, cache and tool declarations between arms. The paired test used 135,168 positions, Q8 KV, chunk 4,096, 8 threads, a 4,096 MiB parking budget, 512 MiB VRAM margin and two draft tokens. Use the Studio-managed single-slot deployment without synchronous prompt persistence. Use test data only. Checkpoints can contain reconstructible information. Keep them local, with separate storage per model and access scope.

The opt-in environment variable is `STRATA_STUDIO_MEDIA_RETURN`. Set it to `0` and `1` in separate processes for the direct pair. Use fresh state per process. The integrated release sets the default in its clean local launch configuration. The model weights, Windows application and local runtime binaries are separate from this public research kit.

## Measurement definitions

- `fixtures.exercise(send)` calls the supplied function with a label, message history and expected result for each step. `fixtures.req(messages)` constructs the greedy request. The callback should invoke the isolated chat completions endpoint with those messages and retain the engine-reported counts. To create the long fixture, pass `long=True, padding=117900`. No credentials or executable tool targets are supplied.
- `release.off` and `release.on` are runs of the same final binary and ordered inputs. `ms` measures from the local client's request to the complete response. It excludes engine initialization, compilation and UI. Calls used a short output cap to isolate restoration. One arm followed the other and repeated the same inputs. This is an engineering diagnostic, not an estimate of average improvement. Compilation of the application briefly overlapped the off run, so treat the timing as descriptive. Cache counts and content checks are the principal evidence.
- The pilot contains exploratory runs using the earlier engine with and without MTP, a first patch, and an initially overlong calibration. The different padding string in the latter gave a larger system prefix, a useful independent check. Pilot hashes identify those requests only.
- The native trials used the packaged native service and normal Studio web shell in disposable profiles. A local fixed source supplied the same small record instead of a live website. Real tool selection, permission classification and model calls were used. The study recorded only message and schema fingerprints for comparison. No ordinary user's requests, screen content or page captures are in this kit.
- In the native measurements, usage tuples contain input, cached, time to first token in ms, total model duration in ms, and generated tokens. Foreground timings are the app's turn receipts. `media` counts inline images in chronological requests including the permission classifier. A stable prefix means the previous message list and tool declarations matched before appending the assistant and tool response. It does not identify the cause of every earlier miss.
- The original Project image control and standalone text control used the old app. The release tested both session types with and without an image, then two fresh self-knowledge conversations. The identity question asked for model, engine and vision packaging. The second turn introduced a mistaken older note about llama.cpp and encoder interchangeability. The remaining turns asked about desktop and web permissions, then elementary percent change. The receipt checks are presence tests. The qualitative review of answers is reported separately.
- The active child and the current chat may have different capacities while another chat runs. The tool explicitly distinguishes these. Its build label is derived from a recognized executable digest. A different build remains unverified until qualified. Quantization and model lineage come from the known launch names. Vision fields are bounded metadata and tensor shapes read from the actual file. Neither a capability name nor a successful HTTP response proves an operation succeeded.
