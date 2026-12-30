# Studio Runtime Phase 2 · getting to the right source

December 30, 2026 · Windows Studio Local · RTX 4060 8 GB · 32 GB RAM

**Ship the search, browser and Auto corrections in Studio. Retain both daily inference engines.** The strongest finding is a reproducible distinction between a related homepage, an exact page and an answer supported by its body. A separate engine experiment reduced rereading consistently on one two-tool task. More diverse agent projects are needed before switching the default.

[Explore the paired results](studio-engine-kit/runtime-phase2/index.html) · [Research and deployment considerations](studio-engine-kit/runtime-phase2/research.md) · [Offline validation](studio-engine-kit/runtime-phase2/README.md)

## Public search on this PC

Two workbench paths handled 28 paired public queries without model inference. Both received the same query and domain restrictions in each case. The earlier route used the installed Bing and DuckDuckGo adapters and existing fallbacks. The revised personal configuration uses Purili and Mwmbl, specialized catalog routes and bounded fallback. It screens visible text, preserves distinctive product numbers and versions, withholds weak-only links, and distinguishes empty searches from complete provider loss. It leaves single-source credibility and verification to subsequent checks.

| Selection measure | Earlier | Revised |
|---|---:|---:|
| Any expected host in top three | 20/28 | 19/28 |
| Same result contains the expected host and target terms in title or snippet | 5/28 | 19/28 |
| Stricter title-only version | 2/28 | 17/28 |
| Matching host and terms on the 12 later queries | 2/12 | 7/12 |
| Focus keyword in selected page body | 6/28 | 18/28 |
| Median discovery time | 545 ms | 936 ms |

The host-and-terms test gained 16 cases, kept three, lost two and missed seven in both. The two lost cases concerned the Sydney Opera House and the Mars helicopter. Relevant pages were sometimes present outside the top three or the accepted host list. The first index comparison helped refine publisher and edition ranking before the later twelve cases. The release also includes later corrections that were not part of this 28-query measurement. These counts measure lead quality. They do not measure general model accuracy, and the search route added 391 ms to median discovery.

The candidate selected 19 eligible pages for separate reading. Fifteen live readings and three indexed excerpts contained the focus term. One did not. A keyword can occur just before a crucial part of the requested identifier is cut off. Changes in provider availability, ranking and scope were not independently randomized. Do not infer a universal failure rate from a few unavailable pages or a search-time advantage from the end-to-end examples.

## A named product across three live attempts

