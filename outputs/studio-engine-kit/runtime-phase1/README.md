# Studio Runtime Phase 1

Open [the explorer](index.html) in a browser from a local copy. It embeds the disclosed results and makes no external requests. Read [the main report](../../studio-runtime-phase1.md) for the rollout decision.

## Verify locally

From this folder, run `python -I -B -S validate.py`. It needs Python 3.10 or later and the files here. The checks recalculate times from per-request entries, compare file hashes with the original fixtures, verify the four changed line endings, check source and return coverage, and reconcile the supplemental controls. No local models, GPU, network, keys or third-party packages are needed. Run without Python optimization so assertions stay enabled.

- [Primary plan](protocol.md) and [fresh project prompts](tasks.json) were frozen before the main comparison.
- [Architecture](design.md), [measurements](methods.md) and [identity fingerprints](identity.json) explain what runs are comparable. The reported client fingerprints cover the CLI bundle. The installed reference used a separate host wrapper for isolation.
- [Source, file and timing evidence](results.json) includes the final synthetic replies and request measurements. [Interruption plan](controls.md) and [control evidence](controls.json) keep stop, rejection and handoff tests out of the main results.
- [Additional comparisons](supplements.md) and [the targeted HTTP repeat](second-pass.md) address problems observed during the first session. The same HTTP input remains one exposed task. A targeted repeat cannot supersede the original run.
- See the earlier [standalone state component](../runtime/state.rs) and [offline checks](../runtime/README.md) for the underlying mechanism. Experimental third-party executable builds, proprietary assets, private operational data, client credentials and model files are excluded. The research artifacts check the measurements independently of the private Studio installation. They do not recreate a GPU run.

Uses RustingStrata by Vasyl Trefilov.
