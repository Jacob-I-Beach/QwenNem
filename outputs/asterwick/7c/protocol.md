# 7C · Measuring the cost of an interruption

Protocol fixed before the first live request on January 1, 2027. This is a development comparison. No private conversations, external model, live account, training, model download or rental.

**Question.** When a local model returns to an existing conversation after handling a second request, does a different server configuration save measurable time while preserving answers to both an original and an amended record?

We use the same two edited SC117 IQ4_XS shards and vision projector on one Windows PC, with an RTX 4060 8 GB and 32 GB of RAM. This is a serving comparison at a configured capacity of 135,168 positions. Neither input is a 128K document. Three configurations share a 4,096 MiB parked allowance, Q8 cache, eight CPU threads, temperature zero and 128 output positions per request. Each arm starts a separate process with a fresh session directory. Readiness is reported separately. File-system page caching may persist.

| Label | Configuration |
|---|---|
| Daily | Copy matching the installed Asterwick RustingStrata executable, 4,096 input rows, two draft positions and the ordinary parked-state policy |
| Tail | The existing 7B.2 experimental build with overlapping checkpoints suppressed and exact tails retained when eligible, same row and draft settings as Daily |
| Unsloth | Previously installed llama.cpp beta bundle b13171-mix-ed41b12, one slot, automatic fitting, 2,048 input rows, no draft flag |

These are complete configurations. Different chat templates, kernels, chunk sizes, profile-specific thinking switches, offload and draft settings prevent attributing a difference to a single mechanism. The two RustingStrata profiles request effort none. The beta uses off. Both ask the template to disable thinking. The diagnostic works through a local OpenAI-compatible endpoint, with no app tools available. Trials use one server at a time. The idle shell may remain open. An active competing model or game stops the trial.

## Fixed comparison

[Input and binary pins](plan.json) · [Runner](../../../scripts/recovery.py)

- Festival, seed 75327 and 680 rows. Run Daily, Unsloth, Tail. Alternate plain-first, interrupted-first, plain-first.
- Exhibit, seed 89341 and 1,460 rows. Run Tail, Unsloth, Daily. Alternate interrupted-first, plain-first, interrupted-first.
- For an original and a revised project, the assistant answers the opening question and a follow-up. The interrupted arm inserts one unrelated call before each follow-up. Both opening requests in an arm have a newly supplied source. The second changes both answers near the beginning. An obsolete distractor remains. Each follow-up carries the actual preceding answer for that version. Answers from the side questions never enter the project.
- Primary time is the sum of the two follow-up wall clocks in interrupted minus plain, in milliseconds. The opening, amendment, detours and server startup have separate clocks. Include full work and changed-source accuracy to catch displaced costs. Cached counts remain unknown unless measured. Distinguish the server's counter from elapsed cost.
- A pair needs matching request fingerprints on all four primary calls, matching model IDs, and all ten correct, normally finished answers for a timing conclusion. Report incomplete and incorrect attempts. Grade the required code after trimming separately from case and a single trailing period. A wrong revision, missing answer or attempted tool call fails. Include the raw timings on an ineligible pair without promoting a winner.
- A candidate for a larger test should save at least 20% of the interrupted follow-up time relative to Daily on both families without higher total interrupted time, stale answers or lower strict delivery. Require more projects, reversed repeats and an independent machine before changing a default. Two families and single observations cannot support a general speed ranking. A failed launch or protocol incompatibility stays in the run log. Keep the original recipe, and label any repair and rerun.

This experiment tests conversation reuse and a changed source. It cannot certify permissions, successful edits, human preferences, model quality or cross-model state sharing. Those require separate effect checks.

Uses RustingStrata by Vasyl Trefilov.

## Startup amendment before any beta completion

The original beta profile failed allocation on its first launch. Two retries with the original model and settings reached the first request but the disk guard terminated both. Windows raised its commit limit during startup, leaving about 255 MiB free on C: at the last samples. The operating system released that temporary allocation after each worker exited. The original beta arm has no completed pair.

Use a separately labeled fallback for the four beta runs. Keep the beta executable, projector, 135,168 positions, 4 GiB cache budget, seed, jobs, request bodies and order. Change only the host and expert configuration to `--no-host --cpu-moe --moe-cache-mib 0` to test whether the same tasks can be served without the additional allocations. This places the routed experts on the CPU and uses GPU acceleration for eligible remaining work. Do not use this result to rank the originally intended beta configuration. Keep the stopping guard.

## Additional activation check

Declared after the first festival runs and the opening of the exhibit run. The first two prompt lengths fell below the experimental worker's 32,768-new-position checkpoint threshold. Those tests can identify ordinary compatibility or overhead. They cannot measure the feature's benefit. Retain the original runs and their original performance screen, including failures.

A separate interrupted-only comparison uses a longer exhibit with 2,080 rows, seed 81350. Run the installed worker, then the 7B.2 candidate with the extension enabled and disabled, in that order. Keep the suppression and detour policies enabled on both experimental runs. Use a new server and empty state for each. The endpoint, model, 4 GiB history allowance, effort and output limits match the first exhibit. This supplementary test reuses the task design. It cannot show a benefit at a particular workload frequency.

Require all six answers on each configuration, matching canonical input hashes and direct evidence of a saved and subsequently restored extension before attributing any return to that path. Compare combined return times, complete request times, exact cached positions, peak logged parked payload and peak sampled device memory after readiness. Test a possible advantage over the suppression-only control separately from an advantage over the installed worker. An isolated step improvement cannot qualify a new default.

The separate [decision handoff](handoff.md) pilot uses short requests and keeps the cache experiments separate from semantic continuity. It measures the ability to decide on the basis of the information passed to the next model.

## Binary identity correction

The original manifest's tail entry was the first 7B.2 worker. The long activation check reproduced its prefix mismatch. The paired requests, ordinary daily control, CPU-expert comparison and the original three longer runs stay in the record under their actual identities. The first prototype is **not** the repaired implementation. The historical [7B.2 measurement](../7b2/history.json) stores both hashes under attempt and revision respectively.

Before testing the repaired worker, lock the [correction and exact order](correction.json). First use the revised worker in the handoff pilot, whose inputs and order remain as originally locked. Then rerun all four short candidate arms with the repaired worker, using the original jobs unchanged. Run both long supplemental conditions again, suppression alone followed by exact extension, reversing the earlier order. Use each process's executable digest checked against the earlier release and the corresponding instrumented binary. Compare both versions with the same daily observations. The corrected results are later repeats, not contemporaneously interleaved with Daily. No case is credited to a different build. Both shorter pairs remain below the 32,768 activation threshold.
