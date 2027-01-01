# Measure how long a local assistant takes to resume

[Open the offline report](index.html) · [Protocol and startup amendment](protocol.md) · [Exact settings](plan.json) · [Run records](runs.json) · [7C findings](../../asterwick-7c.md)

A question after a long document can feel instant. Ask a second question in another chat, return to the document, and the same follow-up may take seconds or minutes. This kit measures the extra delay and checks that a newer document really changes the answers.

## Try the offline checks

From the repository root, with Python 3.11 or newer, run the following. No packages, model, network or GPU are needed.

```sh
python -I -B -S scripts/recovery.py
python -I -B -S outputs/asterwick/7c/validate.py
```

Open `index.html` locally. Choose a project and configuration. The bars show the same two follow-ups with and without two interleaved questions. Expand the detail to see the individual answers and the reported cached positions. The table separates the initial read, revision, side questions and server startup.

## Measure a server you already use

The [single-file runner](../../../scripts/recovery.py) sends only generated text to a local OpenAI-compatible chat completions endpoint on IPv4 loopback. It never launches, unloads or restarts a server. Use a test instance you control with one model already selected. A local proxy may forward requests to a hosted service, so check your endpoint before running. Use the optional `LOCAL_BENCH_KEY` environment variable for an authenticated local server. Keep it out of command arguments and reports.

1. Start a fresh server. Use the same model, system settings and empty cache for each arm. If your server restores disk state, select a new test profile for each. Leave personal caches alone.
2. Replace `8080` and `local-model` below with your local port and served name. Use a context of at least 16K for the small default and check your server's actual tokenizer. Reduce `--rows` on both arms if necessary.

```sh
python -I -B -S scripts/recovery.py --port 8080 --model local-model --arm plain --out plain.json
```

3. Restart the **test** server with the same settings and a clean profile. Run the second arm.

```sh
python -I -B -S scripts/recovery.py --port 8080 --model local-model --arm interrupted --out interrupted.json
```

4. Compare the two files. These last steps run offline. The optional interactive report needs the checkout including the template under `outputs`.

```sh
python -I -B -S scripts/recovery.py --compare plain.json interrupted.json
python -I -B -S scripts/recovery_report.py plain.json interrupted.json --out my-return-test.html
```

Open `my-return-test.html` in your browser. New results never overwrite existing files. Repeat with fresh names in the opposite order. To inspect a single arm after a mismatch, use `python -I -B -S scripts/recovery.py --inspect plain.json`.

For our first workload add `--family festival --seed 75327 --rows 680` to both live commands. The second uses `--family exhibit --seed 89341 --rows 1460`. Both used `--max-tokens 128`. The generic profile sends no reasoning flags. The local Qwen profiles `--profile strata` and `--profile llama` request no extended reasoning using different provider fields. Choose only a profile your server supports. If a model needs more generation space, rerun both arms with the same larger allowance. Preserve the incomplete results.

## Interpret the numbers

- **Extra return time** equals the sum of two interrupted follow-up times minus the sum of the uninterrupted follow-up times. A negative value means the interrupted pair was faster on that run. Repeat small differences. Total time includes the side questions and source reads.
- An opening and follow-up use the actual response text. A new source replaces two decisive fields near the beginning. Reusing an obsolete answer fails, even if the server reports a cache hit.
- Request fingerprints cover the canonical JSON supplied by this client. The server's own template or tokenized prompt can differ. The comparison requires identical model names, matched inputs and normally completed, exact answers. Differences in generated whitespace can alter the next request. A changed history stops the comparison. A wrong answer with matched histories suppresses the timing conclusion. These strict requirements suit this small diagnostic. They do not measure general reasoning.
- A blank counter means unavailable. Servers can define cached tokens differently or report no cache usage. The primary metric uses the client clock. Local files retain the requested and served model labels, counts, response fingerprints and short code-shaped replies. Review these fields before sharing. An incomplete file or changed receipt is a reason to rerun.
- A terminal error can leave a partial server-side attempt. Record it separately and use a fresh test process. The measurement cannot attribute a difference to a specific implementation on its own. Compare changes one at a time, watch peak memory and check user-visible work independently.

## Reproduce the longer activation check

