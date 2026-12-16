# Selective evidence assessment

Open [the findings](../../outputs/Qwen4-selective-assessment/report.md) and [methods](../../outputs/Qwen4-selective-assessment/methods.md) or use [the offline explorer](../../outputs/Qwen4-selective-assessment/explorer.html). Its first four tabs use the same 16 primary projects. The cache and adaptive tabs show separate comparisons. Use a local checkout or unzip the full study before opening the explorer.

The files here are the original experiment scripts. Use the released study for offline validation.

## Audit these results

Run **python -I -B -S verify25.py** in the [published study directory](../../outputs/Qwen4-selective-assessment) with Python 3.10 or later. The command requires only the standard library. It checks the file digests, experimental order, policy limits, engine receipts, cache controls, grades, project counts, URL presence, timing and the checks on the original deployment. It does not decide what an ambiguous sentence means or run a model.

| Question | Files |
|---|---|
| What was fixed before sampling? | [Plan](../../outputs/Qwen4-selective-assessment/protocol.json) · [Input projects](../../outputs/Qwen4-selective-assessment/jobs.json) · [Scoring keys](../../outputs/Qwen4-selective-assessment/criteria.json) · [Gateway checks](../../outputs/Qwen4-selective-assessment/smoke.json) |
| What did the live agent do? | [Table](../../outputs/Qwen4-selective-assessment/sessions.csv) · [Summary and project records](../../outputs/Qwen4-selective-assessment/results.json) · Complete synthetic receipts for [batch 1](../../outputs/Qwen4-selective-assessment/worker-0.json), [batch 2](../../outputs/Qwen4-selective-assessment/worker-1.json), [batch 3](../../outputs/Qwen4-selective-assessment/worker-2.json) and [batch 4](../../outputs/Qwen4-selective-assessment/worker-3.json) |
| Did a second message change the next move? | [Six cache controls](../../outputs/Qwen4-selective-assessment/reuse/results.json) · [Two loop replays](../../outputs/Qwen4-selective-assessment/branches/results.json) |
| What changes on the adaptive engine? | [Plan](../../outputs/Qwen4-selective-assessment/adaptive/protocol.json) · [Receipts](../../outputs/Qwen4-selective-assessment/adaptive/data.json) · [Results](../../outputs/Qwen4-selective-assessment/adaptive/results.json) · [Early search counterexamples](../../outputs/Qwen4-selective-assessment/scope.json) · [Stall prediction](../../outputs/Qwen4-selective-assessment/adaptive/shadow.json) |
| Which decisions might teach the student? | [Six proposals](../../outputs/Qwen4-selective-assessment/development.json) · [How to use them](../../outputs/Qwen4-selective-assessment/report.md#teaching-and-next-experiment) |
| What changed in daily use? | [Postflight](../../outputs/Qwen4-selective-assessment/postflight.json) · [Explorer checks](../../outputs/Qwen4-selective-assessment/ui.json) |

The publication replaces disposable session and prompt identifiers with local labels and omits local profile paths, weights, sealed data and runtime state. All shown agent conversations are synthetic. Treat model-generated text as data. Local source snapshots document the procedure. The live drivers depend on the original Windows installation and can interrupt local serving. Only the offline verifier is meant to run independently.

Uses RustingStrata by Vasyl Trefilov.
