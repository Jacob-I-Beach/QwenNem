# Studio Local • Search, page reading and verification

December 20, 2026 · Phase B3 · Windows · RTX 4060 8 GB and 32 GB RAM

**The changed reader recovered a missed exception.** In the baseline, the assistant cited a returns guide but sent the borrower to the ordinary door. On the updated path it returned the Saturday entrance from block 36 of 37. Both answers linked the correct article. That difference is the reason to score evidence coverage independently from citations.

[Eight fictional tasks and ten source documents](studio-research-kit/README.md) · [Grading script](studio-research-kit/grade.py) · [Run summary](studio-research-kit/summary.json)

## Controlled comparison

Studio used the same local SC117 Qwen4 35B model, High effort, native thinking and default 135,168 positions. A disposable profile and fresh chat per prompt isolated ordinary history. The only content available to the research tools came from a small fixed set of documents associated with each question. Search candidates came from those documents. The model could ask for other tools, but private and external operations were blocked. Each question had a 140-second ceiling. The grader saw the answer key. The assistant saw the question and the results of its actions.

| Engineering pass | Main answer by review | Literal pass | Tool calls | Recorded output tokens | Turn time |
|---|---:|---:|---:|---:|---:|
| [B2, starting order](studio-research-kit/original.jsonl) | 7/8 | 3/8 | 16 | 2,770 | 160.97 s |
| [Early B3, reverse order](studio-research-kit/candidate.jsonl) | 8/8 | 2/8 | 11 | 2,408 | 228.22 s |
| [B3 repeat, starting order](studio-research-kit/repeated.jsonl) | 8/8 | 7/8 | 15 | 2,848 | 137.00 s |

Main answer grades check the requested conclusion. The literal grader also tests reference terms, excluded distractors, the requested sources, page openings and the no-lookup constraint. It can reject an accurate negation and miss extra prose. Review the actual outputs. The last pass still repeated an admission-scan total after correctly reporting that unique attendance was unreported. It opened the required pages on all seven tasks requiring web evidence, and used no tools on the supplied notice.

One prompt took 103.75 s in the intermediate pass while a second test process started under memory pressure. This overlap is a plausible contributor, not a measured cause. During that pass a partial-view hint appended after the tool JSON also made one receipt unparseable by the grader. The revision keeps guidance inside the structured return. An early harness startup timeout, a recorder exception, and an aborted repeat with a test parser error are excluded from completed batches. The first task therefore had extra exposure. The isolated repeat ran without a concurrent build or second Studio test browser.

The 23.97-second difference between the starting and last passes is descriptive. The total output-token count actually rose. Turn times include local prompt processing, model generation, UI observation and tool work. They exclude initial app launch and creating a fresh conversation between cases. Reruns share tasks and underlying sources, and cache state varied. Only one main answer changed. This is a development screen, not a general model or speed claim. No training, paid model call or rental was involved.

## Why the tool path changed

- Search distinguishes specific identifiers and versions, ranks strong and weak matches, preserves the selected domain and avoids presenting equivalent copies as different evidence. An unavailable search index can leave gaps. A weak general-topic query can get a secondary encyclopedia lead. A search result alone never counts as opening a source.
- Read a public HTTPS source, optionally together with up to two other URLs. Target a phrase across the extracted text, inspect context and exceptions, or advance through ordered windows. A four-document memory-only cache has a 180-second lifetime per workbench. The tool returns the retrieval time, a digest of the extracted source representation, a coverage label and block counts. A refreshed source must be treated as a different reading if its digest changes.
- A partial response can still settle a specific question. Whole-document or absence claims require wider checking. The work history displays short source labels and searchable evidence. The text-only PDF worker runs in a separate, bounded process. Page layout, figures, scans, web application state, hidden text and unsupported content remain potential gaps. A text extraction is not proof that a model saw or understood every part of a web page.
- The service distinguishes identical text from independent evidence, labels repeated reads, avoids resending the same denied request in a turn and surfaces when discovery only points back to denied pages. A changed focus, another document, an explicit refresh or a new turn can still supply evidence.
- A targeted final-answer check looks at the exact submission and its public tool observations when available. Missing requested links, unmatched URLs, unsupported direct quotations and certain reported figures can trigger one correction request. Scripted faulty replies exercised both the wrong-link and missing-number paths. The hook can miss semantic errors and can ask for an unnecessary correction. It does not certify truth or guarantee the repair succeeds. It deliberately avoids broad retries across arbitrary file or tool operations. A correction now starts a distinct delivery segment so the first draft and the replacement do not concatenate.

## Public and additional checks

Separate retrieval checks walked 5,480 numbered blocks without gaps in the four successful public documents. The [Python 3.13 pathlib documentation](https://docs.python.org/3.13/library/pathlib.html) produced 618, [Firefox 135 release notes](https://www.mozilla.org/en-US/firefox/135.0/releasenotes/) 294, [Attention Is All You Need](https://arxiv.org/pdf/1706.03762) 862 and [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) 3,706. Two W3C requests were denied. These counts describe the extractor and pager. Qwen received selected material during inference.

Three subsequent live student questions used public web access in a temporary profile. The model found [the Python parameter and default](https://docs.python.org/3/library/pathlib.html#pathlib.Path.glob) with one read in 18.03 s, and the [attention formula on page 4](https://arxiv.org/pdf/1706.03762#page=4) with two reads in 33.70 s. It answered a [target-size question](https://www.w3.org/TR/WCAG22/#target-size-minimum) from a dated archive after a direct refusal, clearly labeling this fallback. That turn used ten operations and took 77.04 s. The test restricted tools outside search and document reading. Several attempted alternatives were blocked. Its result cannot estimate the daily browser path.

Two new synthetic checks after the main set tested a denied tally with a stale preview and an addition requiring two signed corrections. The student refused to assert the stale count but repeated it in a caveat. It returned 55 kWh and both source links in 13.8 s, with extra intermediate values. The second exercise restarted in its own fresh profile after a script name collision. The final denied-lead notice was added afterward and has an offline regression check. Its effect on the live student remains open.

## Decisions and next work

Keep the original model, the fresh Studio profile policy and rollback. The [earlier web study](Qwen4-web-research/report.md) established feasibility. This release connects reading and verification to Studio. Search still missed an exact release note on a live query despite successfully reading its direct URL. The student occasionally sought private recall before an ordinary public lookup. Multi-source corroboration, conflicting revisions, quote fidelity and the stop decision after a failed source each need fresh evaluations. Use a larger matched set with independent cache histories and compare the reader alone, guidance alone and their interaction. Keep all exposed cases out of the sealed evaluation. [Roadmap](local-AI-master-roadmap.md) · [Studio continuity](studio-continuity.md) · [Computer use](studio-computer-use.md)