Use `--family exhibit --rows 2080 --seed 81350 --arm interrupted --max-tokens 128` and an adequate context. The separate 7B.2 build used in this test is an experimental RustingStrata fork. The standard client can reproduce the request stream on a different implementation. Reproducing that worker involves separate code and build requirements. No inference binary or GPU kernel is bundled here.

For the same document, a follow-up appends the model's actual response. The amendment replaces both controlling fields near the start. Record startup, peak device and host use if measured, and how often an eligible checkpoint was actually saved and restored. A large configured window alone does not trigger this feature.

## Measure resource pressure on Windows

[The optional observer](../../../scripts/observe_capacity.py) logs total Windows memory commitment, its limit, available physical RAM and free space on the system drive. Start it in another terminal before loading a server. It cannot launch or stop a model. With no options, it prints one sample. The following collects one sample per second for three minutes. Press Ctrl+C to finish early.

```sh
python -I -B -S scripts/observe_capacity.py --seconds 180 --out startup-local.json
```

The observer does not query drives outside the Windows system drive, record process names, collect prompts or change the paging file. The observations include every active application. A single free-RAM or VRAM reading can miss pressure while a server reserves host memory. Windows traces are optional and separate from the portable inference test.

## Optional decision test with scratch files

The [handoff pilot](handoff.md) is separate from the latency comparison. It uses one synthetic tool with six allowed decisions. The system creates temporary directories, stages a lost acknowledgment or changed permission and verifies the result directly on disk. Only an authorized, unused, exact-value operation can create a new file inside the disposable directory. There is no model-selected destination or command execution. The offline check also rejects a simulated assistant that only claims success in text.

```sh
python -I -B -S outputs/asterwick/7c/run_handoff.py
```

To collect new results, use a loopback server with structured tool support. The following is optional. It sends 60 cases across three surface settings, with at most one follow-up per case. Some initial requests are identical on purpose. Allow enough time for up to 120 requests. Use the same model name, profile, seed support and effort on each comparison, and select a new result filename each time.

```sh
python -I -B -S outputs/asterwick/7c/run_handoff.py --port 8080 --model local-model --out handoff-local.json
```

For the published format use `--profile strata` with the served model alias `qwen4-local`. The second process used `--reverse`. The generic profile omits implementation-specific reasoning and seed controls. The ordinary screen allows 192 tokens per decision. Add `--max-tokens 768` to test a wider allowance for a full new run. The smaller [diagnostic replay](limit-plan.md) used selected matched cases only. The live runner saves recognized actions, short code fields, model label and timing statistics. Review before sharing. This test evaluates decision sequences and temporary file effects. No real account approvals, production application, raw transcripts or model files are included.

For the targeted [read-back diagnostic](readback.md), run `python -I -B -S outputs/asterwick/7c/readback.py` to check the 24 synthetic observations. The main verifier also replays all recorded operations against disposable files, including the wider-budget subset. The post-inspection diagnostic does not authorize a production write.

## Inspect the host decision separately

[This small reference](reconcile.py) asks whether an interrupted create-if-absent proposal is ready for a live gateway, needs inspection, requires a fresh decision or should stop. It reads a host-resolved task, current approval and observation. It never issues a tool call. Its reply cannot authorize a write. The owner still has to verify the version, grant consumption and exclusive creation at dispatch. A matching file establishes its contents, not who created it.

```sh
python -I -B -S outputs/asterwick/7c/test_reconcile.py
```

The tests include stale observations, a changed destination, wrong owner, expired decisions and a one-byte difference. The reference was built after observing pilot failures. Its inputs already include facts that a production host must establish. It is an implementation example and a positive control for the fixture, with no new generalization score.

The original [plan](plan.json) named the first prototype. The [identity correction](correction.json) pins the revised binary before its runs. The [handoff input lock](handoff-plan.json) preserves the initial proposal and prompt order. The second handoff worker actually used the revised executable in the correction, checked against the earlier 7B.2 release.

## What to include in an independent reproduction

Use the [short reproduction form](../../../docs/reproduction.md). Include the system, server build, model and quantization, memory allowance, input size, actual output allowance, order, repetitions, elapsed times, wrong answers and unsupported options. A failure to reproduce is useful. Avoid uploading user files or server logs.

[Attribution and scope](https://github.com/Jacob-I-Beach/QwenNem/blob/main/NOTICE.md) · Uses RustingStrata by Vasyl Trefilov.
