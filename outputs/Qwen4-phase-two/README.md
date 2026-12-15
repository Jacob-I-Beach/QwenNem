# Qwen'Nem • Phase 2 research kit

The [report](report.md) gives the findings. Open [the explorer](explorer.html) in a browser to change the score, select a project and inspect the three actual outcomes. Additional tabs cover the search and file-scope follow-ups. The page works offline. All prompts, file contents, tool messages and model answers in the studies are synthetic research material.

## Recheck the evidence

After extracting the kit, run `python -I -B -S verify21.py` in this directory with Python 3.10 or later. This standard-library audit verifies the checksums, matched projects and denominators, request accounting, placement, original configurations, response receipts, aggregate timing and campaign totals. It never starts a model or connects to a service. It does not independently adjudicate the meaning of a reply. Read the individual reviews and counterexamples before adopting a conclusion. A checksum demonstrates consistency with the included record, not independent attestation.

## Where to look

- [Methods](methods.md), [predeclared design](protocol.json), [prompts and starting files](inputs.json), [answer and action criteria](outcomes-key.json), [preflight](preflight.json) and [end-state check](postflight.json).
- [Per-attempt CSV](trials.csv), [unadjusted automatic results](machine.json), [reviewed grades and comparisons](results.json) and [decision-level audit](decision-audit.json). The CSV uses 1 for the first policy tested on a given project and 3 for the last. The letters A, B and C are policies. An attempt is a whole agent session and can consume several model requests.
- [Block 1](block-0.json), [2](block-1.json), [3](block-2.json), [4](block-3.json), [5](block-4.json) and [6](block-5.json) contain engine receipts, unscored primer, visible actions, tool feedback, saved outputs and model call metadata. The raw system profile and credentials stay outside this kit.
- [Search protocol](progress/protocol.json), [receipts](progress/data.json) and [review](progress/results.json). [File protocol](scope/protocol.json), [receipts](scope/data.json) and [review](scope/results.json). [Separate regression plan](scope/replay-plan.json), [receipts](scope/replay-data.json) and [results](scope/replay-results.json) revisit one exposed failure under two folder layouts. These four replays are outside the fresh-case scores.
- [Follow-up decisions](development.md) and [development evidence](development.json) identify exposed examples. Keep them out of evaluations and human preference totals. No weights were updated.

Source copies document the experiment. They use the original working tree, dependencies, loopback fixtures, engine build and installed model. The offline audit is the portable entry point. The live drivers control an existing application and should be studied in their original environment. This archive omits model weights, runtime binaries, live personal settings, user chats and all sealed project material.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. [License](LICENSE.md)
