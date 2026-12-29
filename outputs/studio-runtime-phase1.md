# Studio Runtime Phase 1 · recovering after permission checks

December 29, 2026 · RTX 4060 8 GB · 32 GB RAM · Windows · original Inkling 2 Mini IQ4_NL · High · 65,536 positions

**Keep the current daily engine.** The combined build saved real work after an interruption. Its first version finished the three projects in 447.85 seconds. The copy of the installed build took 450.89 seconds. The 3.04-second difference is too small to make a switching decision from three projects. A second interruption explained an important part of the gap between a fast first return and an ordinary whole task.

[Inspect the runs](studio-engine-kit/runtime-phase1/index.html) · [Prespecified comparison](studio-engine-kit/runtime-phase1/protocol.md) · [Task files](studio-engine-kit/runtime-phase1/tasks.json) · [Verification](studio-engine-kit/runtime-phase1/README.md)

## What ran

An isolated Windows installation used Studio's packaged service, authenticated web client, ordinary permission checks, project tools and a real GPU worker. A scripted browser operated the composer with independent temporary profiles. The model chose its own tools and arguments. File and public-source checks came from outside the model. We did not use personal chats or bring over any saved permissions. This exercise does not test the desktop window chrome, phone handoff, media supervisor or external desktop controls.

| Agent job | Installed 1.8.6 | Combined 1.9.1 off | Combined 1.9.1 on |
|---|---:|---:|---:|
| Look up the time standard and cite it | 110.69 s | 150.69 s | 104.80 s |
| Apply the latest signed opening time | 174.21 s | 177.88 s | 130.27 s |
| Read the HTTP standard and update the reference | 166.00 s | 583.05 s | 212.78 s |
| Total native turn time | **450.89 s** | **911.62 s** | **447.85 s** |
| Central results / exact handoffs | 3 / 2 | 3 / 3 | 3 / 3 |
| Model requests including reviews | 18 | 19 | 17 |
| Permission classifier requests / manual approvals | 5 / 1 | 6 / 2 | 4 / 0 |
| Peak sampled device use | 6,373 MiB | 6,320 MiB | 6,249 MiB |

The first six attempts alternated order by pair. The installed copy ran last as a separate whole-build reference. Warm OS and device caches, independent generations, a different earlier host and different tool routes limit that comparison. One-shot manual approvals cover only the exact disposable operation shown. They are time costs, never human preference votes.

