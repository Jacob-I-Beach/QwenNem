# Contributing to Asterwick research

Use a branch for changes. Preserve completed studies, especially their checksum lists and recorded decisions.

## Adding an experiment

Record the question, comparison condition, exact model and app revision, placement, budget, source provenance, scoring rule and decision criterion before collecting results. Keep prompts and hidden grading material separate. Group related tasks before splitting them between development and evaluation.

Include the attempted work and failures, time spent, costs, user interventions and actual file effects. Identify any post hoc controls. A good reply to an exposed case is useful development evidence. Replication needs a new family.

## Before pushing

- Stage named research files. Review the staged diff and check the destination repository.
- Exclude accounts, keys, private prompts, raw user logs, feedback exports, attachments, reserved tasks, local executables and model files. The ignore file supplements a manual review.
- Add new reports to [the study map](docs/studies.md) and the [offline catalog](OPEN.html). Update the study count check when creating an additional area.
- Run `python -I -B -S scripts/verify.py` from the repository root. Test new checks from a clean clone.

Uses RustingStrata by Vasyl Trefilov.
