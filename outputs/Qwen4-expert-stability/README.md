# Expert placement and local inference

Open [the report](report.md) or [the offline explorer](explorer.html). [Methods](methods.md) explains the experimental design.

The included `proof18.py` verifies recorded results using only the Python standard library. Run `python -I -B proof18.py` after extracting the entire kit. It makes no model requests or changes to your installation. The per-file SHA-256 list covers all other entries in this archive. The separate package receipt sits alongside the downloadable archive.

- `cal` and `rep` hold one-token measurements. The number suffix in `cal1`, `cal2`, `cal3`, `cal4` and `rep4` selects an activation scaling treatment. The [switch table](switches.csv) lists each active intervention in the first experiment. The control rows and full route identities remain in the JSON records.
- [All short outcomes](work-results.json) are paired by question and workload order. The ten individual work files retain the measured server placements, generated text and timings. A restoration slot count is a measurement of actual changed slot owners. An expert address in the runner is ephemeral.
- [Desktop handoffs](desktop-results.json) and [the isolated error analysis](triage.json) report real model calls. Unedited grades, the visible task attempts and saved-file checks remain distinct from the reviewer’s judgments. The primary work and follow-up diagnoses have different splits.
- The first two patches both start at upstream RustingStrata 1.8.0 revision b53d6db13f420be53b160add1aae7c4763d2f278. Apply at most one to an independent source checkout. The scale patch includes the study changes. Research scripts rely on the existing project directories, prior lab modules and installed Windows tools. The kit supports standalone verification of the supplied receipts. Live reproduction also requires the matching model and local setup. No prebuilt engine, account key, working installation or model weights are included.
- Neither binary cache indicator is a model adapter. Use only with the matching research geometry. No change to a running assistant is needed to read these results.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The research patches and modifications to the upstream code are distributed under the [RustingStrata license](LICENSE.md). The first build adds single-token execution-device switches, lookup audits, protected layers and per-project restoration. The second adds a CUDA activation packing routine for testing scale grouping. No endorsement is implied.
