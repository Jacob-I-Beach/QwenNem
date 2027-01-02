# Which interrupted job should keep its place?

Phase 7D · Asterwick · Diagnostic protocol v1

Written before the simulator and first run. This is a local design freeze, without external registration. Record this file's SHA-256 in the validator. Keep every cell, including ties. This is a search for counterexamples on invented data, without measured time, model state, fitted parameters or observed user frequencies. All units are abstract integers. No capacity represents a particular machine.

## Choice and predictions

When another task asks to park a checkpoint in a full pool, should the runtime decline a first visit, change which existing job gives up space, both, or neither? Compare online policies on the same request stream. **Prediction** — declining first visits will sometimes protect a return to the original archive but hurt a switch to a newly active helper. Selecting victims from the incoming owner's entries first will sometimes protect the initial archive and can also cost more altogether. At ample capacity the four storing policies must agree.

Call a direction robust on this grid only if it never increases total cost or either owner's cost versus eager LRU, strictly helps somewhere, preserves all identities and respects every capacity. If the ordering reverses, preserve a paired witness with an identical history through the fourth request and different next requests. Record any counterexamples. Even a robust ordering here would only justify a future real replay.

## Fixed workload

Start empty. Each letter requests one exact resumable boundary. There is no partial credit for a matching suffix. The identity consists of owner, document, revision and worker generation. This stands in for all bytes and execution metadata needed for an exact match. All scopes are synthetic.

| Letter | Document | Owner | Revision | Size | Cold cost |
|---|---|---|---:|---:|---:|
| A | archive | alpha | 1 | 3 | 12 |
| B | catalog | helper | 1 | 2 | 8 |
| C | checklist | helper | 1 | 2 | 7 |
| D | receipt | alpha | 1 | 1 | 3 |
| a | archive | alpha | 2 | 3 | 12 |
| X | archive | beta | 1 | 3 | 12 |
| G | archive | alpha | 1 | 3 | 12 |

Workers start in generation 1. The first G starts generation 2 and invalidates the entire old worker before lookup. Later requests use generation 2. On the first a, retire the prior revision for that owner and document before lookup. X uses the same archive as A with a distinct owner. Alpha's state can coexist with beta's, but can never serve beta. No old version is requested again. An invalidation is separate from a pressure eviction.

- Prefixes are `AACB` and `ACAB`. Only order changes. Append each of `ADA` (return), `BDB` (pivot), `CDC` (checklist), `aDa` (edit), `XDX` (different owner), `GDG` (new worker).
- Set helper owner to alpha, then beta. Cross these streams with capacity 4, 5, 8, 11 and capture cost per unit 0, 1, 3. That gives 288 seven-request scenarios per policy. All are stress cases, with no sampling model.
- A miss pays cold cost. A hit pays one cost unit per unit of checkpoint size. On each miss up to and including request six the runtime may store that exact state at the specified per-unit capture cost. The last request closes the exercise, with no capture for any policy. A hit updates recency without rewriting. Account cost to the requesting owner. Miss handling and storage are sequential. No copy scratch space, bandwidth overlap, active leases, effects or rollback operations are modeled.

## Policies and checks

Cross two binary choices. **Admission** is eager, or gated only when a capture would exceed capacity. A gated admission under pressure requires the incoming exact identity to have appeared among the previous four requests, hits or misses. **Eviction** is global least recently used (LRU), or first the incoming owner's least recently used entries and then the others in LRU order. Stop once the object fits. This is a soft preference and offers no reserved space. Never evict for a declined capture. No online policy sees the suffix when processing the prefix.

Include never store and a hindsight lower bound. For the bound, at each request consider either declining storage or retaining the request plus any subset of previously resident valid entries that fits. Free eviction is permitted, no anticipatory reads. Minimize total cost, without a fairness objective. Check its answers against independent exhaustive capture decisions on at least one small case. The bound cannot cost more than any online policy. It is unavailable to a deployment.

Record cost, owner cost, hits, captures, pressure evictions, invalidations, declined captures under pressure, peak occupied units and regret relative to the bound. Preserve per-suffix and aggregate win/tie/loss counts against eager LRU, worst regressions and a human-readable trace facility. Check ordering independence through request four, zero cross-identity hits, maximal-capacity equivalence and no invalidation charged as eviction. A deliberately incomplete identity check should accept the wrong owner, revision and worker in separate negative controls. No actual state is read or sent.
