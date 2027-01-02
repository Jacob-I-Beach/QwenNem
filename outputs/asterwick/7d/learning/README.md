# Can a worked example become a reusable procedure?

Teleonomic · Asterwick · Phase 7D · [Method fixed before the run](protocol.md) · [All results](results.json) · [Source and synthetic labels](validate.py)

**Six similar examples left all 64 candidate rules plausible. Six deliberately different examples narrowed them to two.** Both survivors passed review on a light display. Only one answered the eligible questions about a loom and a fountain. A hand-built calculator matched that procedure on all 18 transfer cases and cost less under the illustrative prices below. Use the existing calculator when it is available.

This is programming by example over a tiny finite set of rules. A deterministic search chooses a procedure from typed examples, without updating model weights. All evidence, preferences, labels, approvals and projects here are synthetic. No model, generated code, account, actual tool or user history is involved.

## Try it offline

From the repository root, use Python 3.11 or newer. The script uses the standard library and writes nothing. The first command rechecks the protocol fingerprint, labels, procedure selection, transfer, lifecycle and exact results file. The others expose two inputs and the full report.

```sh
python -I -B -S outputs/asterwick/7d/learning/validate.py
python -I -B -S outputs/asterwick/7d/learning/validate.py --case fountain/base
python -I -B -S outputs/asterwick/7d/learning/validate.py --case fountain/split
python -I -B -S outputs/asterwick/7d/learning/validate.py --report
```

The fountain's target is eight active jets. For four minutes exactly eight run, for one minute eleven run, then for seven minutes six run. The desired share of booked time at or above the target is **5/12**. Splitting the final seven-minute interval into two records changes no elapsed time. The first draft counts rows strictly above the target, so its answer changes from 1/3 to 1/4. The vetted portable rule returns 5/12 both times.

## What the search learned

A candidate chooses a weighting, a comparison and any subset of four applicability conditions. There are 2 × 2 × 16 possibilities. A fixed host check rejects gaps and overlaps for every rule. A matched input with a different question can also require deferral. For example, a request to count readings is a valid question for another operation. Here `defer` returns it to the caller.

| Supplied light display label | What it tests | Remaining candidates |
|---|---|---:|
| Equal durations above and below 10 → 1/2 | The first example alone cannot settle the method | 64 |
| Eight minutes high, two low → 4/5 | Weight by duration | 32 |
| Five minutes exactly at 10, five below → 1/2 | Include equality | 16 |
| Same uneven intervals, question about the readings → defer | Require a minutes question | 8 |
| Same tie, question asks strictly above → defer | Require the inclusive request | 4 |
| Same uneven intervals, only spot observations → defer | Require constant levels within the intervals | 2 |

The initial tie-break prefers fewer conditions, then counting rows and strict comparison. Its failure is evidence about that choice under ambiguity. A lucky tie-break could guess the right arithmetic. Five more balanced examples also leave 64 choices. The search sees no expected answers outside its supplied development labels.

A second light display tests five review cases. **Version 1** requires the original domain. **Version 2** has the same three semantic conditions but allows other domains. The preference for fewer conditions favors version 2. The evidence available at review cannot settle whether a domain change is safe.

## Where reuse fails

Each new domain supplies four eligible cases, three changes of meaning and two malformed interval schedules. The eight eligible cases include zero qualifying time, splitting a row and reversing presentation order. All variants of one project are related. These are two public transfer settings, with no claim of independent validation.

| Control or candidate | Correct numbers / 8 | Wrong numbers | Eligible cases missed | Unwanted uses / 10 | All cases correct / 18 |
|---|---:|---:|---:|---:|---:|
| Always defer | 0 | 0 | 8 | 0 | 10 |
| One example | 2 | 6 | 0 | 6 | 6 |
| Six balanced examples | 2 | 6 | 0 | 6 | 6 |
| Three arithmetic examples | 8 | 0 | 0 | 6 | 12 |
| Vetted version 1 | 0 | 0 | 8 | 0 | 10 |
| Vetted version 2 | 8 | 0 | 0 | 0 | 18 |
| Direct hand-built minute expansion | 8 | 0 | 0 | 0 | 18 |

