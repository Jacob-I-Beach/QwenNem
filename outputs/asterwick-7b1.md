# Asterwick · The cost of a second answer

Teleonomic · Phase 7B.1 · January 1, 2027 · Windows Local on one RTX 4060 with 8 GB VRAM and 32 GB system memory

[Compare the visible replies](asterwick/7b1/index.html) · [Regrade offline](asterwick/7b1/README.md) · [Prior action and memory experiments](asterwick-7bc.md)

A useful answer can still have a questionable quotation. The previous app asked the model to answer again after the first answer had already streamed. A local evidence check now identifies a narrow problem or supplies a bounded list of pages consulted. It can save another model call. It cannot determine automatically whether the rest of an argument follows from a source.

We changed the shared agent and its delivery path. Qwen4-35B-A3B SC117, the RustingStrata worker, the Qwen 128K allocation, the Inkling 64K allocation and the permission model stayed in place. All data below are synthetic. There were no paid calls, preference votes, weight changes or uses of the independent release sample.

## When an answer needs a correction

A scripted provider issued five pairs of outputs and evidence. We ran the installed app, a first candidate, and the corrected build using isolated chat profiles, the bundled Windows service, the actual tool and permission path, and a loopback browser. We forced the same answer if the app asked for another generation. This distinguishes a repeated request from a display problem.

| Situation | Full answer generations before | After | Final behavior |
|---|---:|---:|---|
| Source requested, URL missing | 2 | 1 | Lists the clean address as a page consulted |
| Unsupported direct quotation | 2 | 1 | Marks the wording as unverified |
| Link to an unopened page | 2 | 1 | Identifies the link by position |
| A supported quotation or fact with its URL | 1 | 1 | Leaves the answer alone |
| A strict single value | 1 | 1 | Leaves the number alone |

The first saved answer in each run also survived a reload. We counted actual answer generations at the provider. A reader can see a first draft followed by a revision even when a later view shows a single final message. We do not infer how long duplicate text was visible. An extra note is part of the assistant’s recorded message. It occupies space in the next request but adds no model-generated tokens to the previous receipt. A cancellation test reproduced losing the original text during the short check. The revised test keeps the original once and discards a late note.

**Limits of the intervention.** Only bounded, current-turn public observations can supply evidence. Tool names, ownership, result status and submission boundaries matter. The checker has conservative restrictions on generated links. It leaves exact forms and structured data alone and may issue a separate transient notice. No source URL means no inferred authority. A page listing does not verify a conclusion, and a caveat still leaves the earlier text visible. The independent empty-reply recovery remains. A real correction that needs new facts may still require a separate lookup.

On [80 offline hook cases](asterwick/7b1/checks.json), the original passed 66. The revised Local code passed 80. In the first 75 review checks there were 28 intended problems. The original missed eight, flagged five controls and lost or misread the observation boundary on eight overlapping cases. The revised Local fallback emitted 28 notices, with another three recovery calls reserved for empty visible endings. These are Python checks, separate from the chat exercise.

## Where a limit belongs

“Using only city notices” limits the evidence. “Return only the departure time” limits the output. The old public-research hint fired on adverbs and fragments without that distinction. The shared hint now looks for output instructions, separates quoted examples and explicit scope, and addresses requests for more depth. There is no new minimum or maximum word count.

| Independent AI-authored examples | Original | First evaluation | Complete pairs on first evaluation |
|---|---:|---:|---:|
| 12 development pairs | 11/24 | 24/24 | 12/12 |
| 12 withheld transfer pairs | 9/24 | 20/24 | 8/12 |
| 12 further confirmation pairs | 12/24 | 20/24 | 8/12 |

The first candidate missed three strict requests and one ordinary one on transfer. The ordinary question concerned a length restriction on contest entrants. The second candidate improved ordinary instructions to 12/12 on the new group but missed four strict forms. All 72 pass after inspecting and repairing the misses. That last number describes exposed replay. [Prompts, classifications and fingerprints](asterwick/7b1/classification.json) · [English format rule](asterwick/7b1/format_rule.py)

## What changed in actual model answers?

The [42 direct requests](asterwick/7b1/outputs.json) use six synthetic records. We asked a short question and a more open question about each. In the main study, both original and first-candidate instructions were tested on all 12 questions. A later trial compared two different instructions on the six open requests, followed by six short controls with the shorter reminder. Same Qwen, High, 2,304 generated positions per attempt, preset source observation and no executable tool. All requests were local. The prompts do not approximate the entire app.

