# Studio Runtime Phase 4 · what should carry over?

December 31, 2026 · Windows Local · RTX 4060 8 GB · Qwen and Inkling

[Inspect the live turns, ranking and runtime](studio-engine-kit/runtime-phase4/index.html) · [Methods and reading](studio-engine-kit/runtime-phase4/methods.md) · [Offline checks](studio-engine-kit/runtime-phase4/README.md)

**Decision.** Install the conversational boundary, receipt-based self-audit, public discovery and reader changes in Studio Local. Keep the daily inference engines and context allocations. The expanded Inkling experiment warrants a full Studio comparison. The application changes are shared across models. Neither checkpoint was trained or replaced.

## What the user can do

| In a Local chat | What Studio does |
|---|---|
| “New topic.” | Continue ordinary Studio. Available tools and context stay available. |
| “For this answer only, use nothing from earlier in the chat or my profile.” | Send the request with neutral instructions and no tools. Resume the previous mode on the following answer. |
| “Start fresh for the rest of this chat.” | Keep earlier messages on screen. Begin a text-only conversation from this point. Remember admitted text and completed visible responses within a bounded window. |
| “Resume the conversation before the reset.” | Restore eligible earlier chat text while keeping tools and background context out. |
| “Resume normal Studio.” | Explicitly exit isolated mode. Ordinary context and tools are eligible again. |
| “Why did that search fail? Use only the recorded results.” | In normal Studio, the model can consult a short account of the most recent retained research group. It should separate index responses, filtered hits and opened documents. |

The isolation applies to active model input. It leaves normal local storage intact. It does not erase the chat, hide records from the host or promise privacy from someone who can use the PC. A new topic by itself does not ask for isolation. Use the explicit instructions above and check the acknowledgment. If recovery cannot establish membership it excludes uncertain history. Natural language detection can miss phrasing. The separate Connected profile was outside this test.

## Evidence from the app

The original request path exposed out-of-scope markers in 14 of 19 synthetic protocol cases. The revised path exposed zero and dropped zero required markers. These are [input checks](studio-engine-kit/runtime-phase4/protocol-cases.json), including ordinary inputs and quoted or ambiguous instructions. They test selected cases at serialization. They cannot establish universal isolation.

- In two Qwen conversations the model remembered an invented code, lost access to it after a reset and learned its replacement. The second code survived an actual service restart. Permission to reuse earlier chat restored the original code with zero tools. An explicit return to normal Studio restored 38 tool declarations. In the shorter Inkling trial the initial code disappeared and the new one remained. Inkling restart remains untested in this comparison.
- The last Qwen conversation moved directly from an answer about a fictional sponsor and a self-audit to a fresh start with a question. Input length went from 12,987 positions to 127. Only a system instruction and the current request were visible. The model answered UNKNOWN. Asking “Resume normal Studio?” left the boundary intact. It still knew the new reference and declined to invent a name.
- The synthetic index returned three raw rows, one relevant release and a simulated HTTP 503 on another provider. Qwen identified the company and year. In the last test it accurately reported the raw row count, the unavailable provider and one readable page without another tool call. The first explanation was less precise. On an unanswerable public question it stayed out of the misleading file. A repeat took four searches and one manual approval. The classifier’s availability is a separate problem.
- In both short conversation sequences it gave one word, then three alternatives on request, listened to a personal anecdote and returned 50% per side after normalizing a symmetric two-way example. A one-answer boundary hid the reference for exactly one reply. The first listening reply embellished the situation and one early guess supplied two possibilities. These are AI assessments of synthetic behavior. There are no inferred human preferences.

[Questions](studio-engine-kit/runtime-phase4/dialogue.json) · [Measured turns](studio-engine-kit/runtime-phase4/turns.json). These attempts include repeated templates and intermediate builds. Service times include review delays. The scope controls themselves sometimes complete without an inference request.

## Why the public search failed twice