A simple refusal policy earns ten correct outcomes without answering once. The numeric draft gets every eligible answer right but issues six unwanted numbers. The shared structural check accounts for four correct deferrals even in that draft. The distinction matters when reporting improvement.

Omitting the duration example caused five wrong numbers. Omitting the equality example caused six. Leaving out any one of the three scope contrasts let through exactly the two corresponding out-of-scope requests. The [result file](results.json) lists the individual failures. A second implementation expands each interval minute by minute to check all 34 authored labels, including the five redundant controls. It shares the task definition and author with the search.

## From draft to retirement

The simulated host admits only an approved finite rule that agrees with every development and review label. The descriptor carries its owner, version, supported schema, expiry and references to the eleven source labels by name, revision and content fingerprint. The procedure contains no filenames, project targets, user preferences or executable text. The trusted evaluator supplies the arithmetic and checks for exact coverage.

- **Evidence and project state.** A changed label, revision or missing source invalidates use and rollback. A project record belongs to a particular owner and revision. On the loom, raising the project target from 40 to 44 changes the verified fraction from 1/2 to 0. A superseded pointer is refused.
- **Preferences.** A synthetic user's percent setting changes 1/2 to 50% for display. The stored result remains 1/2. Deleting the preference restores the default. Another owner's preference has no effect.
- **Release and rollback.** Separate probes reject an unsupported descriptor, another owner, an unknown version, an incompatible schema and the first expired day. Revoking version 2 disables it. Explicit rollback to a current version 1 recovers the light calculation and declines the loom. A revoked revision cannot be reactivated. Rollback does not restore deleted project records.

The [27 lifecycle checks](results.json) operate on in-memory objects and simulated days. The host's review gates and content fingerprints assume trusted fixture code. They provide no durable authorization, real identity check or guarantee about deletion from external stores.

## What would repay the work?

Prices are assumptions for sensitivity analysis. Each of six targeted labels, five review labels and two simulated approvals costs eight effort units, totaling **104** to prepare both versions. Screening costs one per request. Checking a reused result costs two. Deferrals incur the full fresh solution cost after screening. The comparison charges the same screening and checking to an existing direct tool with zero new setup. No actual labor or runtime was measured.

| Assumed fresh cost | Re-solve all 18 | Procedure including setup | Existing direct tool | First strictly cheaper reuse |
|---|---:|---:|---:|---|
| 8 | 144 | 218 | 114 | 21 all-eligible requests or four complete panels for the procedure |
| 3 | 54 | 168 | 64 | No saving at these prices |

For *N* requests and *K* successfully reused answers, the procedure saves `(fresh − 2) × K − N − 104` units. The observed mix has eight eligible answers per 18 requests. At eight units fresh, it saves 30 per panel before setup. Four panels save 16 after setup, assuming the procedure stays valid. The cheaper existing tool removes the economic case for creating this procedure under equal running costs. Engineering, re-review, stale inputs and repair are additional costs. An incorrect effect would disqualify a procedure regardless of the arithmetic.

## One hypothesis worth carrying forward

Directed examples can reduce ambiguity in programming by example. [Mayer et al., UIST 2015](https://www.microsoft.com/en-us/research/publication/user-interaction-models-for-disambiguation-in-programming-by-example/) studied user interaction for resolving it. A separate [study of skill transfer](https://arxiv.org/html/2609.39148v1) found that only five of 21 improving method–benchmark pairs carried their full training gain to held-out tasks. Neither study evaluated this fixture.

**Prediction for a new test.** At equal labeling effort, once the arithmetic is correct, pairing a harmless change of representation with a near-identical change of meaning should prevent more unwanted uses than another ordinary success. Freeze new source families before generating variants. On a clean start, compare those pairs with ordinary examples, history alone and a hand-built tool. Reject the prediction if unwanted uses fail to fall, eligible answers are lost or the extra review cost erases the gain.

The present search is deliberately limited. The correct operations and semantic fields were supplied up front. It cannot discover arbitrary formulas, read a natural-language instruction, notice false metadata or learn from an unreviewed conversation. Keep these public cases outside any independent exam.
