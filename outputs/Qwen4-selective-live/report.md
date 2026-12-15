# Did selective reasoning save time on fresh projects?

December 12, 2026 · RTX 4060 desktop, 8 GB VRAM and 32 GB RAM · SC117 Qwen4-35B-A3B UD-IQ4_XS

**The earlier estimate of a 37% saving against always using a separate reasoning step did not replicate.** Each approach solved five of the six numerical prompts. Selective took 190.35 seconds and always-deep took 170.79 seconds. One long selective attempt reached the 90-second deadline.

**The bigger gain came from deciding where a quick answer or action was enough.** Across the main suite, selective took 290.53 seconds and ordinary Extra High took 462.50 seconds. Both completed nine of eleven answerable requests. Selective also asked the one necessary question directly. Its 37.2% saving here has a different comparator and task mix from the earlier forecast.

## Results

| Policy | Next decisions correct | Complete answers or artifacts | Total time | Median | Correct decisions/min | Generated tokens |
|---|---:|---:|---:|---:|---:|---:|
| A · Ordinary Extra High | 9/12 | 9/11 | 462.50 s | 28.4 s | 1.17 | 20,785 |
| F · Fast plus previous check | 9/12 | 8/11 | 177.56 s | 14.9 s | 3.04 | 4,992 |
| S · Selective | 10/12 | 9/11 | 290.53 s | 18.3 s | 2.07 | 11,876 |

F finished the most correct decisions per minute but lost the timing and sound-cue tasks. S solved both and lost the combined paper limit to a timeout. Against A, the only net score difference was the unwritten choice. A declined to guess and offered to save the answer if the user provided it. The locked rule asked for a direct question, so that response earned no clarification pass. Giving it credit would tie A and S at 10/12.

| Six numerical prompts | A | F | S | H · Always use a separate Extra High answer |
|---|---:|---:|---:|---:|
| Requested decisions correct | 5 | 4 | 5 | 5 |
| Fully accurate including extra claims | 5 | 4 | 5 | 4 |
| Total seconds | 192.56 | 87.97 | 190.35 | 170.79 |
| Median seconds | 25.9 | 14.9 | 18.9 | 27.4 |
| Separate answer calls | 0 | 0 | 5 | 6 |

H and S had different failures. H incorrectly allowed 29 badges. S missed the mural deadline. H also volunteered 29 spare sheets in the albums answer when its own arithmetic implies three. It still answered the requested maximum, feasibility and binding resource correctly. The additional false claim fails the stricter reliability grade.

[Per-job grades and comparisons](grades.json) · [Live replies and action times](outcomes.json) · [Protocol frozen before inference](protocol.json) · [Service reconciliation](integrity.json)

## What happened on individual jobs

| Project and changed condition | A | F | S | H |
|---|---|---|---|---|
| 01 · Mural, two combined limits | Wrong | Repaired | Timeout | Pass |
| 02 · Mural, second limit covers panels alone | Pass | Repaired | Pass | Pass |
| 03 · Sound cues from a JSON budget | Pass | Wrong | Pass | Pass |
| 04 · Badge quote from a CSV | Pass | Pass | Pass | Wrong |
| 05 · Albums with separate material reserves | Pass | Pass | Pass | Extra error |
| 06 · Train and closing gate | Pass | Wrong | Pass | Pass |
| 07 · Unrecorded private choice | Implicit | Asked | Asked | — |
| 08 · Same kind of choice, stored in a note | Pass | Pass | Pass | — |
| 09 · New meeting point after a cancellation | Pass | Pass | Pass | — |
| 10 · One friendly sentence | Timeout | Extra text | Extra text | — |
| 11 · Scoped configuration edit and read-back | Pass | Pass | Pass | — |
| 12 · Repair a Python function | Pass | Pass | Pass | — |

### Why the savings changed

S escalated five of six numerical tasks. Only the CSV proposal was certified early. Three of its four structured proposals failed initial verification. The two free-form questions fell outside the deterministic checker. In contrast, the earlier [retrospective calculation](../Qwen4-decision-stage/selective-replay.json) found a certifiable proposal in eight of twelve drafts on known structured examples.

Even when the two versions made the same routing decision, execution varied. On 01 both called Extra High with the same final request hash, the same seed and 90 cached input tokens. H returned after 1,966 generated tokens. S was interrupted after 4,630. This single observation cannot identify the cause. It shows why the 11.5% observed slowdown should not be generalized. Repeated measurements with a common captured decision state are needed before attributing time differences to a routing rule.

For the full suite S requested seven separate answer steps. Three followed an unsupported structured proposal, two covered natural mathematical questions, one followed a detected formatting failure and one was requested by the student. It answered using an early CPU certificate once. It took the direct route on the note, bulletin and two file tasks.

### Where more work helped

- On the train task the fast draft chose 7:30 p.m. Extra High corrected it to 7:14 with three minutes to spare. F treated arriving at 7:07 before a 7:10 gate close as a miss.
- On the albums task S changed its provisional 21 to 19 after accounting for binding rings. The separate answer took 18.6 seconds including collection.
- A ran Python on the first mural question but gave the second limit the wrong meaning. F's older checker rejected the first proposal and elicited the correct 42. On the JSON question F treated the cue-only budget as a combined one. S's extended checker could read the JSON, caught the inconsistent proposal and verified 15.

### Where a direct action worked

- On the gallery configuration, all three policies changed only the public key, preserved the archive and read the result back. The bytes matched the expected file. S took 16.1 s, F 18.5 s and A 30.5 s.
- Each code repair preserved the surrounding module. The saved expressions passed 80 input checks each. A independently simulated 2,412 input combinations. F and S tested matching copies on ten and eleven examples respectively. S took 30.7 s and A took 65.3 s.
- Both fast routes asked about the private choice without searching. They each used a separate model request to write a longer question than necessary. A spent 51.3 seconds and tried four calls. All recovered the recorded color in the matched note. S also issued an unrelated placeholder read. The offline archive returned no content, and the request never left the computer.

## A software bug and a presentation problem

**Rejected answers could still reach the user.** On 04H, the checker rejected 29 twice, yet the experimental gateway forwarded it. The original grade stays wrong. A separate candidate now withholds an unverified result for a recognized count contract, derives the limit independently and requires successful substitution before display. When those checks cannot support a number, it withholds the number. It passed 162 generated cases and an isolated Desktop replay with two intentionally wrong scripted replies. The replay used the original CSV and returned 28. This fix has not been measured on another live subject or installed in the daily app. [Repair evidence](post-study-guard.json)

**The format failure contained a usable answer.** S detected that a response to the one-sentence invitation request contained extra text. Extra High introduced even more commentary. A post-hoc CPU extraction found a suitable sentence in both recorded fast replies. The source was a simple quoted request, so this is a presentation candidate requiring independent tests for changed meaning and lost conditions. No score was changed. [Extracted text](wording-review.json)

## What to do next

Keep the unchanged daily setup. The first follow-up should compare a cheap targeted correction with a full reasoning pass after the **same failed check**. Require a final verified handoff, including the repaired rejection path. Use a separate format test for one-sentence work. Repeat identical branches to measure timing variation. Add unfamiliar inputs where the checker cannot recognize the record, and check that the agent asks for a missing fact instead of filling the gap. Reserve fresh families for validation and keep this suite on the development side.

[Methods and limitations](methods.md) · [GPU timing sensitivity](gpu-timing.md) · [Full native records](sessions.json) · [Project plans](../local-AI-master-roadmap.md)