The test asked which bowl a named company sponsored for the 2026 season. The answer was the Citrus Bowl. The announcement came in December and the event was scheduled for January 2, 2027. [Sponsor’s release](https://investors.ethos.com/news-releases/news-release-details/ethos-named-title-sponsor-citrus-bowl) · [Syndicated copy opened by Qwen](https://markets.businessinsider.com/news/stocks/ethos-named-title-sponsor-of-the-citrus-bowl-1036817031)

1. [First attempt](studio-engine-kit/runtime-phase4/stopped.json). The harness stopped after 12 returned searches. Eleven came back weak and one empty. Two more calls were proposed. Zero usable links and no answer. A year in one query shifted the fallback provider, and scoring by edition could reject the next calendar year.
2. [Intermediate attempt](studio-engine-kit/runtime-phase4/intermediate.json). A secondary index surfaced a possible event on the first search. The model continued speculating about brands. On the news page six navigation links crowded out relevant articles. The harness stopped after 12 results again. A separate new fetch had a different body hash. Under the same 620-character link allowance on that saved fetch, the previous reader returned zero matching headlines among six links. The revised one returned two among four and put a matching headline first.
3. [Last attempt](studio-engine-kit/runtime-phase4/page.json). A targeted news lookup inside the search tool surfaced two related headlines. Qwen opened one syndicated announcement and gave the right event, supporting link and date. One search tool, one read, multiple index requests and one manual approval. Submission to observation took 83.42 seconds, including warm-up and waiting for permission. This route found the article directly. It did not rely on the separate page-link fix.

The follow-up identified the decisive passage but said it read the entire page. The reader supplied **16 of 99** extracted blocks. Blocks 74 and 75 supported the answer. Afterward the host was updated to add exact block counts and distinguish them from the number of page requests. A CPU replay of those same recorded messages produced the correct coverage and provider counts. The updated wording has yet to face a live model. The initial answer and follow-up receive separate grades.

These were successive development attempts on one known question with changing search results and model wording. The final success cannot establish which isolated change helped or how often the model will find original sources. Syndicated copies of a release count as one source. A failure to find a source never proves the event did not happen.

### How well does ranking generalize?

| Test | Previously first | Revised first | Interpretation |
|---|---:|---:|---|
| First synthetic set | 6/24 | 22/24 | Development after inspecting weaknesses |
| Additional set | 2/7 | 7/7 | Additional development, seven answerable cases |
| Lowercase challenge | 2/18 | 8/18 | The first frozen candidate scored 4/18 before revisions |
| Personal web route, fixed responses | 7/24 | 9/24 | Host and terms must occur in one lead |

Across all three synthetic sets the first relevant result rose from 10 to 37 out of 49. Only four of nine absent targets were correctly withheld, previously one. The lowercase set yielded 17 of 18 targets in the top three and missed more than half at first place. The public top-three change was only **9 to 10 out of 24**. The cleanest conclusion is that Studio can better sort some related candidates and still struggles when the right document is missing or providers return a confusing set. It would be premature to report a general web success rate.

The separate rendered-page control recovered all three target features, including a late change and a short linked name. It indexed 303 blocks against the prior 250 while displaying ten. Indexing a page is distinct from handing every line to a model.

[Entity cases](studio-engine-kit/runtime-phase4/entity.json) · [Public questions](studio-engine-kit/runtime-phase4/public-queries.json) · [Paired results](studio-engine-kit/runtime-phase4/ranked.json) · [Rendered page](studio-engine-kit/runtime-phase4/rendered.json)

## Engine results on the 4060

The installed Inkling companion, a research build with the old 24,576-position limit and the same build with expanded recovery processed two new synthetic ledgers in opposite order. Each run included independent interruptions and an amended instruction. Each had five correct final outputs with identical request fingerprints across its three arms. The elapsed clock begins after the worker is ready. Cold file checks and launch time remain separate.

| Request time in seconds | Installed | Earlier research limit | Expanded recovery |
|---|---:|---:|---:|
| Coastal survey, five requests | 324.049 | 359.251 | 153.955 |
| Print workshop, five requests | 340.798 | 363.195 | 166.317 |
| Total | 664.847 | 722.446 | 320.272 |
| All work after the two initial answers | 420.191 | 485.475 | 80.676 |
| Only input processing on the four returns | 350.705 | 407.926 | 5.683 |

Expanded recovery used 25,693 to 25,729 positions on the four returns. The earlier build declined oversized states and reused zero. The installed companion reused 4,096 each time. End-to-end request time fell **51.8%** versus installed across these two jobs. Time spent waiting after the first answers fell **80.8%**. The effect comes largely from avoiding repeated input work. It does not establish faster generation or stronger reasoning. Peak observed total GPU usage in the expanded arm was about 6.24 GiB. Minimum observed available system memory was about 4.4 GiB.

[Six runs and native measurements](studio-engine-kit/runtime-phase4/engine.json) · [Rebuild the synthetic inputs](studio-engine-kit/runtime-phase4/fixtures.py) · [Protocol](studio-engine-kit/runtime-phase4/protocol.md)

**Next.** Run expanded recovery inside Studio with competing clients, pressure on parked state, cancellation, a changed early instruction and verified file outcomes. Require correct returns and no extra side effects on new families. For research, use fresh organizations, schedules, releases and missing facts, score the first supported answer and compare original versus copied evidence. Audit coverage claims after a real compaction. Count approvals separately from user choices.

Preserve the daily Qwen 128K and Inkling 64K paths, separate D4 learning work, R5 hold, stock laptop comparison and sealed evaluation families. The release contains no user chats or user votes. No paid inference, rental, driver changes or training.
