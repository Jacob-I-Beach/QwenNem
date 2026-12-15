# Local Qwen activation and placement experiment

Read outputs/Qwen4-activation-stability/report.md or open the self-contained explorer.html in that folder. The dashboard does not use a network connection.

## Offline checks

Extract the package, keep the relative directory structure, and use Python 3.11 or later with assertions enabled. Run this command from the extracted root.

    python -B -S -X utf8 work/qop17/verify17.py

This standard-library verifier checks the package manifest, study plans, stored scores, controls, interchanges, frozen expert sets, model request bodies and response digests, counters, profile consistency, and delivery and timing summaries. The unsigned SHA-256 manifest verifies the copies relative to the included data. It cannot independently attest hardware or repeat model inference. The file comparison.csv contains one row per scored answer, not the warm-up calls.

## Reproduction on the original project

The measured internal values remain in the private experiment folder under work/qop17/runs on the original workstation. The compact kit includes the derived results, scoring traces, learned directions and code. To conserve local storage it omits the bulky raw tensor buffers, runtime binaries, full model and compiled kernels. The CPU-only localcheck17.py in the original project also reconstructed the 10,544 intervention payloads from those buffers and compared each hash. The two Rust patches target the original clean version independently. The second concentrates on adjacent and crossed paths between blocks 28 and 39.

The numerical-set.f32 and narrative-set.f32 files are binary expert-membership seeds for the project’s isolated research loader. The trials kept 963 slots across 41 sets of 256 expert identities including the loaded drafting layer. These seeds are synthetic and specific to this exact model, supported runtime and memory layout. They contain no weight values. The experiment uses a separate process and cache with native input-time and generation-time swaps disabled and checks the actual membership every time. The seeds are not drop-in replacements for a normal adaptive profile. No settings were installed in Qwen Code.

The Windows live drivers expect the original project layout and local service. Do not invoke them for offline verification. The only previous experiment files copied into the package are synthetic prompt and review records used to reconstruct the sample. No personal chat or private media entered these tests.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The original author is Vasyl Trefilov. The modified software and patches remain under RustingStrata License 1.0 as included in LICENSE.md. Changes include opt-in single-token activation capture, temporary interchange, position-controlled continuation, expert placement fingerprinting and optional drafting control. The upstream project has not endorsed these changes.
