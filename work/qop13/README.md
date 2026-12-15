# Qwen on the 8 GB RTX 4060

Open `outputs/Qwen4-phase-memory/explorer.html` for the interactive comparison. The page works offline. Start with `outputs/Qwen4-phase-memory/report.md` for the study decisions.

## Check the recorded experiment

From the extracted directory run `python -B -S -X utf8 work/qop13/verify13.py` with Python 3.10 or newer, assertions enabled. This uses only the Python standard library. It checks the archive, synthetic request bodies reconstructed from the prompts and recorded replies, usage counters, sample hashes, checks on phase transitions, selection, results and dashboard. It does not start a model, contact a service or change files. The file hashes detect changes relative to this package. They are not a signed third-party attestation.

## What is included

- The two Rust patch revisions, original license, build fingerprints, protocols, recorded replies, phase events, token ledger extracts, temperature and resource samples, input text and offline analysis.
- The original and revised primary runs share one score table. The 3,072-token boundary check and repeat with a large signed correction are separate diagnostics. No timing is projected from counting speed.
- The live test drivers document this particular Windows installation. They rely on separate pinned upstream sources, GPU drivers, compiled kernels, toolchain, installed model files and the normal local service. The kit contains no model, binaries, credentials or personal chats. Use the offline verifier for self-contained reproduction of the analysis.
- `flex.patch` is the experimental revision against the original source, superseding the first patch. Both target RustingStrata 1.8.0, commit b53d6db13f420be53b160add1aae7c4763d2f278. The changes coordinate prefill workspace sizing, CUDA graph invalidation, synchronization, expert-cache resizing, measured pressure recovery and phase logging in a single text slot. Both use the stock GPU. No production recommendation or official endorsement is implied.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The original project is by Vasyl Trefilov. The modified RustingStrata software, including the patches, remains under RustingStrata License 1.0 in LICENSE.md.
