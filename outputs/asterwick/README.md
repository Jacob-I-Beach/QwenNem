# Asterwick · Phase 7.0 field notes

**Teleonomic research** · 31 December 2026 · [Decision summary](../asterwick-phase7.md) · [Offline explorer](index.html) · [Architecture and naming](architecture.md) · [Research guide](representations.md) · [Roadmap](../local-AI-master-roadmap.md)

When the model changes, preserve the verified facts and outstanding decisions. When the hardware changes, revisit the experiments whose original limits have moved. When reasoning is expensive, determine which part of the computation supplied the missing information.

## What we did

1. Linked 58 current decisions to the 55 earlier study areas, the 37 Studio reports and all 131 previous roadmap items. These links describe evidence and dependencies. They do not turn each roadmap item into a completed experiment.
2. Recomputed D3 pass criteria from 96 original attempts, split device peaks by phase on six earlier executions, and checked the two Qwen archive-replacement shortfalls. No new desktop inference.
3. Fitted five pairs of tiny encoders and receivers in each of two communication settings. Ran five seeds in each of two recurrent training settings, then a third as an exposed follow-up. These are CPU teaching examples, with no chat model or private records.
4. Compared the evidence with [research on alternatives and counterexamples](representations.md). Preserved an independent release exam, stock laptop validation, D4 and the separate R5 hold. No hosted model or rental charge.

## Communication · what did the receiver recover?

Each record contains four fields with four values each. The sender cannot see the question. Each of four possible fields must be retrievable from one message. Fit on 192 combinations and evaluate all 64 remaining combinations at five seeds. Each paired system uses a 16×8 encoder and an 8×16 readout, 256 learned coefficients. Input facts are resolved by construction. Finding the right fact in a messy source is a separate experiment.

**Known-schema controls.** An exact parser recovered all 256 states in three real encodings. The fixed English template averaged 57 UTF-8 bytes on the evaluation split. Four ASCII digits need 4 bytes and a packed record needs 1. These counts exclude schema and framing. A one-byte alphabet has exactly enough codes for all 256 alternatives. There is no spare code point for unknown or revoked. A real message needs version, scope, presence and evidence metadata.

| Sender and receiver | Payload | Correct fields | Entire records correct |
|---|---:|---:|---:|
| Trained sign code, paired receiver | 1 byte | 1,280/1,280 | 320/320 |
| Trained sign code, different receiver | 1 byte | 1,248/5,120 | 4/1,280 |
| Continuous code, paired receiver | 32 bytes | 1,277/1,280 | 318/320 |
| Continuous code, different receiver | 32 bytes | 1,184/5,120 | 6/1,280 |
| Continuous code, fitted direct translation | 32 bytes per hop | 3,485/5,120 | 275/1,280 |
| Continuous code, through one reference | 32 bytes per hop | 3,068/5,120 | 164/1,280 |

The models have identical architectures and training data but different initializations. Every binary sender used all 256 possible messages. Individually successful conventions did not travel automatically. Zero input recovered 25% of field labels. Substituting a valid record with all four values changed caused paired binary decoders to recover all 1,280 donor fields and none of the original fields. This demonstrates information use in these small systems. It does not show a general language emerged.

### Does a shared reference solve compatibility?

Five systems require 20 direct maps or eight maps to and from one reference. Each affine map has 72 fitted coefficients. The direct route uses one translation, and the shared route uses two for pairs outside the reference. All fits used training combinations only. The reference itself gets the direct route in either comparison. Exclude it at both endpoints to see the cost of the two-hop design.

| 12 non-reference directions | Field score | Whole records | What changed |
|---|---:|---:|---|
| Raw continuous vectors | 659/3,072 · 21.5% | 1/768 | New recipient |
| Direct translation | 2,024/3,072 · 65.9% | 157/768 | +44.4 points |
| Through the shared reference | 1,607/3,072 · 52.3% | 46/768 | +30.9 points |
| Sender's own continuous readout, then canonical byte | 3,063/3,072 | 762/768 | Extra decoding at source |
| Sender's own sign readout, then canonical byte | 3,072/3,072 | 768/768 | Extra decoding at source |

Both learned translations cleared the 20-point interest threshold for fields. Whole-record fidelity stayed poor. Direct field accuracy ranged from 49.2% to 87.1% by pair. The last two rows reuse the paired head's actual predictions three times per non-reference sender and a fixed recipient parser. That control cannot transfer unmodeled uncertainty. It is also cheaper to pack the original input immediately when it already has a known schema.

**Decision.** Use a canonical record for exact responsibilities. Investigate an optional learned channel on ambiguous evidence only if a compact record, source pointer and ordinary text leave a measurable gap. The combination split and aligned receiver swaps test different questions. The 20 directed pairs share five learned systems, not 20 independent deployments.

## Recurrence · why a perfect training result can fail

A pointer has four positions. Commands advance, swap two positions or hold. A shared eight-number state passes through a learned matrix for each action. We trained on all 324 four-operation sequences including their start positions. A deterministic state machine solves every sequence exactly. It should perform this particular operation in production.

