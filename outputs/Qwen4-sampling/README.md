# Desktop sampling comparison

[Study](report.md) · [Inspect attempts](explorer.html) · [Methods](methods.md) · [Audit response](review-audit.md)

Download the study folder and open **explorer.html** locally to use the interactive comparison. It includes the prompts, simulated public records, visible answers, actions, resulting files, grades and timing. The Desktop columns show complete attempts under each seed. The direct and preview panels are separate exercises with different conditions. The 150-second repeats are in the [longer-limit file](extended.json) with [their grades](extended-grades.json).

## Offline verification

From an extracted copy, run Python 3.11 or newer with assertions enabled.

```text
python -I -B -S verify30.py
```

This performs no paid calls, model generation, package downloads or profile changes. It checks the [file manifest](SHA256SUMS), protocol hashes, project membership, original request identity, usage records, effective sampler fields, application controls and independently recomputed summary. It replays recorded judgments rather than obtaining a fresh human opinion. Complete reproduction of GPU inference would require the installed runtime, model, historical lab drivers and device configuration. This archive excludes those heavyweight components, credentials, raw thought text and personal chat data. Source files under the source directory are references to the research implementation. Some drivers can unload the ordinary model when run in a configured lab. The launcher is machine-specific and is not needed for the audit.

| Evidence | Files |
|---|---|
| Main | [Protocol](protocol.json) · [Tasks](projects.json) · [Criteria](criteria.json) · [Attempt records](evidence.json) · [Score](results.json) |
| Settings | [Smoke test](smoke.json) · [Receipts](confirmation.json) · [Ordinary](ordinary.json) · [Preview](preview.json) |
| Direct | [Cases](direct-plan.json) · [Outputs](direct.json) |
| Timer | [Plan amendment](timer-plan.json) · [Regression](timer-check.json) · [Repeated projects](extended-ids.json) |
| Effort | [Opt-in preview check](trial-plan.json) · [Runs](trial.json) · [Grades](trial-grades.json) |
| Other | [Hindsight flags](hindsight.json) · [Precision and power](tensor-check.json) · [Restoration](postflight.json) · [UI](ui.json) |

All project prompts here are development material after exposure. Uses RustingStrata by Vasyl Trefilov.
