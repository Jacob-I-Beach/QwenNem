# Asterwick · Answer scope and evidence checks

This offline study contains synthetic prompts, response text and measurements. Open [the comparison](index.html) locally to switch questions and see the weaker attempts. The [report](../../asterwick-7b1.md) explains the decisions. No real chat, user feedback, credentials, model download, or network connection is required.

## Regrade the study

Run `python -I -B -S -X utf8 validate.py` with Python 3.10 or newer. This verifies the prompt groups, replays the final English constraint rule, reconstructs the direct requests, checks their hashes and output scores, and verifies consistency of the recorded UI and engine outcomes. It reads only the study directory. The synthetic .example addresses never need to resolve.

The [constraint rule](format_rule.py) exposes `exact_output(text)`. It returns a hint about explicit formatting intent. It cannot verify answer correctness, interpret every language or guarantee that a model will comply. It has no tool or permission authority. Use it alongside the [72 authored prompts](classification.json). Try additional cases before relying on it.

## Three distinct kinds of trial

1. **Instruction recognition.** An independent AI author produced 12 contrast pairs per group. Each group contains 12 exact and 12 ordinary requests. The first group was used to develop the rule. The revision tested on the second group was locked before its errors were inspected. A further independent group was scored after correcting the four earlier misses. The later replay has seen all three groups. Each item keeps the original, first-attempt and exposed-replay classifications. The hashes identify the private candidate modules and original fixture bytes. Only the final standalone rule is included here.
2. **Application behavior.** [Hook checks](checks.json) summarize a separate synthetic suite. It has 75 reviews and five other cases. The [interface trace](render.json) records controlled responses to five questions in each of three app copies. A provider fixture forced a missing link, an unsupported quotation, an unopened URL, a supported answer, and one value. The interface, message handling, tool dispatch, Stop hooks, persistence and reload were real. We count distinct answer generations at the provider and notes in the rendered chat separately. The first case was reloaded in each run. This fixture tests delivery only.
3. **Local model behavior.** The [native totals](native.json) are isolated app runs with the installed Qwen family at High. Requested sources were served from an in-memory synthetic fixture. The fixture exposed one catalog page, with other operations reported as unavailable. The engine was real, and the model selected its own operations. These cases cannot establish real provider coverage. The [separate direct trials](outputs.json) used only a small prompt and a fixed observation, without the app, tool executor, postprocessing, source notes, or a new model fit.

## Reconstruct the direct comparison

The [prompt builder](matched.py) supplies `tasks()`, `order()`, `packet(task, arm)` and `metrics()`. The [six records](pairs.json) have a short task and an analysis task each. The first two arms use [original and candidate directions](hints.json). The [follow-up directions](followup.json) were applied to the same cases in a second worker. The validator contains the exact reconstruction for those requests. The run logs include the order, source check, elapsed milliseconds, input, cache, generation counts, answer words, stop type, and the SHA-256 digest of the request serialized in insertion order. Each arm in a run shared one worker with the others. Offload and cache state can affect paired results.

Each raw request uses the same Qwen model identifier, temperature zero, seed 370, High reasoning and 2,304 output tokens including any internal generation. A fixed message simulates a previous source read. There is no registered action. Proposing a new tool in text gains no credit. The first study counterbalances which build sees each question first. The follow-up uses the six analysis prompts on both interventions, and the six short prompts with a minimal instruction. These are 42 attempts on 12 questions spanning six related situations. They are exposed development cases.

The strict score ignores case and surrounding whitespace. The alternative short score also accepts a terminal period. The URL grade is a literal match with the supplied address. A normal stop requires ordinary nonempty prose or a requested field, with a separate check for an attempted tool written as text. These are engineering checks. They do not judge whether a factual claim follows from the record. An unreported event, a proposed rule and an earlier opening time are especially useful counterexamples.

## Limits

The software checks run from the exported data. Regenerating the outputs needs a compatible local model and runtime. The private Windows application, environment configuration, hardware and original transcript store are outside the kit. A successful offline check does not constitute an independent replication. The results provide no measure of user preference or flagship parity.

Uses RustingStrata by Vasyl Trefilov.