On the six short requests, original and candidate each matched **4/6** literal keys. Ignoring a trailing period changed only the candidate to **6/6**. In two cases the original added an unwanted explanation with a source after the answer. The candidate returned one word followed by a period. The relaxed change reflects cleaner delivery. The first answer was already correct in both cases.

| Open requests, six each | Nonempty normal handoff | Exact URL present | Median visible words | Total request time |
|---|---:|---:|---:|---:|
| Installed directions | 6 | 6 | 140.5 | 81.90 s |
| Initial expansion directions | 3 | 3 | 455.5 | 174.78 s |
| Revised scope guidance, exposed replay | 6 | 6 | 562 | 160.12 s |
| Short reminder, exposed replay | 5 | 6 | 640 | 179.15 s |

**The first attempt overshot.** One output was a tool proposal printed in ordinary text. Two reached the allowance, including an empty reply. The later guidance asks for each requested part once and keeps a failed search separate from the absence of a fact. All six open answers finished and included the address. They still took nearly twice as long as the original. The median includes every attempt, including failures. The URL count checks the address anywhere in the response. A normal handoff can be factually wrong.

A signed launch notice allowed members to start at 11:30. Both the original answer and the revised guidance assumed those members had already left by noon. The record did not establish that. A better explanation could state the opening time, distinguish it from a fixed departure and name the one missing condition. The extra detail helped describe uncertainty in other answers, but several expanded beyond what the job warranted. Preserve precise scope detection and avoid a blanket instruction to make every answer longer.

## Native application checks

Each build handled the same three requests with the real Qwen model at High and the local permission path. Our controlled catalog exposes one page. A further search receives an unavailable response. The source fixture deliberately lacks some guidance present in ordinary public search replies. These trials concern behavior with controlled information. They cannot measure live search coverage.

| Job | Installed | Initial update | Final build |
|---|---:|---:|---:|
| One requested number | 44.38 s | 32.13 s | 45.33 s |
| Explain uncertain evidence | 21.36 s | 32.35 s | 29.42 s |
| Assess the active local model | 42.86 s | 30.18 s | 51.59 s |

All three single-field replies were exactly 417. The 110-, 239- and 181-word explanations all preserved the distinction between missing information and proof of no notice. All volunteered an irrelevant opening-hours detail. The initial update also treated the unavailable search as evidence that it found nothing. The final model repeated this mistake. The agent added a visible qualification explaining that the search service was unavailable and the existence of other sources was unknown. That is evidence of a host correction, with the model error retained. The note did not cost another answer generation.

Each self-assessment used the real local receipt. The first candidate said multiple operations had succeeded despite calling only the configuration tool. The revised receipt describes what was actually measured. The later answer distinguished availability from execution and proposed a test varying where evidence occurs in a document. Its conclusion still assigned broader system limitations to weights and precision without a controlled comparison. Do not credit that causal inference.


### Can the same chat support both lengths?

On the final build a volunteer print-shop guide with a requested span of 750–900 words reached **1,038 whitespace-delimited words**. The requested final line appeared. In the same chat the one-sentence follow-up was 25 words. Both ended normally, with no tool calls. The long answer took 52.22 s from submission and the short answer 4.41 s. The follow-up reused 13,621 of 13,693 input positions. The two generations used 1,569 and 54 output tokens including any deliberation. This test rules out a universal 600-word cutoff in the tested route. The requested length was missed. Count adherence, useful coverage and the last visible sentence separately.

[Native summaries](asterwick/7b1/native.json) · [Hook checks](asterwick/7b1/checks.json) · [Rendered outcomes](asterwick/7b1/render.json)

## Decision and next experiment

Keep the targeted Windows Local fixes and the narrower scope instructions. The model and the inference workers are unchanged. Preserve the slower and incomplete attempts. One scripted source, six record families and one length switch cannot establish an overall capability increase. The unchanged baseline already did several tasks well. There was no commercial inference or user ballot. The current desktop bundle emitted a Node 24.13.0 warning about temporary memory in shell checks. Shell performance was not the subject of these trials.

Next, compare two independent interventions. One supplies the model with what was actually opened, observed or unavailable in a small typed record. The other asks for a short, medium or extended answer only through the user's task. Include an explicit word range, a short summary, a genuine need for deeper explanation and an already sufficient answer. Independently vary whether a new source negates a claim, stays silent or confirms it. Test a fixed model and the whole application on disjoint families with matching tool access. Compare the time to a usable first answer, false negative claims, scope, missing qualifications and unnecessary reviews. Recheck Inkling separately before attributing transfer to the model-independent code.

Uses RustingStrata by Vasyl Trefilov.
