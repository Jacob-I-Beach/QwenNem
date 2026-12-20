# Native Studio handoff and Tailscale wake

December 20, 2026 · Windows, RTX 4060 8 GB and 32 GB system RAM

The older web preview, original Desktop application, busy custom development server and previous model were shut down. The new desktop shortcut launched the native application and its own local inference process. The original high-CPU process was gone in subsequent checks. No second language model was loaded. The previous installations were preserved.

## Observed resource use

These are short process-tree measurements at the welcome page. CPU units are seconds of CPU time per second of wall time. The RAM column sums private resident memory for the app trees. Both exclude the shared or owned model process, whose mapped weights have a different residency pattern. The GPU column is system-wide dedicated GPU use and includes the model whenever loaded.

| State | Client and helper processes | Client private RAM | Client CPU in logical cores | GPU memory |
|---|---:|---:|---:|---:|
| Previous three environments | 53 | 1,657.1 MiB | 0.8874 | 7,625 MiB |
| First native cold start, before activating the phone helper | 11 | 321.6 MiB | 0.0771 | 7,585.5 MiB |
| First native after a full Studio inference check | 11 | 307.9 MiB | 0.0674 | 7,620 MiB |
| Desktop closed, phone wake available | 1 | 16.0 MiB | Below measurement resolution | 795 MiB |
| Final desktop and phone helper after a local request | 12 | 329.6 MiB | 0.0390 | 7,638 MiB |
| Final settled repeat | 12 | 338.4 MiB | 0.0661 | 7,645 MiB |

The final two samples imply 1,319–1,328 MiB lower private resident memory, roughly 80% less client RAM. The client CPU difference is about 0.82–0.85 logical cores. Most of the CPU benefit came from retiring the abnormal old server. The GPU footprint stayed near the previous level with the model loaded. Active generation, browsing, file operations and prolonged conversation can raise usage. The different model cache histories make total free system RAM unsuitable as a measure of client savings. This was an operational check on one machine, with the previous setup already running, rather than a randomized performance trial.

## Cold start and shutdown

The first model launch uncovered a timing defect. A loopback connection to the unused port returned refusal slightly after the original two-second timeout. The revised launcher checks availability with an exclusive loopback bind if a connection probe times out. Occupied or ambiguous ports cannot authorize a second model launch. The corrected first app launch took about 11.9 seconds to report the frontend ready, including loading the original model and vision projector without an existing Studio prefix cache. A disposable native chat returned 221 for 17 × 13. The engine reported 135,168 context positions, Q8 KV and 4,096 MiB of parking.

Closing the cold-started window released its own model and all twelve observed descendants. With Studio closed, the original private bookmark triggered the native executable, reached its handoff after 11.6 seconds from the approved PC, and successfully closed only that phone-started window. The next desktop start used its saved cache and reached the frontend in about 5.7 seconds. A phone request attached to that existing desktop instance without gaining control over its lifecycle. A short independent model request subsequently returned 481 for 37 × 13.

## Phone acceptance

Studio retains the existing paired Tailscale device identity and wake bookmark. The entry page uses one-use actions. The secondary listener has a separate credential, with checks for the selected Tailscale interface, account and paired device. The primary daemon and model remain on loopback. The handoff excludes Connected profiles. The wake helper starts at Windows sign-in. The startup shortcut was verified without a reboot.

The first programmatic test succeeded but a real iPhone reached a blank page. A WebKit test reproduced an opaque HTTP Origin on the form submission. Changing the page’s referrer policy to same-origin preserved the origin check. Browser taps then reached a working mobile composer in WebKit and Chromium. The owner confirmed that the actual iPhone loaded Studio and the chat box. Device access over a distinct cellular network, long interruptions and every media feature remain separate acceptance checks.

## Next phase

Keep the model and full-context defaults fixed. The user chose a [fresh start for Studio](studio-continuity.md). After media, memory and continuity checks, continue to the [Phase C computer-use pilot](studio-computer-use.md) before freezing the agent environment for training. [Windows build](studio-windows.md) · [Research roadmap](local-AI-master-roadmap.md)
