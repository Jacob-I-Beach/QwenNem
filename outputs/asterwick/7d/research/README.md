# When should an interrupted assistant save its place?

Teleonomic · Asterwick · Phase 7D · [Research and engineering review](review.md) · [Frozen protocol](protocol.md) · [Every result](scenarios.csv) · [Summary](summary.json)

**On these invented schedules, saving the new job can hurt the old one. Refusing to save the new job can hurt the person who continues it.** Neither policy wins reliably. Before changing a worker, measure both outcomes on the same opening sequence and report who pays for the displacement.

This directory contains a deterministic CPU experiment and a [review of primary evidence](review.md) on computation inside a model, communication, expert routing, memory pressure, skill transfer and stopping. The numerical results below are abstract costs. They do not measure inference speed, usable RAM, answer quality or tenant isolation in any runtime.

## See the decision reverse

Two readers share five units of space. Alpha opens an archive A twice. Beta opens a checklist C, then a catalog B. The archive occupies three units and each helper two. The opening requests are **AACB**. When B arrives, the pool holds A and C and is full.

- **Eager** always stores the new state and evicts least recently used entries until it fits. It discards A for B.
- **Gated** declines a first visit under pressure. A state seen in the previous four requests can still enter. It keeps A and C.
- Each later action uses the same rule. D is a one-unit receipt. Here the capture charge is one per unit of size. Smaller totals win.

| What happens next | Eager cost | Gated cost | Change to alpha | Change to beta | Best cost with hindsight |
|---|---:|---:|---:|---:|---:|
| Return to the archive, ADA | 59 | 44 | −13 | −2 | 42 |
| Stay with the catalog, BDB | 45 | 51 | 0 | +6 | 42 |

In the first row the gate declines captures of B and D. Keeping A also avoids a cold archive read and a third capture. In the second row it must read B cold again before saving it. Each number covers all seven requests. The two policies had exactly the same observable workload before the fifth request.

**An implication of these two rows only.** Suppose those were the only possible continuations and the probability of returning to A were *p*. Gating changes expected total cost by `6 − 21p`, so it helps overall for *p* above 2/7. Beta's own change is `6 − 8p`, requiring *p* above 3/4 to improve. At *p* = 1/2 the group saves 4.5 units while beta loses 2. The probabilities are illustrative. Optimizing only total work can repeatedly disadvantage one reader.

## Reproduce offline

Use Python 3.11 or newer from the repository root. No setup, extra packages, network, model, accelerator or user data are needed. The first command compares reconstructed outputs to the checked-in files. The other two print the paired examples step by step.

```sh
python -I -B -S outputs/asterwick/7d/research/validate.py
python -I -B -S outputs/asterwick/7d/research/validate.py --trace AACBADA beta 5 1
python -I -B -S outputs/asterwick/7d/research/validate.py --trace AACBBDB beta 5 1
```

For the trace, supply a stream from [the grid](protocol.md), helper owner, capacity, then capture charge. The first column is the incoming request. “Retired” means invalidated by a revision or worker change. “Evicted” means displaced to make room. Resident states are listed oldest first. For a separate copy of both output files use `--export NEW_DIRECTORY` with a path that does not yet exist.

## What survived the full grid?

Two orderings of the same opening requests × six continuations × two helper owners × four capacities × three copy prices give **288 schedules**. Each uses all five online policies. “Own” evicts the incoming owner's entries first. “Both” combines this with gated admission. “None” skips every capture. The last request closes the trial, so every policy skips that final capture.

| Policy vs eager | Costs less | Ties | Costs more | Worst increase | Schedules costing alpha more | Schedules costing beta more |
|---|---:|---:|---:|---:|---:|---:|
| Gated | 92 | 156 | 40 | 9 | 10 | 36 |
| Own | 2 | 274 | 12 | 11 | 9 | 3 |
| Both | 92 | 156 | 40 | 9 | 10 | 36 |
| None | 96 | 0 | 192 | 27 | 187 | 62 |

The columns count related cases, with no inference about population frequency. One schedule may harm both owners. The protocol required no higher cost for either owner or the whole job. **Every alternative failed.** At capacity 11 all four storing policies agreed. Even with spare space, the cost of a capture is wasted if the job never returns.

Three useful diagnostics emerged after inspecting the full results.

1. The gate helped in 22 of 48 archive returns and lost none. For catalog pivots it helped in six and lost in 16. Of 48 switches to a second owner of the same archive it lost in 20. Exact isolation can still leave a poor allocation.
2. In four cases the gate reduced total cost and raised one owner's cost. Try `--trace ACABBDB beta 4 1`. Total cost falls from 57 to 49, beta's rises from 23 to 27, and both policies score two hits. Counting hits alone misses both effects.
3. With free captures the gate won 16 cases and lost 18. With the highest copy price, never storing won 86 of 96. Copy cost can reverse the conclusion without changing the requests. Gated and both have the same win counts against eager but different costs in two cells. The difference is visible in [the rows](scenarios.csv).

## What the checks establish

[The validator](validate.py) checks the protocol fingerprint, exact outputs, capacity, accounting, matched prefixes and invalidation scope. It also matches the offline source index to the review's links, without fetching or fact-checking the remote pages. Synthetic negative controls omit the owner, revision or generation from an otherwise identical identity to show the collision each omission permits. A real worker also needs byte-verified state, execution compatibility, live leases and rollback, among other checks. No real data is looked up.

Two algorithms shared the request stream and cost definitions. They agreed on the minimum total cost in all 288 schedules. One propagates the cheapest way to reach every feasible resident set. The other enumerates subsets of intervals between consecutive exact uses. Each interval consumes space until the next hit. Consecutive retained intervals share one capture. This second check works here because superseded identities never return. “Regret” is the online total minus that lower bound. A clairvoyant policy cannot be deployed.

The experiment models whole immutable states with known sizes and sequential requests. The design excludes partial prefix recovery, live readers, transient allocations, worker scheduling, transfer overlap, cancellation and user think time. The gate uses a four-request window and no learned estimator. The test also charges a hit as cheaper than a cold read in every case. A real candidate has to earn even that assumption.

**Next field comparison** — preserve the [7C installed and disabled references](../../7c/README.md), introduce an independent archive and competing project, then branch *after* the same last completed capture decision. Compare return, pivot, owner change, early revision, late revision and cancellation. Record rejected captures, actual evictions, storage pressure and each owner's time to a verified answer. On a failed reservation the active reader and last usable restore point must survive. The [review](review.md) gives the corresponding branch, correctness and hardware tests. No deployed configuration changes follow from these rows.
