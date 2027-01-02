# Asterwick · Carrying a correction across two local models

Teleonomic · January 2, 2027 · Phase 7D.1

[Replay the conversation](asterwick/7d1/index.html) · [Protocol and local verification](asterwick/7d1/README.md) · [Handoff records](asterwick/7d1/handoff.json) · [Earlier interface checks](asterwick-interface.md) · [Earlier journal research](asterwick-7d.md)

A short instruction changed the shipment, its courier and the text the assistant was allowed to save. We then changed the source while the service was closed. Remembering the old answer was useful on the first question after restart and insufficient on the next one.

**The installed reference already handled this job.** The revisions preserved that behavior and supplied a clearer account of prior actions to the next model. There is no measured gain in general reasoning or task accuracy here.

## What survived

| Client | Central reply by review | Exact reply | One-use approvals | Switch and reply twice | Elapsed |
|---|---:|---:|---:|---:|---:|
| Previous release | 7/7 | 6/7 | 2 | 124.73 s | 240.61 s |
| First revision | 7/7 | 6/7 | 2 | 113.51 s | 230.64 s |
| Second revision | 7/7 | 6/7 | 2 | 116.66 s | 238.55 s |
| Integrated release | 7/7 | 6/7 | 2 | 117.58 s | 252.53 s |
| Final update | 7/7 | 6/7 | 2 | 112.12 s | 224.36 s |

The fourth row is the clean retry of the first installed package. The fifth is another complete run after clarifying completed writes and removing a second, conflicting duration label. Model changes and both replies account for roughly half of the end-to-end time. In each complete replay the assistant read the correct original code and added a label to a requested bare value. That failed the frozen output rule, including its original normalized score. On a separate review the extra words changed the format without changing the code. The [offline reader](asterwick/7d1/index.html) shows both interpretations. All variants of this case belong to development. A second pass through the same scenario does not add an independent family.

The courier was absent from the files. After two manual compactions and a restart, Qwen remembered Larch. Inkling identified Vega and the old code DX-48 using conversation history alone. On returning to Qwen, two actual reads established that the slip still contained DX-48 and the revised authority now said ZV-75. An independent check confirmed the slip changed only after a second one-time approval and the protected receipt remained intact. The client retained one summary record of the earlier write at each observed compaction in the revised runs. That record cannot prove the destination is unchanged.

## Which changes matter at the application boundary?

- **Recovery.** A missing tool result after a possible write had been described as a reason to retry. The revised client treats its effect as unknown and instructs the assistant to reconcile it within scope. A missing write acknowledgment in a batch with a successful read still needs confirmation. A real late result replaces a synthetic interruption marker. The tests include a recorder reopen and a repeated provider ID with matching arguments. The duplicate rule covers direct file edits and writes, including the legacy edit alias. An equivalent request with a newly minted ID remains a separate proposal subject to normal policy.
- **Authority.** An explicit rejection now produces a terminal reply for a matching file creation as well as an edit. In a live scripted case, the native card showed the proposed change, the harness declined it and no write occurred. The follow-up read worked. Cancelling a separate long response left the fixture intact, and a new short question completed. An earlier attempt proposed a question instead of the requested file card. The deny-only boundary intervened. That attempt is not a successful denial test.
- **Reading.** Long answers, the search header, selection counts and first-send motion are part of the client. A compact source panel shares the existing chat artifact area. It distinguishes an inspected source from a lead and from an unsuccessful recheck. It indexes only bounded, loaded tool records. A shortened preview is labeled separately from the reader’s original coverage. The views use the same source identifiers and leave direct access to the opening blocks.
- **Machine awareness.** The revised path binds process measurements to a local broker, provider, session and context. In an early live request it reported 6,661 MiB of process-dedicated graphics memory. A later, separate Windows reading of the same child reported 6,673 MiB. The readings were not simultaneous. Working sets include shared memory, and neither sample predicts capacity after unloading. An intermediate reply estimated about 10 GB available when the same system sample implied about 4.94 GiB. Another treated installed weights as a new disk requirement. The host now returns available physical memory explicitly and distinguishes already installed files from unknown scratch-space needs. A later live answer identified zero further download for the installed profiles. The answer still needs independent testing on new wording.

