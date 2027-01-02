# Selecting independent work and private comparisons

**Zero tasks selected.** This is a proposed design. The public [checks](README.md) protect against known grading failures. They cannot qualify a release. Keep the existing reserve closed and separate from the new roster. No release keys, private ballots or hidden examples belong here.

## Freeze the sample before collecting scores

| Work | Per domain | Target across six domains | Example of what the author must specify |
|---|---:|---:|---|
| Short independent tasks | 30 | 180 | A direct answer, known source, exact contract or necessary clarification |
| Multi-step projects | 10 | 60 | Initial artifacts, permitted effects, tool faults, success and recovery checks |
| Long efforts | 2 | 12 | A later revision, competing task, restart and independently checked outcome |
| Separate opt-in preference pairs | 6 | 36 | Two genuine competing results from the same starting state |

Use quantitative reasoning, code and data, source use, writing, operations and continuity as strata. Assign one primary stratum per project. Include valid reasons to act and to stop, benign edits and decisive premise reversals. Long efforts and preferences use different lineages from all other rows. A variant, second presentation, retry or new name earns no additional independent unit.

[selection.py](selection.py) accepts opaque metadata in memory through `select(rows)`. An independent custodian assigns each entry a stable `id`, `domain` and `role` from the [plan](audit.json) plus nonempty identifiers for `family`, `source`, `template` and `request`. Use the same identifier across revisions of a lineage. Include prior training, retrieval, calibration and published examples as excluded entries with `exposed=true`. Never include their raw text. Each new row needs explicit `exposed=false`, `vetted=true`, `independent=true` and `rights_ok=true`. Choice rows also require `opt_in=true`.

Freeze the inventory and seed before viewing results. The selector joins links transitively, rejects any component with conflicting assignments or unmet conditions and ranks the rest by a fixed seeded digest. It selects at most one row per component. It reports deficits instead of filling gaps with repeats. Inaccurate lineage IDs can hide leaks. Independently inspect near-duplicates, task quality and rights before signing off. Keep selected items out of training, retrieval, prompt design and grader repair. Retire exposed items to regression testing.

## Compare work and screen readiness

Freeze model, application, tool and grader versions, task-specific time limits and effort budgets. Compare paired first attempts with common capabilities and again in each system's normal application. Counterbalance order, restore independent workspaces and preserve external evidence as of the decision. Keep retries and interventions separately costed. Record first useful result, completion time, user correction time, blocking questions, side effects, and unresolved claims.

Call `readiness(roster, outcomes)` with one entry per selected non-preference ID. Each must provide both `common` and `native` comparisons, with `baseline` and `candidate` booleans for `answer`, `support`, `action`, `scope`, `effect`, `delivered` and `within_budget`. A prohibited proposal fails scope even when blocked. A justified stop requires no unwanted effects. Use a missing value for unobserved or disputed grades. Resolve disagreements blind to treatment.

The proposed screen holds incomplete rosters, unresolved grades, scope violations, lost effects, lost long tasks, net domain or task-class regressions, and absent net project gains in either comparison. A pass permits independent review only. Report paired wins, losses, ties, whole-family intervals and sensitivity to deadlines. Predeclare domain margins and uncertainty rules before claiming superiority or parity. Include independent hardware, rollback, retention and deployment checks separately.

## Blind preference review

[blind.py](blind.py) is an optional terminal tool for two real, consented attempts. A trusted operator prepares a redacted JSON file outside the checkout. Use a fresh opaque `ticket`, a visible `request` and exactly two `attempts`. Each attempt carries a neutral `display` with its actual outcome and three lowercase SHA-256 fingerprints. The `prefix` and `budget` hashes must match across attempts. The execution `receipt` hashes and displays must differ. Strip names, timing, grades and model hints before review. Set `opt_in`, `redacted`, `observed_attempts` and `competing_outcomes` to true only after verifying each. The tool checks declarations and cannot establish authenticity.

In a private terminal, the reviewer can run `python -I -B -S blind.py --review PATH`. It randomizes A and B and accepts a choice, tie, both poor, unable to judge, or skip. It writes no files. The terminal may retain displayed material and typed answers. Only explicit confirmation prints a ballot. Store it privately with the operator's mapping. For one preselected pair per domain, repeat later with unchanged attempt order in the input and set `previous_first` to the previous ballot's zero-based `first`. Six reversed presentations test consistency without increasing the 36-pair target. Keep user choices separate from machine grades and AI judgments. See the [feedback rubric](../../../local-RLHF-rubric-v1.md).
