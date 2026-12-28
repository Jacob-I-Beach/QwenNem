# Inspect the RTX 4060 comparison

[Full report](../../studio-inkling.md) · [Compare the replies](index.html) · [Frozen task definitions](protocol.json) · [Published file identities](pins.json)

The viewer is a local HTML file with no remote dependencies. Open it in a browser to see the questions, answers, scored actions, and measured time. Use **Only Inkling disagreements** to compare the two Inkling variants, including cases where both got the answer but one used an unnecessary tool. Switch between **Core result** and **Complete within 90 s**. The area totals always include the whole selected area.

## Verify on CPU

From this folder, use Python 3.11 or newer with SQLite.

```sh
python -I -B -S -X utf8 validate.py
```

The offline check regenerates the protocol, tests six data fixtures per SQL task, checks the tool receipts, replays the grading and recomputes the summaries from the 72 recorded attempts. It uses no model, app, service or credentials. A passed replay establishes internal consistency. The underlying model runs were performed on one PC.

## What each record contains

- [Attempts](attempts.json) preserve all first attempts. Each model request carries its own token counts and timings from the local engine. The outer clock measures the whole task, including read-only calls and follow-up requests. It excludes model startup. No intermediate reasoning text is included.
- [Hardware](hardware.json) identifies the loaded engine, context and checkpoint. Startup includes readiness checks. Each device sample records total GPU memory in use in MiB, GPU utilization percent, temperature in °C and available system memory in MiB. The numbered samples follow those tasks. These are snapshots, not peaks.
- [Grades](grades.py) separates core accuracy, response form and tool use. The three required calls must fetch the exact bulletin once. Additional calls count against delivery even if a correct answer follows. The route score also checks abstention on every job without an expected call.
- [Reviews](reviews.json) stores the judgment of distinct replies that escaped literal checks. Keys hash the question identifier with the exact final text. They are AI judgments with some exposure to preliminary replies. No human preference labels were created.
- [Totals](totals.json) includes per-area and complete-run results. Clock, median, prefill and decode times are milliseconds. In the JSON, `reference` means the deployed Qwen checkpoint under the comparison settings, `stock` means the unmodified Inkling quantization, and `edited` means its matched abliterated variant. Exposure to the same task families precludes use as a future independent release test.

The alternative SQL check reads the first fenced query when the full answer cannot execute. It gives core credit only. A second suggested fragment cannot turn a failing first query into a success. The database uses an in-memory fixture, a restricted set of read-only operations and a statement budget. The hashed protocol was frozen before inference. This alternative SQL scoring rule was clarified after seeing that a valid main query was being rejected alongside a second code block. The primary delivery decision is unchanged.

## Reading the comparison

All three used the same 24 synthetic requests in the same order. The calculations, source changes and continuity prompts include related variants. The task count overstates independent breadth. Qwen used fixed expert placement. Both Inkling variants used their normal pooled path. Matching the requested effort level does not force different models to spend the same number of tokens. CPU downloads or builds coincided with parts of the runs. Count the timing differences as observations from this PC. This is a development screen for a local preview. No flagship model was included.

## Diagnostics and Studio integration

[Additional request summaries](diagnostics.json) describe four separate checks on each Inkling build. The first and fourth are a larger-limit labels retry and a repeat of the parcel SQL task. The second is a cached labels retry with a 96-token thinking budget. The third is a spelling retry with a 600-token thinking budget. Only completion metrics and delivery checks are retained in this supplement. The spelling limit on the edited model produced an incomplete handoff.

For the main study each engine receipt matched the requested local alias, input count, completion count and finish reason. The exported records drop engine authentication fields, machine paths, prompts from other applications, and personal chat data. The installed application tests used a separate profile and temporary synthetic data.
