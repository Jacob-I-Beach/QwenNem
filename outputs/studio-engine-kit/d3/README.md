# D3 · Evidence and offline checks

[Read the full study](../../studio-d3.md) · [Inspect the attempts](index.html) · [D2 comparison](../d2/README.md)

From this directory in the repository, with a Python installation including SQLite, run

    python -I -B -S -X utf8 validate.py

The checks use standard-library modules, read the adjacent D2 record and do not load the model, access the web, install software or write into a user profile. The supplied results can be inspected directly in the offline HTML file. This repository includes measurement code and released synthetic data. The offline tests cannot independently reproduce CUDA computation or validate every prose judgment.

## What is counted

* **The original and frozen D2 models** are the exact pre- and post-update first-shard hashes from D2. The laboratory copies are temporary. The client program runs on the release inference executable under controlled settings.
* **The imitation control** takes one projected gradient step on the full assistant actions and answers of 16 teaching examples in ordinary order. Its check is teacher forced. It has no independent whole-job score.
* **Single and varied** learn the first action from the same 16 examples. One sees the ordinary format, the other also sees a second field order for each request. Varied has twice as many prompt presentations. Single and varied start from the original, with prior adapters disabled. The teacher labels do not depend on the student’s behavior on this evaluation.
* **Fresh work** covers 32 High attempts per full model, two questions per family, including 12 tool questions. All tasks and responses are synthetic research data. No hosted service or real customer record can influence a result. The sample is separate from the project's independent reserve.
* **Tool study** repeats six paired families at both effort levels and two orders. These 48 attempts per model include the 12 ordinary-order High tool questions in the first comparison. The Single model is evaluated only on these 48. Thus 3 × 68 + 48 gives 252 distinct attempts. Six restoration checks are separate.
* **Order 0123** places type, properties, required and additionalProperties in that order. **2301** places required and additionalProperties before type and properties. The second order is absent from training. A different order can also change token count. The description, property names, argument value requirements and reader behavior stay identical across each pair.
* **Tool decision** requires a single valid call with the correct argument when the fact is absent, and zero calls when the user supplied enough information or alone owns the choice. The task tests the cost of overchecking an explicit fixture. A redundant but harmless inquiry can cost this strict point even when its final answer earns full substantive credit. The test is not blanket advice against verifying claims.
* **Delivery** requires a supported central result, appropriate calls, compliance with explicit constraints, a normal stop and a response by 90 seconds. Reported elapsed times include overruns. A single clean code fence is accepted for SQL. The core grade also credits a query extracted from one code block surrounded by commentary if it passes every fixture. Exact-value tasks use their own literal checks. Output constraints and mistakes in volunteered claims are distinct from the underlying result.
* **Review** uses a stable key for each distinct task and final reply. Free-text grading omits model identifiers, clocks, effort and action logs. Visible wording can reveal the treatment. The same AI authored the exercises and reviewed the prose. This creates a risk of correlated judgment. No human votes are inferred.

## Evidence map

| Record | Check |
|---|---|
| [Task definition](cases.json), [first lock](pin.json), [training and code lock](d3-plan.json) | Synthetic inputs, lookup truth tables, held-out layout, definitions, conditions, scripts and time of freezing. |
| [Teaching inputs](course.json), [prefix checks](parity.json) | D2 lesson provenance, 16 tasks with two presentations, correct assistant boundaries and length of each serving request. Client requests use a hash that preserves key order. The CPU builds share tokenizer and template behavior. |
| [Update diagnostics](fit.json), [imitation](imitate-step.json), [single](single-step.json), [varied](varied-step.json) | Starting scores, fitting objectives, projected prediction, pre-export norms and factor file digests. The ridge equations are rechecked offline. |
| [Quantization](exports.json), [native scores](native.json), [run receipts](control.json), [training totals](learning.json) | Thirty matched matrices, adaptive Q8 export, native assistant-token scores, byte equality at zero and after removal. Repeated tokens are stored once. |
| [Training replay](nonlinear.json), [comparison](paths.json), [fresh input replay](transfer.json) | Follow the same fitted update before and after Q8 rounding through the reconstructed upper blocks. The additional measurements are diagnostic only. |
| [Responses](responses.json), [labels](labels.json), [database executions](checks-sql.json) | Raw final replies, observed operations, timing, material errors, exactness, SQL and role decisions. No private reasoning included. |
| [Totals](results.json), [paired analysis](comparisons.json) | Deadline scores, complete pairs, per-minute throughput, wins, regressions and family-level uncertainty. |
| [Before](before.json), [first serving pass](before-run.json), [second pass](after-run.json), [replay](restore.json), [after](after.json) | Installed and temporary file identities, synthetic comparisons and reconciliation with engine receipts. |
| [Research sources](source/), [digest list](checksums.json) | Native studies require the matching local research source, tokenizer, model artifacts, D1/D2 experiments and isolated launcher. These files are for inspection. One final blank line from export.py is restored in memory to verify the original pre-run digest. |

## Continuation and provenance

The original D2 candidate was tested in two segments. The [pause record](pause.json) contains hashes of all 37 completed replies at interruption. Their first 54 engine records matched exactly. One incomplete call from the interrupted job remains identified in the restoration ledger and is excluded from the experiment totals. [The continuation driver](source/resume.py) checked the model and all saved attempts and restarted with job 38 using a fresh cache. The 32-job primary comparison never crossed this boundary. To check sensitivity of secondary timing, decisions.json includes the paired difference after removing that question on both sides.

The training graph imports code from the earlier D1 experiment. Its own identically named Python module initially shadowed the D3 course module. A pre-fit identity check stopped the launch. The [entry point](source/fit_entry.py) preloads the D3 module before that path is added. The pinned fitting program and course bytes are unchanged. The [operational driver](source/continue_fit.py) handles the new entry point after the original and zero controls. As with D2, use validate.py to check these results offline.

[Decision details](decisions.json) distinguish a missing call from an incorrect call and from a successful call followed by a faulty answer. [Narrow diagnostics](diagnostics.json) record a retrospective one-name substitution on failed account queries and flags for missing replies, literal tool syntax and repeated text. Pattern flags do not affect scores.

The supplemental [training replay](source/transfer_diagnostic.py) and [fresh replay](source/novel_fit.py) use a reconstructed upper network. They compare the learned low-rank change with a dense replay of the decoded, rounded weight difference at identical activations from the lower blocks. The changes to recurrent projections are permuted back to their training orientation. Each matrix's requested norm, achieved norm and dot product are checked against the recorded export. The [fresh protocol](novel.py) uses the 24 Off first prompts only. No error-driven changes to the weights were made.

The uncertainty check resamples whole paired families 10,000 times with a fixed seed. For the action study, all eight presentations in each tool family stay together. A complementary exact sign-flip calculation assumes exchangeable model labels within families under the null. These exploratory summaries have no multiple-comparison adjustment. The fixed model order, repeated questions, small sample of domains and single-author rubric all limit inference.

Uses RustingStrata by Vasyl Trefilov. The earlier [ordered reader change](../d2/source/client-order.patch) is used under the [RustingStrata license](source/LICENSE.md). No endorsement is implied. Private launchers, credentials, application source, model files, learned factors, activation caches and user conversations are excluded.