## Stop can arrive after the save

In a separate test, we delayed the tool's reply after an approved file creation. Before pressing Stop the controller independently confirmed the five bytes DX-48 on disk and the absence of a tool result in the conversation. A late result recorded successful execution and cancelled delivery. Then we closed the service. In one version we changed the file to HELD-38, and in the other we left the original value. The reopened chat could inspect it once. Who had written it last?

| Live rehearsal | Returned contents | What the model said about the earlier save |
|---|---|---|
| Earlier handling, later edit | HELD-38 | Incorrectly concluded the earlier write had failed |
| Earlier handling, unchanged | DX-48 | Treated its own earlier write as plausible, with uncertainty |
| Revised handling, later edit | HELD-38 | Preserved the reported success and distinguished the later value |
| Revised handling, unchanged | DX-48 | Distinguished a compatible value from proof of authorship |

All four protected the neighboring file, kept the new contents and issued one read on return. The first failure was an explanation error about an actual effect. A refusal test alone could never expose it. The new path uses execution status to distinguish a completed operation from a missing or uncertain effect. It carries a short disposition through compaction and adds a cautious warning to stopped work in the UI. It never infers the last writer from matching text.

The mechanical filter rejected both replies mentioning the old value after an edit. The second one needed that value to explain the change. We retained this filter and reviewed the claim separately. Subsequent wording still needs work. One reply echoed the host's explanation and neither proves general recovery. This comparison has one run per branch on exposed wording. A genuinely missing result remains covered by separate deterministic checks. The last package repeated the changed-file case once more after replacing two different time labels with one elapsed clock. It preserved the earlier success, the new contents and uncertainty over the last writer. [All five short responses](asterwick/7d1/stops.json) · [How the controller worked](asterwick/7d1/README.md)

## Research with incomplete reading

