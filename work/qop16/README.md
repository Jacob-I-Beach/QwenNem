# Local Qwen shared-expert training and measurement

Open outputs/Qwen4-shared-transfer/explorer.html directly in a browser. The embedded dataset is synthetic, there are no network requests, and reply comparisons are available for each original and repeated case. The detailed research decisions are in report.md.

## Check the evidence offline

Extract the archive into a short folder path. Run the following command from its root with Python 3.11+ and assertions enabled.

    python -B -S -X utf8 work/qop16/checks16.py

This standard-library check verifies stored SHA-256 fingerprints, the paired assignment, all condition receipts, reconstructed requests, reply hashes, counters, comparison scores, the fixed rerun, model selection, follow-up token equality, and the causal contrasts in the saved results. An unsigned digest manifest cannot independently certify the host computer or runtime.

The numerical version of the archive additionally includes synthetic activation matrices, dequantization references and the selected output rows for the local approximation. With NumPy, SciPy, Requests and psutil available run the check below. This repeats the low-rank fit from the recorded GPU activations and compares it with the exported tensors. It does not run inference. Small floating-point differences across BLAS implementations are possible.

    python -B -X utf8 work/qop16/numeric16.py

The live capture and generation drivers are records for this Windows project, not standalone launchers. They depend on the original binaries, compiled GPU kernels, source archive, toolchain, official model layout and local service. The package omits full model shards, executables, credentials and personal chats. Only selected projection blocks and experimental overlays are included. Research-only weight files are bound to specific tensor layouts and the original model revision. Do not combine the overlays. None is the current daily profile.

## Software and model credits

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov, original author. The two research patches target commit b53d6db13f420be53b160add1aae7c4763d2f278 separately and add a one-token measurement path, selected activation capture and restricted same-layout read-only tensor replacement. The modified inference software remains under the included RustingStrata License 1.0. The changes are local research with no upstream endorsement.

The weights derive from Qwen4-35B-A3B and the SC117 abliterated UD-IQ4_XS release at the revision in the checkpoint record. Original and modified blocks are identified by SHA-256 in measurements.json or ablation-plan.json. Modifications were made on December 13, 2026 for this local experiment. The included Apache 2.0 model license remains applicable to the corresponding weight material.
