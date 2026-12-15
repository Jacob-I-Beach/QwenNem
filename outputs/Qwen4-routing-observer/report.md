# Observing Qwen’s router without widening it

December 12, 2026 · [Interactive dashboard](explorer.html) · [Live width comparison](width-pilot/report.md) · [Verification receipts](verification.json)

**The observer passed the fixed-placement controls.** On ten short text prompts, the research executable produced the same visible replies as the released engine within each drafting condition. Capturing the scores did not change any compared next-token score fingerprints or the selected expert records in the instrumented controls. A separate follow-up then executed 12 and 16 experts on the same desktop. **Keep eight as the daily setting.**

## What was measured

The earlier [routing replay](../Qwen4-routing-research/replay.md) had access only to the selected eight experts per layer. The new observer copies the pre-normalization scores for all 256 experts after the stock route consumes them. It reads a separate buffer after the target forward pass and leaves expert selection, the shared expert and weight files unchanged. A separate CPU implementation sorts the scores, reconstructs the router probabilities, and checks the eight selected IDs, order and normalized coefficients against the real CPU/GPU mailbox data.

The observer targets greedy decode in a separate localhost service. It does not collect private chat prompts or photos. The initial output prediction belongs to prefill. We saved a hash of the initial vocabulary scores and compared the corresponding data between instrumented modes. The per-layer expert analysis starts with the first subsequent target prediction. Draft-only candidates and un-emitted EOS decisions are excluded from the statistical summaries. All eligible observed decisions are checked for consistency.

| Control | No drafting | One-token drafting |
|---|---:|---:|
| Matched requests | 80 | 80 |
| GPU expert slots in the comparison | 630 | 625 |
| Verified committed layer decisions, both repeats | 37,120 | 36,080 |
| Layer decisions for statistics, one repeat | 18,560 | 18,040 |
| Selected expert set / order mismatches | 0 / 0 | 0 / 0 |
| Largest absolute weight error | 1.32 × 10⁻⁷ | 1.55 × 10⁻⁷ |
| Byte-identical score captures across repeats | 10/10 | 10/10 |
| Positions with rank 9 at least 95% of rank 8, counted per layer | 79.4% | 79.0% |
| Rank 9 at least 99% of rank 8 | 28.2% | 27.9% |

Each condition crossed the same ten prompts with four observation levels and two orders. The levels were the released executable, a rebuild with observation off, observation of the original top eight and logit fingerprints, and those measurements plus the full 256-score copy. The stock binary exposes final text, timing and token counts only. Internal parity compares only the two traced levels. Reverse-order repeats are controls, not additional independent questions. The absolute error threshold was 0.00001. An exact score tie at the cutoff occurred in the no-draft trace and repeated with the same order.

Two matched lighting questions reached the 112-token cap. Their emitted prefixes are valid for numerical controls. They do not demonstrate successful delivery. The 135,168-position allocation did not require a 128K input. Normal adaptive placement, long prompts, sampled generation and tools still require separate verification.

[Protocol](protocol.json) · [Without drafting](measurements-mtp0.json) · [With drafting](measurements-mtp1.json) · [Per-task table](per-task.csv) · [Per-layer table](per-layer.csv)

## How much can adding more experts change the computation?

At the same local hidden state, let M(k) be the probability mass of the k highest scores before the selected experts are renormalized. With drafting off, the median M(12)/M(8) was 1.351 and M(16)/M(8) was 1.674. With drafting on they were 1.350 and 1.672.

For 16 ordinary experts at the observed no-draft inputs, each of the original eight coefficients would therefore typically shrink to about **60%** of its prior value. Keeping the eight-expert denominator instead preserves those local coefficients and adds the rest. It makes the total coefficient sum about **1.67** at the median. This does not imply that the vector norm increases by 67% or that the additional experts are correct. Once the first layer changes, the inputs to later layers can change. The [separate pilot](width-pilot/report.md) tests real widened execution.

In this fixed, deliberately small GPU placement, only about 5.9% of experts ranked 9–16 were resident without drafting. A hypothetical full-width change at the frozen inputs would add about 301 nonresident expert selections per generated position. This is a count of selections. It is not a direct measure of physical transfers or the daily adaptive cache.

## Did the earlier layer ranking transfer?

The [previous offline experiment](../Qwen4-routing-research/experiments.md) proposed reducing 16 layers to six selections, keeping 20 at eight and increasing four to sixteen. The masks were chosen before scores beyond the eighth expert were available. Applying the two historical masks to the new prompts yielded the following comparisons after averaging each task equally.

- The proposed layers to narrow would remove roughly **4.5–4.9% less selected mass relative to randomly chosen layers** across the two placements and drafting conditions. The direction held on all ten prompts. This is a small relative advantage on a proxy.
- The four layers proposed for widening had only **2.5–3.0% more additional relative mass** than the all-layer average. The direction held on seven or eight of ten prompts, depending on the mask.
- The largest measured additional mass was concentrated in layers 22, 23 and 17 under both drafting settings, using zero-based numbering. The previously proposed recipient sets had no overlap with these three. Choosing the strongest donors did not identify the best recipients reliably.

The historical predictor is more useful for screening reductions than for selecting expansion sites on this tiny sample. The next causal test should compare at equal cost against randomly selected layers and actual single-layer sensitivity. The mixed schedule was not executed.

## What repeated and what did not

Within a fixed condition, all observed replies repeated. Across the two successful drafting conditions, five visible texts differed. These configurations also had different slot counts, so they cannot isolate the effect of drafting. A previous incomplete block with drafting on and 645 slots also differed on five prompts from the final 625-slot baseline. Its 20 recorded requests are excluded from the 160 matched requests. A disk-space check stopped that block before its instrumented measurements. After cleanup the full drafting-on comparison ran from scratch. [Restart record](restart.json)

The ordinary service was temporarily unloaded only while idle. Its restoration was verified on the original Q8 service with the original context capacity. The research binaries are separate. No training, GPU unlock or new checkpoint download was performed.

The offline research kit *(separate artifact)* includes a standard Python verifier for the exported receipts, response grades and repeat checks. Run `python -I -B -S recheck.py` from the extracted folder. Full inference requires the original local environment and model. The [development cases](width-pilot/development-candidates.json) preserve each lesson and its contrasting example.

Uses RustingStrata by Vasyl Trefilov. [Observer patch](observer.patch) · [License](LICENSE.md) · [Project roadmap](../local-AI-master-roadmap.md)