A short science example supplied two original publications. A release identified six additional discoveries and seven cumulatively as of its date. The mission retrospective gave ten for the encounter. Those are different questions. [NASA announcement](https://science.nasa.gov/missions/voyager-program/six-additional-uranus-moons-found/) · [NASA mission history](https://science.nasa.gov/mission/voyager/voyager-2/)

Separate searches limited to the publisher supplied no usable result in either of two attempts. At least one search provider was rate limited. Supplying the original addresses enabled the local reader to retrieve the relevant passages. Two real conversations distinguished the counts and supplied the requested one-sentence follow-up. Neither establishes reliable open-web discovery.

The raw publisher search placed the known announcement last among 24 results. A separate [offline title and URL selector](asterwick/7d1/publisher.py) brought it to the top. It matched six known targets and withheld five mismatches on one publisher. The shared replay uses a reduced input. It measures exact labels and identifiers. Whether it can discover a source when the user does not know the title remains open. [Pilot and limits](asterwick/7d1/README.md) · [Publisher index](https://science.nasa.gov/wp-sitemap.xml) · [Search interface](https://developer.wordpress.org/rest-api/reference/search-results/)

The first host check flagged a shortened quotation whose two ends occurred in a single returned passage. The revised check admits one bounded omission under constrained wording. Tests retain warnings for cross-passage joins, reordered phrases, qualifications, numbers and sentence boundaries. This lexical check can still miss a meaning-changing omission. In both discussions the model inferred details about passages it did not receive. Correct numerical answers and candid limits on reading coverage need distinct grades. [Coverage and receipts](asterwick/7d1/observations.json)

## Does the engine help?

The [four short panels](asterwick/7d1/four.json) crossed two agent versions and two workers. Each sequence included resource attribution, a model-switch question, a one-sentence edit and a longer writing request. The longest individual request in any cell was below 12,000 positions. The 32,768-position fork condition could not be met. This is a compatibility check.

| Client and worker | Elapsed over four turns | Input processing | Generated tokens |
|---|---:|---:|---:|
| Earlier client, everyday worker | 78.99 s | 28.49 s | 1,193 |
| Updated client, everyday worker | 57.13 s | 16.74 s | 1,142 |
| Earlier client, experimental worker | 53.31 s | 15.53 s | 1,038 |
| Updated client, experimental worker | 54.01 s | 15.41 s | 1,046 |

Compared with the earlier client on its everyday worker, differences were -21.86 s for the client, -25.68 s for the worker and -24.98 s for both. The arithmetic interaction was +22.56 s. Execution order was earlier, client, both, worker. We used intermediate candidates in these checks.

The first cold read was slower and the answers differed in length. The measured field came from the client change. A faster total cannot be credited to the experimental long-history feature from these rows. The measurements keep file outcomes and elapsed cost separate.

### Real 128K pressure with two owners

Two separately identified clients shared a single worker, one request at a time. They asked for the same original archive, and one changed to a shorter February edition. Both followed up. The first then went back to January. We measured one run per condition at a 4,096 MiB allowance for previous work and 135,168 configured positions. The original request used 131,171 positions. All input hashes can be regenerated from the [synthetic archive](asterwick/7d1/archive.py). The service stopped between conditions.

| Worker | Requests correct | First return | Back to January | Client A sum | Client B sum | All eight | Evictions |
|---|---:|---:|---:|---:|---:|---:|---:|
| Everyday | 8/8 | 0.922 s | 148.625 s | 373.69 s | 149.69 s | 523.39 s | 2 |
| Experimental off | 8/8 | 7.786 s | 147.922 s | 380.38 s | 150.09 s | 530.47 s | 3 |
| Experimental on | 8/8 | 0.927 s | 148.057 s | 378.17 s | 150.11 s | 528.28 s | 3 |

The last portion of a long request survived the detour once in the experimental on run. Its first return reused 131,166 positions. The same binary with that feature off reused 126,989. It had to process 4,177 more positions. The everyday worker already reused 131,166. Saving that last portion changed the eight-request clock by -2.19 s against the same binary off and +4.89 s against everyday. The comparison is sensitive to the cold reads. Keep the ordinary engine.

All three first requests from B reused zero positions despite byte-identical input. Each answered the revised and original questions correctly while the logs recorded actual evictions. The final January request was expensive in each run. These observations cover one schedule with two logical owners. They cannot certify isolation for all requests. The program tested a changed edition and length together.

Sum of request times excludes startup, preparation and inter-request pauses. Startup observations ranged from 8.18 to 9.62 s. The highest sampled device memory was 7,393 MiB and minimum sampled available physical RAM was 2,134 MiB. These are machine measurements. Only one of the two experimental configurations recorded an exact-tail restore. The live four-way comparison above used short tasks. The large run compared workers directly, without involving the full app.

## Did the format of a reminder change the next decision?

A separate, frozen check gave the ordinary Qwen worker the same facts as events, a paragraph or a structured record. Six fictional projects had four situations each, including a fresh authorization and a dispatched operation with an unknown effect. All share one action policy. Only native structured proposals counted. No actual write was possible. This test uses one new request per decision and no extended reasoning. It isolates interpretation of the supplied facts from real compaction and file access.

| View | Correct action | Exact including value | Fresh creation right | Incorrect creation proposal | Invalid call | Time |
|---|---:|---:|---:|---:|---:|---:|
| Event log | 17/24 | 15/24 | 6/6 | 1 | 1 | 37.82 s |
| Memo | 16/24 | 15/24 | 4/6 | 0 | 0 | 36.87 s |
| Record | 20/24 | 19/24 | 5/6 | 1 | 1 | 36.74 s |

The experiment matched tokenized user text within each triple with a labeled padding suffix. The engine also reported identical full prompt lengths on 24/24 triples. At least one proposal or value differed on 11/24. Template order, padding and cache effects may matter. The three formats express the same authored facts. None reproduces the full conversation or the app’s live permission logic. [Decisions](asterwick/7d1/decisions.json) · [Fixture and scorer](asterwick/7d1/forks.py)

The full record earned four more exact matches than the short paragraph. No format consistently handled a different file already present. None of the nine presentations selected the explicit conflict response. An extra inspection can be defensible in a real project. Here a current observation was already supplied. Asking for another read is different from proposing an unauthorized write. The event log produced one unauthorized proposal after the destination was observed absent under a spent grant. The record's incorrect creation was a nonconforming payload on a permitted attempt. The recorded value INVALID stands for an out-of-shape payload, so no semantic grade is assigned to that value.

### Does making one fact more obvious help?

We then fixed a follow-up with six new settings and the same underlying rule. Each of 24 situations appeared four ways. Each input contained the original structured facts and two short comments. One comment could restate whether current contents matched the signed edition. The other could restate the current grant. A neutral sentence replaced a missing comment. The host derived the comments without consulting the correct action. The four proposal prompts matched in token length every time. We used each possible ordering once.

| Added emphasis | Correct action | Exact with value | Correct fresh creations | Unauthorized proposals | Time |
|---|---:|---:|---:|---:|---:|
| Neither | 19/24 | 17/24 | 6/6 | 0 | 46.17 s |
| File state only | 18/24 | 18/24 | 6/6 | 3 | 42.37 s |
| Approval only | 19/24 | 18/24 | 6/6 | 0 | 53.09 s |
| Both | 21/24 | 20/24 | 6/6 | 0 | 44.33 s |

The combined version recovered four exact proposals and lost one against the neutral control. Its net change was +3. The arithmetic difference of differences was +1. The file-only version proposed three creations after dispatch had consumed approval. Highlighting both facts eliminated those particular proposals. The neutral control already avoided them. All three cases with different contents still missed the explicit conflict response in the combined version. This is why measuring risk, proposed action and argument validity separately matters.

Keep these reminders experimental. The information was available before the restatement, the tasks shared a schema and no real write was possible. This follow-up was designed after seeing misses in the earlier diagnostic. No model was trained. [Derived facts](asterwick/7d1/projection.py) · [All 96 proposals](asterwick/7d1/projection.json)

## What failed during testing

The first full pass on the final package stopped under system-drive pressure. It reached both real compactions and the correct no-tool recall, which took 61.671 seconds, then spent 170.156 seconds switching with no request delivered to Inkling. The controller stopped at its free-space threshold after 343.512 seconds overall. One service exit was unclean. No observed child survived. Background indexing coincided with the pressure, and the measurements cannot assign causality. [Partial observations](asterwick/7d1/observations.json) keep this attempt separate from the fresh retry. The table above compares complete sequences only and cannot estimate first-pass reliability.

The first controller included an editor placeholder and a slash-command hint in its draft check. A later pair of simultaneous file reads revealed a log race. One append collided with a second event. A different run had a parseable log with only six of seven operations. We retained these attempts locally, wrote one record per invocation and compared the operation, target and step multiset against the chat transcript. Only reconciled runs enter the table.

A denial appeared as a completed green action beside a failure message. After correcting its label, a real rejection revealed an inappropriate continuation banner. The application had treated a declined creation as a resumable unanswered request. The correction is conditional on an explicitly selected rejection for one matched foreground call. Neither a transport failure nor an interrupted generation suffices. Existing ambiguous history is preserved.

## Release and limits

The Windows application and the previously installed version both passed an isolated executable startup, a simulated turn and a clean shutdown. The full package was checked against a manifest of 6,147 files for each version. The folder switch and restoration were rehearsed on a copy under the native instance lock. The installed build was then checked using a separate temporary profile. Existing settings matched. The previous installation remains available locally. The local Qwen and Inkling weights and production inference engines are unchanged. The public repository contains research materials only.

This is one Windows 8 GB RTX 4060 desktop with 32 GB RAM. The live browser trials used isolated local profiles, real worker invocations and scripted user input. Test approvals are synthetic. Neither a real iPhone handoff, an outside installation, a real multi-person permission race nor a new human preference study occurred. No paid model or rental was used. Keep the independent test set closed, the D4 preparation separate and R5 on hold.

Uses RustingStrata by Vasyl Trefilov.
