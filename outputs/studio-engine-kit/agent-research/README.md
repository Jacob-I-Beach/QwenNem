# Studio research guide · evidence and methods

[Open the guide](index.html) · [Agent report](../../studio-agent-research.md) · [Model switching](../../studio-model-switching.md) · [Sources in text](sources.md) · [Experiment queue](experiments.md) · [First comparison](protocol.md)

Use the HTML file offline. The source links load external pages only when followed. The included score explorer recalculates grading policies on the same recorded answers. It cannot estimate how a live assistant would change its behavior in response to a different policy.

## What was inspected

* The source catalog contains 53 file-level references across 50 public GitHub repositories, 15 first-party guides and 24 versioned research papers. The count excludes extra links inside the narrative and the model shortlist. The team, organization and product names belong to the respective projects. No endorsement is implied.
* The source inventory is a targeted review, not a systematic literature meta-analysis. I selected sources for a concrete mechanism relevant to a local general assistant. Reviews range from source-code sections and documentation to abstracts and selected paper sections. No attempt was made to independently run all these repositories or reproduce the published studies. Research manuscripts can be revised or superseded.
* Each record in [sources.json](sources.json) contains an original synthesis, a proposed Studio check and a caveat. A repository entry includes its path, reported file blob ID and retrieved lines. The annotated subsection is a reading pointer. Links to default branches can drift. File blob IDs identify content, not an entire pinned checkout. Recheck versions, dependencies, licensing and compatibility before reusing implementations.
* The first-party model cards and [artifact metadata](artifacts.json) describe upstream capabilities and candidate files. The latter includes expected whole-file digests and byte counts captured from public Hugging Face metadata. These fields do not certify local installation. No new model was activated in this research round. The [models data](models.json) includes the public configuration values used to estimate the FP16 KV payload.
* The static Studio review compared selected files in the Windows application and source tree, including launch and model checks, tool prompts, the scope hook, evidence handling and the computer-use host. The code in the private client and all original personal sessions remain outside this public evidence package.

## Recompute results

Run the following from this directory in the research checkout with Python 3.11 or later.

    python -I -S -B validate.py

The validator uses the adjacent public D0 and D3 data. No external services, graphics driver, model weights or extra Python packages are needed. [replay.py](replay.py) regenerates the recorded pair comparisons, grading grid, tool slices and per-project counts. [analysis.json](analysis.json) holds the results and source digests. The verifier checks the embedded HTML dataset, source metadata, experiment references, model size arithmetic and original scoring rule.

D0 covers 112 saved attempts. Its full-packet and Studio conditions have 32 matched task IDs. All four conditions intersect on 24 tasks. The direct answer and the Studio deliverable can differ in required work. D3 covers 252 scored attempts. The primary 96 compare three models on the same 32 questions. The 192 tool presentations include 36 of those attempts. They are twelve questions in six project families repeated at two effort levels and two schema orders per model. Counts must not be added as independent data.

The score grid combines seven deadlines with two independent strictness choices. A full pass requires the supplied grade, a normal finish and the selected deadline. If unnecessary reads are allowed, an essential record must still have been retrieved. Ignoring form still requires factual support. “Core” in the report is a separate, more permissive D3 grade. The hindsight ceiling is the number of task IDs with at least one passing saved reply under that rule. It assumes a perfect selector and ignores the cost of getting the alternatives. No score becomes an observed runtime improvement.

## Limits and status

Read the [proposed pilot](protocol.md) before preparing fresh tasks. This round introduced no new runtime measurements, model ranking, teacher votes or app deployment. The experiment IDs 01–14 are local to this guide. Standing roadmap numbers remain stable. The project and all tests can proceed independently of model downloads.