A short synthetic prompt asked for the pickups on a PRS SE Swamp Ash CE 24 Sandblasted Limited Edition, the exact manufacturer source, and disclosure of stored evidence. The manufacturer specifies 85/15 “S” pickups. [Manufacturer specification](https://prsguitars.com/electrics/model/se_swamp_ash_ce_24_sandblasted_limited_edition_2024) · [Independent article](https://www.gearnews.com/prs-se-swamp-ash-ce-24-sandblasted/)

| Attempt | Recorded outcome | Decision |
|---|---|---|
| First web candidate | The direct read returned 403. An indexed copy stopped at the pickup family. The operator ended the exercise after 302.91 seconds, 33 proposed calls and 32 results. There was no new passage in the last ten observations. | Failed to deliver. Keep it in the ledger. |
| Clipping guidance and bounded recovery | 117.984 seconds and seven calls. The response cited PRS and acknowledged the missing suffix. It offered the correct designation as a possibility without verification. | Partial. Do not award full credit. |
| Fresh attempt after text transport repair | 103.025 seconds and five calls. The model opened the PRS copy, read an independent article live, cited both, and correctly assigned the full designation to the article. One redundant weak search followed the decisive read. | Supported answer, with an unnecessary lookup. |

The final attempt began with an unrestricted query and found both sources. The preceding attempt first restricted the search to the manufacturer. The observations therefore differed. Scope-aware recovery, question wording, stochastic generation and source order can all matter. This sequence demonstrates one successful result and a concrete prior failure. It is not a paired speed benchmark.

The first text-encoding fix revealed a second problem. The isolated browser worker could not locate its packaged browser in that temporary Windows profile. After the GPU runs the worker gained an installed Edge fallback only for a missing executable before navigation. With a new temporary browser context both the isolated profile and the normal reader then returned the complete designation from the public manufacturer page. This final rendering check used CPU. A site denial does not trigger switching browser executables. [Playwright browser channels](https://playwright.dev/python/docs/browsers) · [Isolated contexts](https://playwright.dev/python/docs/api/class-browser)

## Automatic context growth

The old estimator serialized nested media inside tool results and divided the encoded byte length by 3.5. A synthetic replay with 273,212 encoded characters yielded an estimate of 117,782 positions. The new evaluator counted the text and wrapper and used Studio's existing fixed visual allowance. Estimated cost fell to 41,419. The recorded reference request used 40,883 positions. The resumed-history reproduction fell from 94,163 to 17,800. Both stayed on 128K in the corrected build. Same-size text still selected 256K, the exact growth threshold stayed at 92,000 and an explicit 64K selection held. These seven cases passed in source, compiled modules and bundle.

A different generated picture went through the real composer, read_file and native visual encoder. It produced 1,308,672 encoded characters, a 38 × 25 visual grid, an estimated 17,786 positions under the new rule versus 390,003 reconstructed under the old one, and a measured peak prompt of 12,999. No 256K worker started. The model identified the red and blue panels in order and the file remained unchanged. The recorded turn took 55.626 seconds. An initial driver retained a SQLite handle after the successful turn and failed to archive it. The driver was fixed and the same first result was retained. No matched old-client GPU counterfactual or precise time-saving estimate is claimed.

## What repeated recovery contributed

All four Inkling sessions answered the GeoJSON coordinate-order question correctly and cited the controlling standard. All four opened the same source fingerprint. The first element is longitude. [RFC 7946 §3.1.1](https://www.rfc-editor.org/rfc/rfc7946.html#section-3.1.1)

| Workbench | Protected returns | Positions reused on second return | Input cost on second return | Whole turn |
|---|---|---:|---:|---:|
| Earlier | Single | 0 | 67.579 s | 204.846 s |
| Earlier | Repeated | 14,517 | 12.843 s | 148.350 s |
| Revised | Single | 0 | 65.896 s | 196.498 s |
| Revised | Repeated | 14,401 | 12.463 s | 141.239 s |

Repeated recovery saved 56.496 seconds with the earlier tools and 55.259 seconds with the revised tools. Changes to the workbench alone corresponded to 8.348 and 7.111 seconds. The difference between those two contrasts was only 1.237 seconds. This is one task with four executions and a fixed order, with variable generation lengths. It provides no basis for claiming a general interaction or speedup.

The searches in all four runs failed to hand back the specific official link. The model recovered from the document ID and verified the result by reading it. The new tools had retrieved the right catalog record internally but filtered out its terse abstract. A later correction gives a verified catalog identifier precedence for discovery. The agent must still read the page. An offline replay with identical candidate pools put the exact record first in three of three cases, previously two.

## Release decision and next work

The delivered app includes the shared workbench and file controls, the visible stored-source label, Auto changes, and conservative browser recovery. It preserves the desktop executable, existing inference workers, model files and phone integration. No weights, paid API or rented GPU were used for training. No training took place. Query text for an online search goes to public providers. The personal provider combination must be requalified before commercial distribution. All experiments used public questions, controlled synthetic workspaces and disposable test profiles. The production app was reopened after verification. No physical phone test was run.

Next test the same search question against a fixed complete page, a clipped one, a second checkable source and a genuine access restriction. Measure useful completion, claim support and wasted searches separately. Repeat with different product families, longer mixed-media histories and changing task instructions. Compare the experimental engine with installed native opening reuse on multiple projects. Keep the independent release reserve, higher-precision decision, laptop, D4 and R5 decisions separate.

[Measurement definitions and caveats](studio-engine-kit/runtime-phase2/README.md) · [Live checks](studio-engine-kit/runtime-phase2/live.json) · [Product trial](studio-engine-kit/runtime-phase2/product.json) · [Earlier runtime work](studio-runtime-phase1.md)

Uses RustingStrata by Vasyl Trefilov.
