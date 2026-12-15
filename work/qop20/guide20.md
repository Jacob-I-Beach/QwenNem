# Reusing the evaluation

[Results](../../outputs/Qwen4-program/report.md) · [Dashboard](../../outputs/Qwen4-program/explorer.html) · [Scoring rules](methods.md) · [Teaching records](../../outputs/Qwen4-program/teaching-v1/README.md) · Optional feedback *(separate artifact)*

## What is ready

The version 1.0.0 program has independent input and key files, an automated gate, direct and Extra High tests, an archive generator, real Desktop sessions, a machine grader, separate reviewer decisions and a comparison runner. A locked version is a development instrument. Freeze a new version for any changes to the data or contracts. The sealed reserve is intentionally missing. All links in the research snapshot resolve relative to the surrounding project where those records are available.

- [Cases shown to the assistant](../../outputs/Qwen4-program/suite-v1/inputs.json) and [separate checking rules](../../outputs/Qwen4-program/suite-v1/keys.json)
- [Original order, budgets and pass criteria](../../outputs/Qwen4-program/suite-v1/protocol.json)
- [Engineering checks](../../outputs/Qwen4-program/baseline/integrity.json) and [stock release comparison](../../outputs/Qwen4-program/baseline/release-check.json)
- [Both short-answer modes](../../outputs/Qwen4-program/baseline/capability-grades.json), [effort changes](../../outputs/Qwen4-program/baseline/effort-delta.json), [128K results](../../outputs/Qwen4-program/baseline/archive-grades.json)
- [Original agent grades](../../outputs/Qwen4-program/baseline/machine.json), [reviewed outcomes](../../outputs/Qwen4-program/baseline/reviewed.json), [file tests](../../outputs/Qwen4-program/baseline/behavior-checks.json), [tool timing](../../outputs/Qwen4-program/baseline/trajectory.json)
- [First block](../../outputs/Qwen4-program/baseline/agent-0.json) and [second block](../../outputs/Qwen4-program/baseline/agent-1.json) contain the captured synthetic workspace, action and timing records.
- Review data collection *(separate artifact)*
- [Candidate scoreboard](../../outputs/Qwen4-program/versions.json) separates the current baseline from new experiments.

## Offline audit

Extract the research kit and run `python -I -B -S verify20.py` from its root in Python 3.11 or later. The verifier uses only the standard library. It checks stored evidence and recomputes counts. It does not regenerate model replies or repeat subjective reviews. The SHA256SUMS list covers every other archived file. The package receipt is adjacent to the ZIP in the full folder. A redacted AI reading copy will have different bytes. Use the original research kit for hash verification.

## Live repeats on the original PC

Use the operational project root and the existing local Python environment. These commands are for the working project with the pinned engine, Windows Desktop app, offline WASI evaluator, SciPy environment where applicable and earlier modules. The copied research folder and AI reading archive do not contain an installation.

A dry plan makes no model request.

```powershell
python -B -X utf8 work/qop20/candidate20.py placement-check --placement numbers
```

Adding `--live` reserves the desktop for a full run including the long archive and Desktop cases, unloads only an idle ordinary model and restores the service afterward. Use an unused run ID. All results go to a new directory in `outputs/Qwen4-program/experiments`. Do not use the initial-study scripts as a general launcher. They are preserved for provenance.

```powershell
python -B -X utf8 work/qop20/candidate20.py new-reference --placement numbers --live
python -B -X utf8 work/qop20/candidate20.py no-change --placement numbers --treatment noop --live
```

Placement names are numbers (fixed numerical), story (fixed narrative), adaptive (empty start, continuous), warm (numerical start, continuous), blankreset (empty start with restoration), and reset (numerical start with restoration). The supplied reader supports only the pinned Q8 block-39 overlays from the preceding study. A new architecture needs its own compatibility work. No automatic daily-model promotion is permitted by this experimental runner. The initial live baseline ran through its separate acquisition drivers. The follow-on launcher has an offline plan and comparison checks. A future real candidate still needs a full independent run.

The runner’s comparison file identifies improvements and regressions by case, checks first-input equality, and records a family bootstrap interval. The primary comparison for a new unreviewed run uses the mechanical score on both sides. Preserve unreviewed cases and human decisions independently. A change in system prompts may intentionally change input hashes. Explain it instead of claiming byte-identical model inputs.

## Practical interpretation

If a small change appears to help, isolate the first observation where behavior changed. Check whether the agent had the necessary evidence, whether a tool failed or a decision was actually private, and whether the proposed response was delivered correctly. Give each correction a counterexample. A test failure can reveal a new teaching need without authorizing reuse of that test as a training record. Draw new examples from a different source family.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The retained code uses the experimental placement observer and optional previous same-format overlay reader under the [original license](../../outputs/Qwen4-program/LICENSE.md).
