# RTX 4060 routing study · December 12, 2026

Uses RustingStrata by Vasyl Trefilov.

## Inspect the results offline

Extract the archive. Run `python -I -B -S recheck.py` from its root with a recent Python 3. No third-party packages, model files, service or network connection are needed. The script checks the included file hashes, request groups, visible answers, trace fingerprints and counts, recomputes exact and exploratory grades from the 120 saved answers, and verifies the opening and closing eight-expert repeats. The separate `python -B lessons.py` recomputes twelve development targets and validates the saved lesson records. Keep the two scripts and the enclosed folder layout together.

Open `outputs/Qwen4-routing-observer/explorer.html` for interactive comparisons. Its charts are embedded. The two report files link to the receipts. Links to earlier studies, the project roadmap and the containing ZIP refer to the original project folder. The included JSON protocols record the actual questions, design and measured conditions. The opening and closing repetitions are the same twenty questions. Review the format diagnostic separately from the declared primary grade.

## Source and modifications

The upstream engine is RustingStrata 1.8.0 at commit `b53d6db13f420be53b160add1aae7c4763d2f278`. Original author Vasyl Trefilov. The modified engine source is distributed under the RustingStrata License 1.0 in LICENSE.md. Each patch applies independently to the upstream revision with LF line endings.

- `observer.patch` adds optional copies of the unnormalized router scores, selected expert records and vocabulary score fingerprints for single-device greedy inference.
- `width-pilot/width.patch` includes that observer and adds an experimental active count of 8, 12 or 16 and a separate denominator for both CUDA routing paths. Apply only this patch for the widened build. The shared path and model files remain unchanged.

## Reproduction boundaries

The code under `work` preserves the original Windows research scripts. Running new inference requires a separate copy of the local research project. It needs the pinned Git source archive, MSVC 2022, the original Rust toolchain and offline Cargo dependencies, compatible CUDA libraries, the original model and service, and the project manifests. Live scripts can temporarily unload and restore the idle local service. Use a fresh experiment directory. Do not execute those scripts for routine score verification. The archive excludes the model, compiled executables, credentials, private chat material, raw GPU buffers and uncompressed per-token binary dumps. Offline checks verify the exported measurements and fingerprints. Recomputing the original router selections from scratch requires the archived raw run folders or a new run.

1. The qop2 stage builds the isolated observer with build.py and freezes fixtures with fixtures.py. The run.py runner compares the release, observer disabled, selected-route logging and full score capture. inspect_probe.py and metrics.py check the raw records. report_data.py records both completed blocks and the excluded block. resume.py documents a specific disk interruption. The successful second cohort is named draft-restart. On a clean uninterrupted run, update that historical folder mapping and omit the excluded-block comparison.
2. The qop3 stage builds the cumulative change with build_width.py and compile_width.py. pilot.py registers the trial and runs the six blocks. cases.py and scoring.py supply the frozen protocol. results.py computes the declared grades, while structure.py, check_answers.py and publish_data.py implement the additional diagnostic. validate_ui.py checks the dashboard locally.
3. The original live analysis used Python, NumPy, psutil and requests. The browser check used Playwright and Edge. The source snapshots retain file hashes and local-path expectations. The fixed placement, short inputs and greedy direct responses make this a mechanism check. Product latency, a 128K input, reasoning-enabled workloads and the laptop require separate measurements.
