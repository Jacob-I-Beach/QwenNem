# Original and trained Qwen in the Desktop agent

[Read the comparison](report.md) · [Open the local explorer](explorer.html) · [See the design](methods.md)

Download the study folder and open **explorer.html** locally. It needs no model, login or internet connection. Select a topic or filter to disagreements, then choose a project. The panels show each answer, tool results, file changes, hidden checks and review rationale. Each project carries equal weight regardless of length. Four examples in an area are too few to rank whole subjects.

## Recheck the results

Run this in the extracted directory with Python 3.11 or newer and assertions enabled.

```text
python -I -B -S verify29.py
```

The verifier checks the local [manifest](SHA256SUMS), the frozen files, operating conditions, request counts, receipts, file digests, reviewed outcomes, timing comparisons and gate decision. It recomputes totals from the labeled trajectories. It cannot independently decide subjective judgments, regenerate a session or rerun the protected execution environment. Hashes establish consistency with the included manifest.

| Material | Record |
|---|---|
| Design and assessments | [Protocol](protocol.json) · [Starting projects](projects.json) · [Criteria](criteria.json) · [Verdicts](verdicts.json) |
| Recorded performance | [Summary](results.json) · [Inputs](input-match.json) · [Engine batches](batches.json) · [Per-project evidence](observations.json) |
| Repetition follow-up | [Plan](followup-plan.json) · [Initial replay](followup.json) · [Matched check](paired.json) |
| Long-context retention | [Plan](long-plan.json) · [Layout](long-layout.json) · [Original](long-A.json) · [R4](long-B.json) |
| Release controls | [Postflight](postflight.json) · [UI](ui.json) · [Offline scoring](score29.py) |

The source directory contains the study drivers. They depend on the earlier local research setup and can temporarily unload a running local model. The offline verifier never starts them. No original weights, adapters, private conversations, media, credentials, operator notes or model reasoning streams are included. The source documents, products and search pages are fictional exercises. Tool evidence has been shortened or redacted where appropriate. The release should not be used as a fresh test after inspection.

Uses RustingStrata by Vasyl Trefilov.
