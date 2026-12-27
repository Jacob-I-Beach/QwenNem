# C2.4 experiment files

Uses RustingStrata by Vasyl Trefilov.

[Interactive comparison](index.html) · [Study notes](../../studio-cross-app.md) · [GPU measurements](vision.json) · [Task observations](handoff.json) · [License](LICENSE.md)

Open the HTML file locally. It embeds the same synthetic observations as the two JSON files. Use the image and order filters to see how much of the latency came from slow control runs. Use the application timeline to inspect what was actually in each field. No connection, model or sign-in is required. Run `python -I -B -S verify.py` to cross-check the data.

## Reproduction and interpretation

- The model on this one 8 GB RTX 4060 desktop was the SC117 abliterated mixed IQ4_XS checkpoint. It used 135,168 configured positions, Q8 cache, a 4,096-row prefill workspace, two-token drafting, 4,096 MiB of parked-state capacity and a 512 MiB VRAM reserve. The same C2.4 diagnostic binary served both policies. No teacher or remote inference participated.
- Fixed1 and lend1 ran forward. Lend-reverse and fixed-reverse ran backward. Each process loaded separately. Startup was excluded. A synthetic text request went first. The image and question pairs were identical across policies. The three pairs asked for marker colors, the color of the tallest bar, and a printed code. Fixed means the earlier policy with the loan disabled. That earlier policy can still resize its expert cache.
- Each row's wall time includes the local request. The separate release and restoration microsecond counters exclude later graph reconstruction. GPU block execution is instrumented at the Qwen vision transformer. Fallback counts are individual internal operations with CPU fallback, not separate failed requests. The initial code-name check, text return, repeated image, paired images and final arithmetic are excluded from the six-image timing totals.
- In the short and extended filler trials the return request included the intended three-character answer as an assistant turn. Its useful measures are prefix reuse and latency. It cannot prove independent recall, especially after an incorrect first answer. The dispatch-register study uses no prior assistant messages. The generator in [fixtures.py](fixtures.py) recreates the archive text. It uses a revised port as a counterexample for the experimental build.
- The app comparison uses an isolated interactive Edge transport and a separate Windows test program. The shipping board includes an archived and a current record. The display contains V-62 for Heron, a different Osprey code, and a reference which the test driver interrupts. Fresh prompts were submitted through native chat with programmatic approval of only the known fixture windows. The results do not qualify as human votes.
- A named Windows field readback proves the value at the time checked. It cannot certify saving, submitting or persistence. Driver times include automated clicks and polling. A timeout is a failure even if a correct control was attempted earlier. The first compaction command needed a second submission. That combined command is excluded as a status task.
- `actions` captures proposed tool operations. An attempted action denied by the host appears in the receipts. `model` contains input positions, cached positions and generated tokens from recorded foreground messages only. An interrupted final request can lack a completed foreground message. The application data contains synthetic field outcomes, no private browser or desktop content.

## Engine lineage

The engine changes use the same license as RustingStrata. Start with the upstream revision and prior patches in [the media-return kit](../media-return/README.md). The new diffs apply after the idle and media-return patches.

1. [Vision workspace](vision-workspace.patch) adds conditional release of idle text scratch, recording and recovery around visual encoding. Set `STRATA_STUDIO_VISION=idle` to enable the loan on the supported fixed single-CUDA path. Use `off` for the matched control. Optional `STRATA_STUDIO_VISION_TRACE=1` writes counts and sizes. The Studio launcher selects the loan for 128K. The other capacities keep the prior policy.
2. [Question fork](question-fork.patch) is a separate experiment applied after the vision-workspace patch. It is disabled by default and is absent from the daily binary. It stores a block-aligned earlier state inside the same park budget when eligible. It never permits an inexact prefix match. The flag for the research build is `STRATA_STUDIO_FORK=1`.

The first four graphics runs used a diagnostic revision of the vision change. The release build additionally remembers the desired workspace size after a failed full restore, retries on a later uncached image and prioritizes typed fatal device errors. The extended run and the independent register probes used this release. The separately built fork incorporates the release changes. These files are for independent verification and development, with no change to the student's learned weights.

The [diagnostic patch](benchmark.patch) can be used **instead of** the vision-workspace patch for the exact timing protocol. Do not stack these two. [Build fingerprints](builds.json) identify the tested Windows executables. The diffs are modifications of RustingStrata by Vasyl Trefilov and carry the included RustingStrata License 1.0. The application source and local profiles remain private.

[Six pairs of decision examples](decisions.json) retain the distinction between case observations and authored alternatives. They are exposed development material. There were no teacher calls, weight updates or human preference votes in this round.
