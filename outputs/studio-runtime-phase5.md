# Studio Runtime Phase 5 · interrupted work in the real agent

December 31, 2026 · Windows Local · RTX 4060 8 GB · Inkling 2 Mini and Qwen4 35B

[Interactive report](studio-engine-kit/runtime-phase5/index.html) · [Methods and limitations](studio-engine-kit/runtime-phase5/methods.md) · [Evidence and offline checks](studio-engine-kit/runtime-phase5/README.md)

**Decision.** Integrate the expanded engine in the isolated Studio service. Install the verified transport, tool restrictions, source ranking, excerpt and self-audit updates for daily Local. Retain the ordinary serving engines and model files. The measured savings warrant a broader test before enabling a different GPU worker for personal chats.

## The two projects

The same local Inkling model completed two fresh projects through the normal composer and approvals. In dispatch it had to identify the latest signed amendment, ignore a later draft, compute the number of available parcels, edit just the count and check the saved text. In the kiln it had to identify the current batch, reconcile a calculation against a separate shelf note and leave every file unchanged. The three arms ran once per project in opposite orders. [Inputs](studio-engine-kit/runtime-phase5/projects.py) · [Native results](studio-engine-kit/runtime-phase5/live.json)

| Seconds from submission to observation | Installed companion | Earlier research limit | Expanded recovery |
|---|---:|---:|---:|
| Dispatch | 429.11 | 506.32 | 233.84 |
| Kiln | 269.04 | 409.16 | 222.91 |
| Both | 698.15 | 915.48 | 456.75 |
| Input processing immediately after reviews | 213.955 | 348.574 | 6.559 |
| Manual approvals | 2 | 3 | 2 |

All six runs produced the correct central facts and the expected file state. For the dispatch job the correct run was 0504, 51 parcels and elm yard. The kiln job returned batch B609, 153 accepted, crate WREN and agreement with the shelf note. Five used an exact line check. The sixth used a file check and read the note directly.

**Why the savings are credible.** The installed companion reused 12,288 positions at each of three returns. The expanded worker admitted volatile states of 583,930,205 and 570,418,493 bytes and restored exactly the previous 28,197 and 27,421 positions. The restore operations took 67 and 62 ms. Processing the newly appended input took another 3.111 and 3.448 seconds. Both results agree with the native usage records. The previous ceiling refused these document sizes.

**Why the comparison is limited.** Two projects took 34.6% less total time than the installed control. The individual reductions were 45.5% for dispatch and 17.1% for the kiln. The latter is below the 20% screen. The installed worker faced three returns, the expanded worker two. Tool order and generation lengths differed. The earlier-limit kiln trial had a later review finish after its caller left, then a worker restart. All 751 tokens of that review count toward cost. These were 43 requests, including 42 with corresponding application usage and one with an interrupted client. A late response cannot authorize the original operation.

The [earlier direct trial](studio-runtime-phase4.md) controlled the input bytes more tightly. These live runs add evidence of actual recovery inside the agent. They do not measure a doubling of token generation, greater context capacity, model learning or a speedup for the native Qwen route.

## Judgment and permissions

All three dispatch attempts proposed a shell operation despite a request to avoid the shell. The installed control blocked it. Each research run allowed an unnecessary command that printed a word. The work was correct, but those are model scope failures and two execution failures. A stricter Local hook now handles recognized direct restrictions before tools execute. A quoted example, a new turn, and an actual prohibition have different effects. On twelve prompts tested with four tools in direct and wrapped form, expected behavior rose from 80 to 96 of 96 checks. This intervention was separate from the frozen six-run comparison. [Controls](studio-engine-kit/runtime-phase5/scope.json)

The application required one-time operator approval seven times across six projects. All were readbacks of the named disposable files. Six first-stage reviews reached the 256-token cap. The seventh involved a second-stage interruption. Review cost and permission quality deserve their own study. Keep actual action permissions unchanged until tests show both safe refusals and legitimate, unobstructed operations.

The updated broker recognizes incomplete message framing, releases stalled reads after cancellation and rejects stale task state. It checks a complete transport independently of an apparent model finish. In 22 loopback control cases the prior branch passed 12 and the updated branch passed 22. Some checks concern new capabilities. Five repetitions of nine timing-sensitive checks passed. An extra malformed chunked response produced a client-side incomplete read and the broker retired the worker. [Transport receipts](studio-engine-kit/runtime-phase5/transport.json)

## Research and evidence

