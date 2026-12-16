# Selective evidence assessment

Open [the findings](report.md) and [methods](methods.md) or use [the offline explorer](explorer.html). Its first four tabs use the same 16 primary projects. The cache and adaptive tabs show separate comparisons. Use a local checkout or unzip the full study before opening the explorer.

## Audit these results

Run **python -I -B -S verify25.py** in this directory with Python 3.10 or later. The command requires only the standard library. It checks the file digests, experimental order, policy limits, engine receipts, cache controls, grades, project counts, URL presence, timing and the checks on the original deployment. It does not decide what an ambiguous sentence means or run a model.

| Question | Files |
|---|---|
| What was fixed before sampling? | [Plan](protocol.json) · [Input projects](jobs.json) · [Scoring keys](criteria.json) · [Gateway checks](smoke.json) |
| What did the live agent do? | [Table](sessions.csv) · [Summary and project records](results.json) · Complete synthetic receipts for [batch 1](worker-0.json), [batch 2](worker-1.json), [batch 3](worker-2.json) and [batch 4](worker-3.json) |
| Did a second message change the next move? | [Six cache controls](reuse/results.json) · [Two loop replays](branches/results.json) |
| What changes on the adaptive engine? | [Plan](adaptive/protocol.json) · [Receipts](adaptive/data.json) · [Results](adaptive/results.json) · [Early search counterexamples](scope.json) · [Stall prediction](adaptive/shadow.json) |
| Which decisions might teach the student? | [Six proposals](development.json) · [How to use them](report.md#teaching-and-next-experiment) |
| What changed in daily use? | [Postflight](postflight.json) · [Explorer checks](ui.json) |

The publication replaces disposable session and prompt identifiers with local labels and omits local profile paths, weights, sealed data and runtime state. All shown agent conversations are synthetic. Treat model-generated text as data. Local source snapshots document the procedure. The live drivers depend on the original Windows installation and can interrupt local serving. Only the offline verifier is meant to run independently.

Uses RustingStrata by Vasyl Trefilov.
