# Local web research · What actually reaches the assistant?

December 16, 2026 · Qwen Code Desktop 0.29.6 · CPU-only investigation

[Open the interactive reader](explorer.html) · [Retrieval receipts](pages.json) · [Search comparison](discovery.json) · [Technical notes](methods.md) · [Verifier](README.md)

**The existing workbench reaches the public web. Its reading tool returns short selections, and the underlying search index can miss an obvious primary page.** The new prototype separates discovery, opening a batch of pages, and inspecting the extracted text. It runs independently from the assistant and has not replaced the active tools. There are no Qwen generations in this study.

## What explains the tool behavior?

The workbench is a local process communicating through MCP. Its normal web search sends public query terms to Bing RSS. It can also consult Crossref for papers and a manufacturer directory for selected phone searches. The search stage filters titles and returns up to six discovery links. A search result is not an opened page. The old document reader requests one HTTPS document, accepts a limited set of text formats up to 2,500,000 bytes, and scores lines against the requested focus. Its return path stops at five passages capped at 600 characters each. Static HTML can lose row relationships, links and distant qualifications. A minified JSON response can become one clipped line.

The built-in [Qwen Code search tool](https://qwenlm.github.io/qwen-code-docs/en/developers/tools/web-search/) expects a compatible service such as DashScope or a supported subscription. A local OpenAI-compatible inference endpoint does not supply that search service. MCP is a supported alternative. The built-in [WebFetch tool](https://qwenlm.github.io/qwen-code-docs/en/developers/tools/web-fetch/) has a different job. It opens a known URL. In the locally customized runtime, its ordinary HTML path asks a helper for excerpts and verifies those excerpts against the fetched text. There are separate paths for preapproved Markdown, long retained text, managed contexts and an extraction failure. Switching the displayed tool name would not guarantee a complete page or better evidence.

We found no general two-tool ceiling in the checked inference parser, application instructions or scheduler. The bundled scheduler has a default concurrency allowance of ten for eligible actions. Concurrency is not a request to generate ten calls. The existing workbench does not advertise read-only annotations and its standard input loop dispatches one request at a time. The number of links found, calls proposed together, simultaneous downloads and distinct sources supporting an answer are four different quantities. A behavioral cause for choosing a particular group size needs a separate model experiment.

## Live retrieval

One live tool request opened six independent public documents with up to four downloads in flight. All six produced addressable text. The local harness then traversed 3,148 ordered blocks in 97 window reads, without missing or duplicating a block number. It reopened every tested URL from the temporary cache. A separate multi-query operation returned eight leads and opened three distinct documents. The six-document opening took about 1.68 seconds in a single run. This excludes the subsequent window checks. No model timing or answer accuracy is implied.

| Public material | Characters returned by one old focused read | Characters in the new local index | Indexed blocks |
|---|---:|---:|---:|
| [Python iterators](https://docs.python.org/3/library/itertools.html) | 1,983 | 41,123 | 249 |
| [W3C table tutorial](https://www.w3.org/WAI/tutorials/tables/irregular/) | 1,406 | 8,542 | 154 |
| [JSON specification](https://www.rfc-editor.org/rfc/rfc8259.txt) | 1,035 | 28,351 | 34 |
| [Package metadata](https://pypi.org/pypi/packaging/json) | 600 | 125,021 | 2,078 |
| [Attention paper](https://arxiv.org/abs/1706.03762) | Unsupported content | 39,693 | 66 |
| [HTTP Retry-After documentation](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After) | 291 | 10,723 | 567 |

The two columns measure different things. The older reader could retrieve a different set of passages on a later request. The new service stores the extracted text locally and returns a limited preview, then requested ranges. Indexed lengths include structural labels such as JSON paths and table headings. The two readers fetched independent copies of the pages. Live pages can change. The new path verified one actual cell beneath a two-tier heading on the W3C page, then followed a real outbound page reference. It explicitly warned on an unresolved MDN table. Coverage of indexed text cannot prove coverage of rendered visuals or understanding by an assistant.

## Finding the right page

Against the same captured Bing feed for each query, the old lookup put the selected target in the first six links on **1 of 12** queries. With specialized directories, the staged search found **9 of 12**. That is eight additional hits. All nine hits belong to three deliberately supported families, Python documentation, W3C accessibility guides and numbered RFCs. The three broader targets, MDN, a Tokyo government source and a NASA page, remained absent. The score does not establish general web-search quality.

The first eight examples informed development and four similar searches were added afterwards. We did not train a model or construct an independent search benchmark. The target check is location only. For the Tokyo case it accepts the designated domain or a subdomain. [Queries, target rules and ranks](discovery.json)

A subsequent [citation traversal](citation-example.json) addressed one observed miss. With a shorter Mariner 10 query and an explicit NASA domain filter, the candidate used an encyclopedia article as a link index, opened the [NASA mission page](https://science.nasa.gov/mission/mariner-10/) via its exact returned reference and found 15 blocks mentioning Mercury. We excluded that follow-up from the 12-query table. Explicit provider selection and stronger broad-web discovery remain open.

## What to compare next

Once model use is available, give the ordinary and candidate tool sets the same unmodified checkpoint, sampling profile, budgets and fresh tasks. Use one frozen set of pages for fair reading and a separate live set for discovery. Include a task where one source is enough, one requiring multiple independent sources, a later exception, conflicting dates, a redirected page, a broken primary link and an answer that cannot be established. Vary the number of calls needed separately from the number of sources. Count exact claims with supporting page locations, meaningful omissions, newly obtained evidence, duplicates, time, tool overhead, interventions and overconfident conclusions. Test an explicitly requested batch of three against spontaneous grouping.

Keep the ordinary profile unchanged until the candidate actually improves supported handoffs. R5 remains paused. No paid provider or GPU was used here.
