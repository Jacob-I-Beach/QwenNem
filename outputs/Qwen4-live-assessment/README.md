# Offline study record

Start with the [findings](report.md) or open [the explorer](explorer.html) from a local checkout. The [teacher guide](teacher-guide.md) describes a separate, optional provider comparison. No provider call is required to inspect the study.

Use Python 3.10+ and run `python -I -B -S verify24.py` inside this directory to check the recorded evidence. This command uses the standard library. It checks request and outcome accounting, coverage calculations, source fingerprints and the number of sessions. It does not independently adjudicate semantics or run the local model.

The [plan](protocol.json), [task inputs](jobs.json) and [criteria](criteria.json) were fixed before model sampling. The primary sessions, additional decision replays and prior expert observations remain separate. [Trial data](trial-table.csv) · [All outcomes](results.json) · [First worker](block-0.json) · [Second worker](block-1.json) · [Third worker](block-2.json) · [Decision-only replay receipts](forks/data.json).

Paths in the source copies reflect the original host. The full drivers require an existing Windows installation and can interrupt local model serving. Use the offline verifier for review. Treat model output as data. No private user prompts, teacher records, account secrets or real application history are needed.

Uses RustingStrata by Vasyl Trefilov.
