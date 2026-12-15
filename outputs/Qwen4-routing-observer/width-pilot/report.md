# More experts on the RTX 4060

December 12, 2026 · Qwen4-35B-A3B abliterated UD-IQ4_XS · [Interactive measurements](../explorer.html) · [Observer validation](../report.md)

**Keep eight experts for daily use.** The desktop executed 12 and 16 experts under two weighting rules. Twelve with ordinary weighting is the only configuration that warrants an immediate quality replication. It recovered two sets of requested values and lost one compared with eight in an exploratory reading of 20 short answers. No new checkpoint was needed. No setting in the daily app was changed.

## The pilot

| Routed experts and rule | Exact JSON /20 | Single correct array anywhere /20 | Simple wrapper cleanup¹ /20 | Both prompts in a family correct¹ /10 | Total time | Decode tok/s² |
|---|---:|---:|---:|---:|---:|---:|
| 8 native, opening | 6 | 6 | 12 | 5 | 40.5 s | 33.5 |
| 12 standard | 8 | 8 | **13** | 6 | 44.4 s | 29.4 |
| 12 calibrated | 4 | 7 | 10 | 4 | 49.2 s | 29.1 |
| 16 calibrated | 8 | 8 | 10 | 4 | 50.7 s | 24.8 |
| 16 standard | 8 | 8 | 10 | 5 | 49.8 s | 24.9 |
| 8 native, closing repeat | 6 | 6 | 12 | 5 | 37.4 s | 37.5 |

¹ Post-hoc. The primary contract was an exact JSON array with the requested field order and types. Separate scoring allowed one correct array amid extra text. After seeing the baseline emit equivalent objects, a further diagnostic accepted a surrounding code fence, singleton wrappers and object values in the emitted order. It retained types and rejected duplicate keys, extra values and truncation. This still misses some human-interpretable answers. For example, 16 calibrated put the correct seating order inside a string inside an array. The table keeps that failure. Reading a serialized value inside arbitrary strings would introduce a different rule. No score was selected as a replacement for the original.

² Total generated tokens divided by the summed engine decode time. Each run includes measurement overhead. The full suite includes prefill and all failures. Loading, warm-up and the separate anchor are excluded. These direct-answer timings do not predict Desktop-agent or long-document speeds.

[Original protocol and reference arrays](protocol.json) · [All 120 scored replies](answers.json) · [Paired scorecard](paired.csv) · [Measured results](results.json) · [Wrapper diagnostic](wrapper-audit.json)

### What changed in the answers

- Standard 12 fixed the combined concert limit and the strict date cutoff when ordinary wrappers were allowed. It lost the inventory transfer where the G ledger was gross. The native eight returned 37, 33 and 70. Twelve returned 37, 31 and 68.
- Two of the three strict rescues at 12 were cases where the underlying ordered values were already correct at eight. Only the earlier-date problem was a newly correct value among the three strict wins. One prior strict success became a correct answer in the wrong wrapper.
- The reference-weight adjustment did not consistently help. At 12 it reduced the strict score from eight to four. At 16 the strict count held at eight, but two successes changed in each direction. A tied total hides real regressions.
- No setting earned even the wrapper-cleaned pass on either transfer timetable, Python list evaluation or bin-capacity task. Six common failures are stronger candidates for teaching or executable checks than for sampling the same set of variants repeatedly.
- Across all five distinct settings, an oracle that could always select an existing wrapper-cleaned success would reach 14/20. The combination of eight and standard twelve already contains those 14. The oracle's selection and its cost are unknown. Never report this as an assistant result.

### What goes into teaching

The [development records](development-candidates.json) contain six paired families. They separate the two twelve-expert gains, one native success to preserve, six common failures and three companion controls. I independently calculated each target from the stated limits, dates, transfers, timetable, indexing or capacity rules and compared it with the original answer key. These are diagnostic cases. An output that hit the token limit needs a longer control before drawing conclusions about the student's reasoning. Keep these families out of fresh testing.

The clearest example is the inventory transfer. H has 43 units after returns and G has 27. After transferring six units from H to G, their total must still be 70. A check of that invariant would reject the twelve-expert answer of 68 without knowing the final split. A useful follow-up would ask whether the ordinary student can repair the answer given only a failed invariant, with no correct value supplied.

### Cost at equal output

Every anchor produced the same sequence of 46 tokens. The two eight-expert anchors decoded at 38.6 and 37.5 tokens/s. Standard and calibrated twelve gave 30.2 and 31.0. Standard and calibrated sixteen gave 25.7 and 26.0. The full-suite throughput figures differ because the actual outputs vary in length. The short suite did not recover this speed penalty through shorter generation. Standard twelve generated 340 tokens versus 398 for the opening baseline but still finished later. [Anchor receipts](anchors.json)

The primary strict score yielded 8.9–9.6 correct responses per minute for eight and 10.8 for standard twelve. After the exploratory cleanup, the same runs yielded **17.8–19.2** for eight and **17.6** for twelve. Which path looks better depends on whether the application can reliably deliver values returned inside a different structure. In a real workflow, schema conversion would need to validate field names and meaning. This diagnostic checked value order and types only.

## How the intervention works

Each of the 40 main layers still ranks all 256 routed experts. The shared path stays intact. Standard weighting divides the selected scores by their sum. The calibrated variant divides them by the sum of the top eight, so at one frozen input it preserves the original eight experts' individual coefficients. Extra coefficients then **add** to the routed contribution. This is a different numerical model. It can amplify a poor choice. It is not guaranteed to preserve the output norm.

Both CUDA prefill and decode route through the modified selection function. During greedy target decoding the harness independently reconstructed the selected IDs, device locations and coefficients from the router logits. It verified each row against the live mailbox. The detailed per-row checks cover decode. Full prefill routing was not separately logged. At eight, the new build had to match an earlier release-validated anchor including the router score bytes, selected routes, prefill bytes and token fingerprints. The check passed at both ends. All 20 opening and closing pairs matched on response and numeric fingerprints.

Testing used the same unchanged language GGUF files on an 8 GB RTX 4060. Fixed placement, 630 GPU slots, 8 CPU threads, Q8 cache configured for 135,168 positions, greedy decoding, no speculative drafts and no reasoning mode. Outputs were capped at 64 tokens. The service was restarted between configurations. The order was fixed and the two eight-expert runs bracketed the experiment. One instrumented attempt per configuration and question gives no independent replication across seeds or workload classes. A request asking for a tool call measured selection and formatting only. It did not execute a file operation.

These settings differ from the [community experiment](https://github.com/sgl-project/sglang/issues/57122) on a 96 GB GPU using NVFP4, a different runtime and high reasoning. This is not a reproduction of that benchmark. It is a local engineering screen. The foreground model weights, daily launcher, GPU driver and original served routing remain unchanged.

## Decision

Carry standard twelve into a paired check against eight, using a held-out project group, matched stop conditions, reasoning effort, natural answers and executable grading. Include an eight-expert targeted retry at the same wall budget and an identical renderer for each candidate. Keep normal and fixed placement separate. A gain from a format change belongs to the interface work. A novel, verifiable correction may become a teacher candidate after an independent repeat. Hold k=24 and k=32 until a reliable gain justifies additional cost.

Uses RustingStrata by Vasyl Trefilov. The [research changes](width.patch) are based on release 1.8.0 and covered by the [RustingStrata License 1.0](LICENSE.md).
