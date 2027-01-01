# Asterwick · Evidence and return memory

[Open the interactive study](index.html) · [Report](../../asterwick-7b2.md) · [Technical notes](protocol.md) · [Initial plan](plan.md)

This directory contains synthetic questions, recorded responses, request builders, local decision checks and a small illustration of the memory technique. It is a research kit. No credentials, weights, executable app, private user material or internet connection are required. The offline viewer embeds the records and can run directly from a local folder.

## Reproduce the checks

From this directory with Python 3.10 or newer, run `python -I -B -S -X utf8 validate.py`. This reconstructs inputs, checks fingerprints, recalculates outcomes, tests the byte-sharing illustration and verifies selected properties of recorded application runs. Individual script checks are available with `python -B analysis.py` and `python -B continuation.py`. With Node 20 or newer, `node probe.mjs` regenerates the 24 primary observation messages from the included pure renderer. It also checks several negative controls. No dependency installation is needed.

The renderer receives a tool name, returned data, arguments and an error indicator. It never executes a request. It does not authenticate data from arbitrary clients. The deployed adapter separately checks the live invocation, operating mode, identifiers, declared tool name, typed result and original provider request. The complete vocabulary used by the study is broader than the cues selected by the app.

## Inspect the evidence

| Question | Files |
|---|---|
| Does the extra label help? | [24 decisions](panel.json), [notes](states.json), [request builder](decision.py), [other model settings](portability.py), [all replies](choices.json), [leading-choice check](analysis.py) |
| What if the cutoff is too short? | [Wider request builder](budget.py) and [eight attempts](wide.json) |
| Can the model tell a required condition from permission? | [18 new records](conditions.json), [trial](requirements.py), [replies](logic.json), [12 natural requests](open.json), [builder](natural.py), [unrestricted wording](natural_results.json), [review](review.json) |
| Does it select an actual operation? | [Eight action states](actions.json), [messages](action_notes.json), [in-memory simulator](action_task.py), [calls](moves.json), [exact text setup](literal.py), [observations](literal_notes.json), [follow-up decisions](witness.json) |
| Did the right content reach the client? | [Adapter suite totals](wire.json), [isolated native summaries](app.json), [display and file checks](delivery.json) |
| How does a continuation survive an amendment? | [Workload generator](archive_case.py), [measurements](history.json), [machine samples](resources.json), [portable byte example](continuation.py) |

The primary grade uses a normal stop and only the required answer, allowing simple terminal punctuation or bold emphasis. Literal scoring preserves those differences. The first-choice sensitivity analysis counts an explicit leading selection even if additional text follows. The natural response label is an AI judgment of the position expressed, with condition names hidden until the labels were assigned. None of these is a human preference vote.

The action simulator grades a single step. It requires the registered name and arguments. A stop means a nonempty visible answer and no action proposal. It cannot establish the whole job succeeded. The more precise file test was motivated by an observed redundant write. It includes two prior items and four more examples across two new settings. The broader rule study and ordinary questions have their own families. All are now exposed development cases.

The Windows app tests used a local service, isolated profiles and scripted public-source results. Native tasks used actual model responses and disposable file effects. Their times include human-interface waits. The CPU adapter tests, model-only comparisons, real app and memory timings measure different things. Do not aggregate them into a single intelligence score. Rerunning model inference requires a separate compatible runtime and model. The Python continuation example illustrates the information required for exact sharing and makes no prediction about hardware performance.

Uses RustingStrata by Vasyl Trefilov.
