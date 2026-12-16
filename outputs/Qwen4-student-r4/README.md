# Student R4 · Evidence, tool choice and completed actions

Start with the [findings](report.md) or open [explorer.html](explorer.html) after downloading the folder. The explorer works offline. It contains generated synthetic outputs, the simulated evidence, tool operations, method comparisons and structural measurements of Extra High streams. Select the subject to inspect each model’s work.

## Verify without a GPU or network

From the extracted study folder, run Python 3.11 or newer with normal assertions enabled.

```text
python -I -B -S verify28.py
```

The script validates [SHA256SUMS](SHA256SUMS), the recorded plans, study-level checks, numerical controls, dataset split, optimizer schedule, selected checkpoints, export consistency and replay grades. It recalculates the paired results from individual answers, checks receipts against the model ledger, reconstructs the menu comparison, checks the suffix diagnostic and regenerates the proposed curriculum. It needs no model, paid credentials or third-party package. Hashes verify the contents of this bundle against its own manifest. Independent reproduction from the original checkpoint is a separate task.

- [Training procedure](methods.md) and [causal probes](authority.md)
- [DeepSeek comparison](teachers.md) and [scope of teacher overlap](overlap-results.json)
- [Fixed comparison](design.json), [grading](scoring.json), [optimizer](optimization.json), [weight bindings](transfer-lock.json) and [project outcomes](results.json)
- [Failure accounting](failure-types.json), [streaming](signals.json), [receipt conflict](menu-results.json) and [native Desktop](app-results.json)
- [Teacher-forced follow-up](edge-results.json) and [alternative training set](revised-examples.json)
- [Host restoration](postflight.json), [browser test](ui.json) and [runtime changes](r4.patch)

## What the bundle excludes

The archive omits original weights, trained factors, native executables, model-generated reasoning, raw provider replies, credentials, application profiles, personal media, actual chat logs, captured activation tensors and the sealed evaluation reserve. Identifiers and answers in the new exercises refer to invented entities. The source directory includes a historical set of research drivers and the template for the viewer. Those drivers depend on the lab layout, software and linked prior experiments. Some can load or unload models. The provider driver, when deliberately run with a credential in a configured lab, can incur charges. Only the verification command above is needed to inspect the results.

The authoring repair contains 24 families, with 24 presentations of each. The two tested students were fitted on the earlier version. Treat all question families in this bundle as exposed and unsuitable for future independent acceptance tests.

Uses RustingStrata by Vasyl Trefilov. See the included [license](LICENSE.md).