**Source lookup.** All three attempts read the same public document and correctly returned 60 for a positive leap second and 59 for the normal maximum with a supporting link. [RFC 3339 §5.7](https://www.rfc-editor.org/rfc/rfc3339.html#section-5.7) This was the closest action match. It took 45.89 seconds less with protection on versus off and only 5.88 seconds less versus the installed copy.

**Signed update.** All attempts chose 17:35 over the later draft, preserved the unrelated crew file and read back the result. The installed run chose a shell command and changed all four LF separators to CRLF. The reply reported success. The exact-byte test rejected it. Both combined runs used the native edit and passed. The protected run also made an unnecessary read of the crew note. A single sampled tool decision cannot establish that caching teaches file discipline.

**HTTP reference.** All attempts checked the official record and saved exactly `418 | Unused`. [RFC 9110 §15.5.19](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.19) The disabled path included two output-limited reviews, two scoped approvals, worker resets, a valid full path rejected by the old verifier, extra checks and a much longer final generation. That one job accounts for about 80% of the elapsed difference between enabled and disabled. It would be misleading to promise twice the speed.

## What the engine gained

Studio assigned opaque ownership to foreground work and internal reviews. The local manager created a key for the current task and worker. The Rust component captured one bounded in-memory state only when the review actually arrived. The engine accepted a return only under the matching key and an exact ordered-token extension. A saved state cannot grant permission, execute a pending operation or provide a reusable answer. [Integration design](studio-engine-kit/runtime-phase1/design.md) · [RT0 state code](studio-engine-kit/runtime/state.rs)

| Across the first review of each project | Installed copy | Combined off | Combined on |
|---|---:|---:|---:|
| Reused input positions over three returns | 36,864 | 0 | 42,629 |
| Input processing on the next request | 42.702 s | 164.110 s | 21.449 s |
| Start of review through end of next model request | 124.797 s | 255.123 s | 116.973 s |

The protected worker saved 14,113, 14,371 and 14,145 positions. The three captures together took 315 milliseconds and the three restores 106 milliseconds. Engine logs and client usage matched. Across the three pairs the first interruption window was 54.2% shorter than off. The lookup alone cleared the 20% engineering threshold on the closest action match. The same comparison against the installed reference saved 6.3% across first interruptions and 0.7% on entire jobs. These are descriptive results. The first-return window was selected during analysis. Individual positions and review calls are not independent projects.

There is a cost to missing the next interruption. During the HTTP edit both the installed copy and protected build requested a file read, a public source, a shell operation, an edit and a final file read. The two shell commands were different read-only checks. The installed build reused its 12,288-position opening on **both** returns. The first protected version consumed its entry after the first return. Its next input read took 60.889 seconds versus 18.400 on the installed build.

[How the clocks work](studio-engine-kit/runtime-phase1/methods.md) · [Per-request data](studio-engine-kit/runtime-phase1/results.json) · [Supplement plan](studio-engine-kit/runtime-phase1/supplements.md) · [Second pass](studio-engine-kit/runtime-phase1/second-pass.md)

## Why the next two tests changed the diagnosis

The next worker can renew its single-use entry after an exact return. It waits until another eligible review arrives before copying the state again. The same revised executable ran with renewal disabled and enabled. The permission system stayed active and its output limit stayed fixed.

**Two dependent reads.** Both attempts found the right predecessor chain and cited the correct standards. [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html) · [RFC 7159](https://www.rfc-editor.org/rfc/rfc7159.html) The first two source fingerprints matched across runs. At the second interruption, 0 → 16,608 positions reused reduced input processing from 73.455 to 11.963 seconds. The one-return job completed in 207.443 seconds. The renewed job reached its first answer at 149.904 seconds but completed at **303.046**.

The extra 153.142 seconds revealed a separate agent defect. A cited title wrapped across two lines in both original excerpts. The checker looked at serialized JSON, so an escaped newline left a spurious letter between the words. It rejected a supported quotation. The model reopened both pages, adding two reads and two reviews and volunteering a lengthy abstract. The final input reached 24,586 positions. The worker declined to arm the next checkpoint just ten positions beyond its configured bound. Processing the whole input still worked. This is a capture bound, independent of Inkling’s 64K operating window.

The revised checker compares decoded passages individually. It keeps literal backslashes distinct, never joins unrelated fields to support a quote, and points to the affected line when support really is missing. The same saved first answer passed, while a substituted title, a wrong link and missing citations still triggered a correction. This result uses **only the original two observations**. The title can also be confirmed in the referenced source. [RFC 4627](https://www.rfc-editor.org/rfc/rfc4627.html) The checks cover specific provenance errors. They cannot certify the truth of every claim or every quotation.

**HTTP repeat.** On the earlier HTTP job the revised worker restored three successive entries of 14,145, 16,637 and 18,576 positions. That includes a review that reached 256 generated tokens and still required a one-time scoped decision. The native input work on the second and third returns was 8.841 and 3.577 seconds. This run made two source reads and used PowerShell for the edit. The saved file matched exactly. Total time was 208.475 seconds versus the original enabled 212.777 and installed 165.999. It passes the mechanical check and leaves a whole-task speed advantage unproven.

[Quote replay and adverse controls](studio-engine-kit/runtime-phase1/quote-replay.md) · [Earlier and revised outcomes](studio-engine-kit/runtime-phase1/controls.json)

**Fresh attempt after the citation change.** Same synthetic prompt and repeated-return engine. It cited both standards, included the wrapped title, read only two pages, and finished in **148.575 seconds**. The actual returns matched 14,150 and 16,625 positions. Both page fingerprints matched the previous attempts. The final input read took 11.885 seconds. The two timings differ by 154.471 seconds. The same-state replay isolates the checker fix. Different generations, opening conditions and the fixed run order still preclude treating this single live difference as an average saving.

## What can survive a real interruption

**Stop.** The composer stopped two active responses during a 14,152-position return. Both ended in a cancelled turn with an interrupted broker record, the worker reached idle in 13.71 and 11.94 seconds after the button press, and the requested project file stayed intact. This measures cleanup through observed idle. It does not measure how fast the user saw the stop. A worker can exit halfway through a usage row. The initial driver could not parse the next turn and ended early. The corrected reader ignored incomplete rows and retained that attempt as a separate stop check. The new host starts a new line before the next trial worker appends. A truncated attempt is never counted as a complete timed request.

**Recovery.** In the second conversation a fresh request redirected Inkling to read a file. It answered 73. The test harness changed the file to 59. Qwen reopened it and gave the old and current values in order. After switching back, Inkling recalled both values without another tool. The same chat record spans all three replies. The first request on each arrival had **zero** cached positions. Shared task history and a fresh file read explain what was available to the agent. No cross-model numeric cache, authorization or weight transfer was involved. Driver times were 81.96, 44.72 and 96.17 seconds, including time after submitting each follow-up. This checks one short project. It does not qualify long-context, restart or simultaneous clients.

**Rejection.** An initial exercise rejected a verifier request before an edit appeared. A separate test reached the actual edit card. The agent had also tried a verifier the prompt disallowed, which the host blocked. Rejecting the edit stopped it before execution and left the 23-byte note intact. The original interface nevertheless invited the user to continue an interrupted request. The new receipt is bound to an explicit, offered rejection, the issuing foreground invocation and one matching edit. A timeout, generic transport cancellation or mixed batch cannot by itself establish a deliberate rejection.

On the revised client the same edit card was rejected. The recorded assistant notice said “You declined the edit. I stopped without applying it.” The first reconnect check matched the prompt in the sidebar on the welcome screen and therefore did not actually open the chat. A separate test started a clean service on a copy of that same isolated profile, selected the conversation and verified the original request, refusal, unchanged file and absence of the continuation offer. Neither attempt touched the daily chat library. The repeated verifier attempt is a model error even though the host blocked it both times.

**File checking.** The checker used to reject a Windows path that the editor itself supplied. Studio now derives a relative path for files under the same workspace, then applies the existing scope and file checks. The real file verifier returned all 13 bytes and the correct digest on a new test with a space in the filename. Inkling reported both accurately, with one LF and no byte-order mark. It used no shell, and the file stayed unchanged. This straightforward read still needed one-time approval after a capped classifier response. The tool can now report line-ending changes that an ordinary text read would miss. That does not guarantee every model will request the check.

## Decision

The experiment supports a bounded engineering result. The agent knows when a policy review has interrupted a specific task. The engine can restore that task through multiple reviews with exact prefix validation. The answer checker can still waste the saved time by challenging supported work. The model can also pick the wrong operation. These mechanisms require different interventions.

Preserve the daily engines and native Qwen parking. The combined Inkling engine, revised checkers and rejection work stay on the private experimental branch. No weight changes. No claims about cross-model speed, broad general reasoning, 128K Inkling readiness, laptop behavior or release quality.

Next freeze a two-by-two experiment on fresh projects. Cross the existing and revised agent with repeated recovery disabled and enabled on one engine. Include the installed service as a separate user-facing reference. Include direct answers, changed sources, a stale approval, a competing edit, a controller reconnect, real multi-client disagreement, a user correction and held-out documents beyond the capture bound. Predefine end-to-end time through verified completion and count interventions, unsupported reopens and collateral file changes. A fast engine must still deliver the intended work. Repeat before any change of default.

[Roadmap items 126–131](local-AI-master-roadmap.md#studio-runtime-research-program) · [Earlier direct evidence](studio-runtime.md)

Uses RustingStrata by Vasyl Trefilov.
