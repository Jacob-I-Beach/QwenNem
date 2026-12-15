# Reasoning and expert count on the RTX 4060

Uses RustingStrata by Vasyl Trefilov.

## Recheck without a GPU

Extract the archive. From its root run `python -B -S work/qop4/independent.py` with a recent Python 3 using its standard library. Leave the Python assertions enabled. The verifier checks the archived hashes, trial source locks, inputs, usage records, control pairs, policy selection, timed outcomes, and the grammar study if present. It also replays the two local edit tasks inside temporary directories and exercises the follow-up validators. This operation does not contact a server. It uses arithmetic and an explicitly limited syntax tree interpreter for the code tasks and never executes arbitrary generated commands.

Open `outputs/Qwen4-reasoning-width/explorer.html` locally to change the per-job deadline and inspect individual prompts. The optional review in that directory stores its choices only on explicit export. It never sends responses to another machine. Links in the notes to the containing archive and older projects are relative to the original larger workspace.

## What is being compared

The primary experiment used one isolated native engine on the original Windows RTX 4060 PC. The release remained available as a rollback. Eight versus twelve refers to the routed experts in each of the 40 language layers. The shared expert remained enabled. Anchor comparisons use the previous pinned research build and its route fingerprints. All scored requests disabled storage of router dumps, used fixed placement, no speculative drafting and zero cached input. The first answers were generated independently. The correction comparison starts from the same failed or successful draft. The offline routing code assembles the measured calls and includes time for selected checks and real fixture effects. It never scores more than one delivery per project per route. Model loading and swapping costs are outside the measurement.

The fresh screen has sixteen small supplied-input tasks. Two extra count cases use an existing known contract. There are repeated controls, a small sampling diagnostic, longer-budget checks if triggered, and a separate exploratory format comparison. Never add those attempts to the number of independent projects. Private user files are not included. The saved outputs contain final replies, prompts, token counts, hashes and public check results. No private reasoning stream is needed for scoring.

## Source layout

- `tasks.py`, `checks.py`, `grade.py` and `trial.py` in work/qop4 are the frozen core. They separate user inputs, the public witness, independent evaluation and the local measurement driver.
- `audit.py`, `route.py` and `analyze.py` implement reconciliation and policy accounting. `contracts.py` holds the separately locked field-shape study. The public tests are intentionally weaker than some final checks.
- `certify.py`, `test_certify.py` and `proofs.py` contain the follow-up schedule and overlap checks. Their caller supplies a complete, typed contract. These checks are not part of the frozen primary study.
- `display.py`, `ballot.py`, `vote.html` and `view.html` build the explorer and optional review. The remaining scripts support diagnostics and evidence preparation.
- The earlier controller modules are under work/sv2 and work/sv3. The earlier engine scripts are under work/qop2 and work/qop3.

## Engine and live reproduction

The engine is based on RustingStrata 1.8.0, revision b53d6db13f420be53b160add1aae7c4763d2f278. Original author Vasyl Trefilov. The cumulative width patch in outputs/Qwen4-routing-observer/width-pilot adds optional router observations and fingerprints, a selectable expert count and a separate normalization denominator to both CUDA routing paths. The patch is covered by the included RustingStrata License 1.0. This experiment uses ordinary normalization only.

Full inference requires the original environment including the edited SC117 GGUF pair, NVIDIA runtime libraries, pinned executable or build, local manifests, Python dependencies and server. The archive does not include GPU binaries, the checkpoint or the whole prior project. The live driver temporarily releases an idle service and restores it. Running live measurements requires a new isolated work directory and fresh output locations. Never point a replay at an active session. Use the independent verifier above to inspect the saved results without live model access.