| CPU objective | Four operations | Seven operations | Worst seven-step seed | Eight operations |
|---|---:|---:|---:|---:|
| Only the fourth position | 100% | 47.32% | 0.31% | 57.89% |
| Every intermediate position | 100% | 99.47% | 97.63% | 98.65% |
| One terminal label at a cycling length | 100% | 99.56% | 98.15% | 98.25% |

Seven operations give 8,748 exhaustive sequences per seed. Across the same five seeds, a model trained on the fourth position alone ranged from 27 to 8,748 correct. All five had perfect training results. One of those five passed the predeclared state-use test. All five trained with step labels passed. With step labels, clearing the state after four operations gave 25%. Swapping in the state of a different starting position preserved the donor target on 99.47% and the original on 0.09%. The donor assignment permutes the normal test set, so donor accuracy is not an independent sample. Each operation is reversible in this artificial problem.

**Follow-up after inspection.** We held the seed, update count and training examples fixed and cycled which prefix ended each task. This spends fewer transitions per update on average. Its target set over a cycle is the same as the dense recipe. The difference between 99.47% and 99.56% does not establish an accuracy advantage. The result challenges the assumption that every intermediate label has to be applied on every training pass. It does not show that fewer distinct labels were sufficient. The follow-up exactly reproduced all ten original training and seven-step prediction arrays. Try varied completed procedures against dense labels before paying for full traces.

The experiments were registered in [protocol.md](protocol.md) before fitting (commit 2241d2f). The [follow-up](followup.md) was specified alongside the primary results in 1cfc608. No outcome was used to choose seeds. An initial isolated Python invocation could not import NumPy from the user package directory and exited before any fit. The working refit uses the installed library, single-thread CPU settings and the final update. Fit accuracy is separate from useful computation on Asterwick's models.

## When hardware made a difference

[Audit results](audit.json) · [Six reduced sample series](samples.json) · [Original Phase 6](../studio-runtime-phase6.md) · [Original Qwen archive](../studio-cross-app.md) · [D3](../studio-d3.md)

| Matched interrupted job | Time saved | Difference between sampled peaks | Difference after the first response |
|---|---:|---:|---:|
| Long, 12 declarations | 214.105 s | +925 MiB | +219 MiB |
| Long, 10 declarations | 227.837 s | +728 MiB | +353 MiB |
| Short, 10 declarations | 40.933 s | +10 MiB | +10 MiB |

The earlier public bundle kept the overall peaks. We exported only elapsed seconds, whole-device MiB and expert pool resize counts from the six corresponding synthetic lab runs after matching input fingerprints and clocks to those records. Device samples are about three seconds apart. In the long 12-tool comparison the experimental peak was at 42.45 s from launch. The first reply ended around 133.75 s. The later peak for each run is computed against its own boundary. Removing an additional sample interval leaves the same 12-tool later maxima. The samples cannot reveal missed spikes or a per-allocation cause. The experimental worker rebuilt for 27,648 key/value rows. The installed worker rebuilt for 36,864. The timing points to initial allocation as a testable rival to state-copy cost.

The old Qwen fork needed 1,749,678,080 bytes per intermediate state. A 4 GiB pool could hold two such copies with about 759 MiB left if it held nothing else. At two actual denials the shortfalls were 1,027 and 1,080 MiB. Releasing one same-size state would suffice arithmetically. The trace does not establish that a safely retireable copy existed then. Do not evict another project's valid state to meet a timing target. Replacing an old source still requires a fresh read.

In the three primary D3 arms the stored strict counts were 19, 17 and 17 of 32. Dropping only the time condition leaves all three unchanged. For the original, six misses violated only the response contract and four only the route. Ignoring both would score 29/32, which is an intentionally weaker counterfactual grade. The five unnecessary reads common to all three variants include a later seat assignment and an edition governed by a private choice. A faster execution cannot make those recorded decisions correct. This does not simulate a model using extra time to change its strategy.

## Reproduce the evidence

From this directory, run the consistency checks with Python 3.10 or newer using only the standard library.

```sh
python -I -B -S validate.py
```

Open [index.html](index.html) locally for the registry and plots. To reproduce the embedded data from the evidence bundle after a reviewed registry edit, run `python -I -B -S validate.py --refresh-viewer` and inspect the change before committing. No server or model is required. [score.py](score.py) rebuilds the answer keys, validates the exact codecs and grades stored predictions. [audit.py](audit.py) recomputes the historical and follow-up contrasts. Both print JSON. The repository-wide [verification command](https://github.com/Jacob-I-Beach/QwenNem/blob/main/scripts/verify.py) also checks the original studies.

For optional refitting in an environment with NumPy installed, use the commands below on Python 3.11 or newer. They require unused output paths. See [environment and scores](scores.json). Retain each attempt. Different numerical libraries can change training behavior.

```sh
python -P -B pilot.py --out another-fit.json
python -P -B probe.py --out another-probe.json
python -I -B -S validate.py --refit another-fit.json another-probe.json
```

The refit check compares complete prediction streams and run metadata against the supplied files. The second CPU run on the original machine reproduced both files byte for byte. An exact match is a reproducibility check on these fixtures. A mismatched refit is a new observation. Do not substitute a different run for the registered results. The probe requires matching primary predictions before proceeding.

The Windows deployment remains separate. There is no automatic download, engine switch, profile migration, or training on user content.

Uses RustingStrata by Vasyl Trefilov.