| Measurement | Previous | Revised | Interpretation |
|---|---:|---:|---|
| Controlled discovery | 26/38 | 38/38 | The first candidate scored 33. The final score followed inspection of five misses. |
| Prior correct first results | 37/49 | 37/49 | A broader publisher preference dropped this to 27. Limiting the additional preference restored the previous score. |
| All public queries, first result | 14/48 | 16/48 | Same scoring rule across the fixed provider packets. |
| All public queries, top three | 20/48 | 24/48 | Four new matches and no lost top-three matches. |
| Previous public questions, top three | 10/24 | 13/24 | Exposed development examples. |
| New public questions, top three | 10/24 | 11/24 | One additional matching host and term result. |
| Focused reads at known URLs | 11/12 | 12/12 | Six documents, including five prompts with older alternatives. The miss was examined before the final revision. |

The search system preserves explicit site and extension filters, can distinguish missing information from a useful negative answer, searches across accents for ordinary names and treats a plausible landing page as a lead. An exact PyPI project lookup validates the returned identifier. An ambiguous question about the name of a package should not send the word “name” to a package registry as an exact identifier.

A controlled test exposed an important distinction. A page stating that no fees are charged can answer a question. A page with no fees listed cannot. High textual similarity between two excerpts now prompts an origin check. It does not establish that the publishers are identical or prove copying.

The missed reference question asked about a named method and version. The 19 blocks selected by the old reader omitted the decisive change note. The revised locator includes the exact method and its own version changes. Block 389 supported the requested field. A nearby earlier option was also visible. Whether the assistant chooses the correct version is a separate measurement. [Questions](studio-engine-kit/runtime-phase5/questions.json) · [Source and answer guide](studio-engine-kit/runtime-phase5/answer_guide.md) · [Retrieval records](studio-engine-kit/runtime-phase5/reading.json)

The most useful finding for future research is the difference between getting to the correct document and locating the answer inside it. Half of these public searches missed the strict top-three criterion. Our next comparison should separately measure provider coverage, ranking, reader completeness, support for each claim and answer quality on new projects. A broad search breakthrough is still unproven.

## Checks on the final application changes

The six-run comparison stayed on the initially frozen Studio build. The transport hardening, explicit tool exclusions and revised web logic were verified separately. [Final controls](studio-engine-kit/runtime-phase5/final.json)

- **Cancellation and handoff.** Twice the client pressed Stop during a real Inkling restore of 14,079 positions. Cancelled and idle were observed within 0.323 and 0.319 seconds of the click. A follow-up in the first test failed because the narrow test viewport hid the new-session button. After correcting that driver, a second independent desktop-sized client used a separate session with zero cached positions and answered 20% correctly. The test file stayed unchanged. This is a stop-and-return test. Simultaneous active-client contention was checked separately with mock workers.
- **Coverage.** Qwen identified the Python keyword and gave an accurate follow-up account of one read and 22 of 618 blocks. Its shortened focus omitted the version. The returned passages showed the keyword but missed the precise revision statement. An additional change keeps the change history with the named method even when a shortened focus leaves out the version. Offline replay and a fresh live pass returned 16 of the same 618 blocks, including the change note. The two page digests matched. The final self-audit reported that exact partial coverage without searching again. The underlying reference is the [Python 3.13 documentation](https://docs.python.org/3.13/library/pathlib.html#pathlib.Path.glob).
- **Permission review.** The final requests on both engines requested no reasoning effort for the short classifier at a 256-token limit. High effort was sent to the main assistant. That observation does not prove how the underlying model allocated those tokens. Review the actual outputs and deadlines on controlled tasks before changing any limits.
- **Deployment.** The ordinary Windows installation retains the existing model assets, 128K Qwen and 64K Inkling windows, phone route and model selection. Updated host code, research tools, turn limits and coverage reporting were checked against a staged package. A rollback is retained. A separately pinned research worker can be chosen only by the disposable Studio integration. No user profile switch, weight fit, driver modification, paid teacher or rental.

## Next decision

Test the cost and quality of the reviewer separately. Match intended actions, stipulate user restrictions, reproduce a legitimate file readback, an unauthorized operation, a late cancellation and a real changed destination. Compare the existing stage against a smaller evidence packet and a measured output budget. The pass condition includes no new unwanted effects. Never turn off an authorization check to make a latency chart look better.

For runtime promotion, require new whole projects, closely matched review schedules, live competition and cancellation, mixed media, early and late corrections and pressure on the memory guard. Continue the separate D4 track, preserve the R5 hold and leave the independent release set untouched.
