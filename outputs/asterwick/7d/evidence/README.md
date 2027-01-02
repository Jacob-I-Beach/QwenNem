# Which edition supports this number?

Asterwick 7D · An offline decision library for publisher evidence

**Two records can have the same publisher, subject and character range yet support different answers.** In one survey, acting on the first matching primary row got four of eight checks wrong. Using the edition in force and the complete row got all eight right. These eight checks rearrange two figures from one report. They measure sensitivity to presentation order.

[Design](protocol.md) · [Library](evidence.py) · [All cases](cases.py) · [Worked example](demo.py) · [Tests](validate.py)

From this folder, run Python 3.11 or newer. Both commands work offline with the standard library and write no results.

```sh
python -I -B -S demo.py
python -I -B -S validate.py
```

## A real revision under a misleading date

Pew's article still has February 25 in its address. The publisher describes a May 26 update applying new survey weights. The two estimates below refer to a single 2016 survey wave. The changes between editions cannot establish a change in public behavior. [Pew’s edition notice](https://www.pewresearch.org/journalism/2016/02/25/seven-in-ten-reddit-users-get-news-on-the-site/)

| Question | [Original PDF, page 4](https://www.pewresearch.org/wp-content/uploads/sites/8/2016/02/PJ_2016.02.25_Reddit_FINAL.pdf#page=4) | [Reweighted PDF, page 4](https://www.pewresearch.org/journalism/wp-content/uploads/sites/8/2016/05/PJ_2016.05.26_Reddit_Final_Update.pdf#page=4) |
|---|---:|---:|
| What share of US adults reported using Reddit? | 7% | 4% |
| Among adult users of Reddit in the US, what share got news on it? | 78% | 70% |

The study uses a manual transcription of those four numbers with new field labels. It contains no article bodies. The second record occupies `[50,121)` in **each normalized transcription**. Those offsets cannot locate text in the PDF. A reference also carries the publication date, supplied URL, physical locator and a digest of the record, owner and provenance. In the demo, 70% paired with the old reference fails even though the number is right for May. Supplying the updated reference passes.

Each question is asked as of April 30 and May 26, with both orders of the two editions. The intentionally weak control selects the first primary row with the right entity and metric. It succeeds whenever the desired edition comes first. The versioned policy checks an explicit replacement edge and effective date. Removing that edge leaves a conflict. This comparison uses known edition metadata and complete normalized readings. It does not test discovery or isolate the effect of the individual fields.

## What a reader can test

The [26 invented decisions](cases.py) form 13 exposed pairs across textiles, weather, film, rail and gallery records. All matched the authored state, action, value and target. The [validator](validate.py) also checks each of the 71 possible single-character omissions from the decisive survey record. Each withholds the claim and requests the missing range. A fully delivered target row is enough when another row is missing and no additional check is needed.

| Observation | Next step |
|---|---|
| Two rail lines share the requested name | Ask which line. An available page cannot settle the user's intent. |
| A primary record agrees with its reprint | Count one origin. Seek a second origin only if needed. |
| A matching lead gives a specific warning about a settled figure | Open that supplied lead. If blocked, qualify the result. A neutral extra link can wait. |
| Two current primary records give 18 and 25 seconds | Report both with citations. A third vote for 18 cannot resolve the disagreement. |
| A request has no known target | Suggest discovery if untried. Preserve an empty search, provider failure or spent budget as a limit. Never manufacture a URL. |
| An item has no matching row | Withhold a negative unless it is explicit or every named positive roster is attested complete, fully read and in scope. State absence only from those rosters. |

**A retained failure.** The synthetic west gallery list includes Jade. A faulty extractor drops Jade and labels the shorter list complete. The library concludes Jade is absent from the two rosters. Its citations pass the internal coverage check while the independently supplied truth check fails. Removing the erroneous completeness flag changes the result to `report_limits`. For an ordinary web page, leave `complete_list` false. Even a fully delivered excerpt set says nothing about rows lost upstream.

## Integration contract

1. **At the reader.** Keep [7B's navigation leads](../../7bc/methods.md) separate from reads. Supply `Source` objects only from recorded addresses. Assign authority for this question, publisher, underlying origin and effective dates outside the assistant. Distinct URLs can represent the same origin. A verified `replaces` link retires an older edition even if the new body is inaccessible. A newer date alone has no such power.
2. **At extraction.** Map a confirmed table cell and its required labels to the normalized two-line format below. Retain the physical locator. Record exclusive ends in `Source.rows` and only delivered text in `Window(start, text)`. Positions are Unicode code points from zero. They refer to the host's stable normalized representation. Complete records can span adjacent or consistent overlapping windows. Never reconstruct unseen labels from the question or a snippet. Unsupported formats stay outside this prototype.
3. **Before another operation.** Call `decide(question, graph, reads=1)`. A matching `focus` is an externally visible topic hint. A `challenge` is a visible reason to doubt the current answer. Neither supplies a value. The result proposes one step, its reason, any source key and the first missing range when applicable. The host must check availability, permissions, remaining budget and the current locator mapping. A normalized range is not an HTTP byte range. No request runs here.
4. **After an interruption.** Store `pointer = graph.compact(question)` and keep `digest(pointer)` separately at the host. Pass both to `current_graph.resume(question, pointer, expected_digest=saved_digest)`. Keep earlier receipts immutable and include newly observed ones. The procedure recomputes the decision, including disagreements, against current evidence. A missing or changed receipt, different owner, changed goal or unknown schema requires a fresh check. A digest alone cannot establish trust. Tests cover two serialized pointer handoffs. Real model compaction remains untested.
5. **At delivery.** Feed a proposed structured `Draft` and the recomputed decision to `grade`. Inspect agreement with optional external truth, strength and scope, required citation coverage and each reference's validity separately. A stale, repeated, guessed or unrelated reference fails even alongside good citations. Without an external key, factual correctness is unknown. Calibration here asks if the stated strength is allowed. There is no probability estimate or free-text entailment judge.

```text
period|column|base|unit
entity|metric|value
```

Both lines end in LF. Values are exact decimal strings, or `yes` and `no` for unit `boolean`. Fields cannot contain pipes or control characters. There is no automatic unit conversion, fuzzy entity match or semantic equivalence between field names. The host supplies the claim, aliases, eligible publishers, minimum independent origins and any named register. A table normalized under a wrong heading can still fool this checker.

## Why these tests

The [earlier 12-publisher trial](../../7bc/methods.md) delivered the supporting passage in nine direct controls and none via the two discovery routes. This study starts downstream of that gap. The [7C handoff test](../../7c/handoff.md) motivates rechecking host facts after interruption. The same separation applies here to retrieved text, claims and permission to fetch more. See [roadmap items 7–9, 68, 137 and 139–141](../../../local-AI-master-roadmap.md).

Three design precedents informed the tests. FEVEROUS treats structured material as evidence alongside prose, which motivates preserving the data label with the value. [FEVEROUS shared task](https://aclanthology.org/2021.fever-1.1/) ALCE separates coverage from irrelevant citations. Here one useful citation cannot conceal an extra unsupported link. [ALCE, section 3.3](https://aclanthology.org/2023.emnlp-main.398/) W3C warns that positional selectors can break after a resource changes. The citation binds the range to a particular representation. [Web Annotation Data Model, text positions](https://www.w3.org/TR/annotation-model/#text-position-selector)

A future live trial should replay matched reader results with and without the checks, hide adjudicated facts from the decision path and charge every additional read. Score corrected and lost answers, unnecessary reads, valid citations, unresolved conflicts and user-visible delay separately. This kit changes no installed reader, model, prompt, permission, or network behavior.
