# Studio web and context study

[Open the offline explorer](index.html) · [Read the decision](../../studio-runtime-phase2.md) · [Technology review](research.md) · [Plan](protocol.md)

Run `python -I -B -S validate.py` here with Python 3.10 or newer. Keep assertions enabled. No external packages, web connections, model or GPU are needed. The viewer embeds the same reduced data as the validator. Use the controls to inspect disagreement, separate the last 12 cases and change the definition of a search hit.

## What is in the kit

- [Initial 16 queries](jobs.json) and [12 later queries](transfer.json). Each array contains a case name, query, optional domain restriction, accepted hosts separated by a vertical bar, distinguishing terms, a page focus probe and a cohort. The initial 16 include four calibration queries and twelve originally fresh queries. All sixteen became development data before the later batch. No release reserve.
- [Discovery](discovery.json) keeps ranks up to three, host names, truncated URL fingerprints, keyword-hit sets, status, timing and selected body diagnostics. It also retains the first candidate pilot. One hit requires an allowed host or subdomain and all target terms in the same title or combined title and snippet. Match case-insensitively at word boundaries without using the URL. A version does not match a longer dotted number. Punctuation and aliases still affect this metric. If a host appears twice, either result may qualify. URL hashes and keyword sets replace raw snippets. Terms and host lists were specified with each query, the exact grading code was written afterward.
- The body diagnostic selects the first result on an allowed host in the first three, excluding parameterized addresses. It records whether the chosen keyword appears in returned text. It can select a more useful result than the agent would, or a generic homepage that happens to mention the term. The product case demonstrates a misleading positive. No body was retrieved for an absent candidate. The primary score uses all 28 as the denominator.
- [Local checks](checks.json) preserve the 22 paired tool cases, Auto tests and additional catalog replay. A factory profile uses the personal indexes. The deterministic controls replace network responses. Provider outages, an empty index and a wrong edition remain distinguishable.
- [Synthetic prompts](studio-prompts.json), [completed turns](live.json) and [product checks](product.json) record the actual 4060 observations. Runtime names refer to single or repeated protected restoration in the same binary. The Qwen arm uses its native 128K route. The experiment service is separate from the installed UI. One stopped execution is retained outside completed timings. Additional offline checks followed the last hardware runs.
- The validator checks internal consistency at the disclosed boundary. It does not regenerate model answers, verify original web snapshots from hashes, verify private logs or guarantee current index availability. The research repository excludes personal chats, raw search result text, pictures, credentials, app binaries, model files and private product code.

## Reproduction limits

The two search paths were run serially with order alternating by case. The earlier path used the installed tools. The new path changed providers, matching and fallback together. Independent results can change over time. The diagnostic harness placed an endpoint on cooldown after a 202, 403 or 429, with no automated retry through that host. This affected the old DuckDuckGo route. The 28-query pass preceded the later catalog, edition and clipping corrections. A fresh, independent sample remains necessary. All measurements are from a single Windows machine.

Uses RustingStrata by Vasyl Trefilov.
