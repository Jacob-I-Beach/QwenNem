# Interrupted inference on a local model

How much does a second request cost the project you were already working on? This folder contains a one-file benchmark, a report viewer and measured evidence from an 8 GB RTX 4060.

[Explore the results](index.html) · [Read the methods](methods.md) · [Study and deployment decision](../../studio-runtime-phase6.md)

## Run it in a minute without a model

Download [interrupt.py](interrupt.py). Python 3.10 or later is enough. The default command exercises the fixture generator, interruption order, correct and incorrect answers, and refusal to compare mismatched histories. It makes no network requests.

```sh
python -I -B -S interrupt.py
```

## Measure your own setup

Use a local text server that accepts OpenAI-style chat completions on 127.0.0.1. Confirm that your server runs the model locally. Substitute the correct port and local model ID. The client connects directly to loopback and has no external fallback. If your local service requires authentication, supply its token via the environment variable `LOCAL_BENCH_KEY`. Do not include that value in public results.

```sh
python interrupt.py --port 8080 --model YOUR_MODEL --mode return --out before.json
```

Restart the local worker in the configuration you want to compare. Retain the same model, context, seed and output allowance. Use a different result file.

```sh
python interrupt.py --port 8080 --model YOUR_MODEL --mode return --out after.json
python interrupt.py --compare before.json after.json
```

The ordinary run asks three foreground questions on an invented register. In `return` mode two unrelated requests intervene, so the server receives five requests in total. The script includes each **actual** previous reply in subsequent foreground requests. It measures the cost of carrying on, including the effect of an early error. Keep the server free of other work during the timed test.

- `--mode plain` gives the uninterrupted reference. Compare configurations using the same mode. Look at follow-up latency separately when comparing plain to interrupted.
- `--mode edit` changes an early signed instruction before the first return. A stale answer is a failure. An implementation may legitimately reuse an unchanged portion of a prefix.
- `--rows 1280 --seed 97131` selects the long workload. Check your context allowance before increasing size. Token counts are model-specific.
- `--studio-fixture --declarations 12` adds inert example tools, a fixed sampling seed and a request for reasoning effort none. Use this only with compatible servers. The script never executes a model proposal. A second condition uses ten declarations.
- A missing cache counter means **unknown**. Timing by itself cannot prove a restore. The viewer can compare two local reports without uploading them. The command line checks the mode, declared settings, input hashes and exact answers before reporting a percentage.

The register, scoring rule and request protocol are portable. Studio’s private worker uses a separate trusted task binding. Running this client against an ordinary server cannot activate that mechanism. The client does not modify an inference engine. A server with different prompt serialization, agent overhead or hardware is its own control.

## What to report

Describe GPU, driver, operating system, RAM, model, quantization, context window, server revision, cache policy, warm-up and run order. Compare at least two fresh seeds in opposite orders. Report individual results, unsuccessful runs, actual cache counts and missing measurements. Keep the same device, model and request budget across conditions before attributing a difference to caching. If an answer format differs, inspect its meaning separately. Do not suppress the exact grade.

The script retains hashes and counts instead of model response text. Inspect your model label for local paths or account details before sharing. Keep prompts, server logs and tokens private. A useful outside result is a smaller benefit or a failure under conditions where the proposed mechanism predicts a win.

## Recheck the published measurements

Run `python -I -B -S validate.py` in a checkout of this directory. It checks the included evidence without loading a model. [Runtime](runtime.json) · [Worker checks](guard.json) · [Permission review](review.json) · [Public discovery](discovery.json) · [Studio turns](app.json).

These are engineering results from individual workloads. They are separate from model-weight evaluation, unseen release testing and human preference data. No inference binaries, private messages, raw classifier prompts, public page bodies or paid services are included.

## Independent replication card

If you repeat this on another setup, record one row per run. Put the first request and the two returns on separate clocks. Keep wrong answers, including the wrong value after an edit.

| Field | What to write down |
|---|---|
| System | OS, GPU and VRAM, memory, driver, server revision and flags, model identity, quantization and context |
| Condition | Fresh or warm process, active cache features, prompt template, mode, seed, rows, order and concurrent work |
| Identity | Whether the requests, model revision and prior replies match between conditions |
| Task | Exact count, any stale answer after editing, any missing completion and the outcome on a read with no interruption |
| Cost | First request time, sum of return times, total time, measured cache counts if available, peak device use and lowest free host memory |
| Interpretation | What else changed, what would reverse the conclusion, whether you would keep the change |

The most informative comparison keeps the same engine and switches one feature. Reverse the order on a fresh seed. A second useful check changes the number of declarations while holding the project constant. A third puts an early edit between the first request and the return. Do not combine these into one headline average.

An independent developer can start with a single observation. If a configuration is faster only on the first return, check whether the server renews the saved state before the second interruption. If cache counts are absent, retain that uncertainty. A faster result with the wrong amendment points to a correctness failure. If both paths are already fast, that is evidence the tested workload may need no new caching policy.
