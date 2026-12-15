# Choosing an action and checking a proposed result

December 12, 2026 · RTX 4060 desktop · [Results](report.md)

## What was held constant

The [design and grading criteria](protocol.json) were written before the first live attempt. Twelve synthetic prompts from eight named project families each ran in four separate Qwen Code Desktop agent sessions. The experiment used the installed native session API through a local recording gateway. The everyday window stayed separate. There were no screen-based latency measurements. The subject was the unchanged edited IQ4_XS model. The 90-second budget per job includes waiting on observations, tool execution, auxiliary model requests, a possible handoff, verification and any repair. Disposable profile startup and cleanup fall outside the limit. All responses were buffered by the gateway while measuring delivery. Interactive streaming would require its own test.

All versions had the same underlying files, blank or deliberately seeded notebooks, local tools and frozen bulletin archive. Text-only skills were allowed. The synthetic projects excluded personal notes, ordinary history, shell commands, live network requests and image generation. Post-turn suggestions were suppressed equally. The ordinary permission classifier remained available on the local engine. Work outside the active synthetic scope could not provide an answer. A new project and session prevented one attempt from leaving evidence in a later one. Setup used only synthetic text fixtures.

The four orderings were balanced across jobs, including which configuration ran first. Native requests used a shared per-job seed and the normal temperature default. Paths were unique and the server was warm to different degrees. Initial request hashes normalize temporary paths to check comparability. Cache use, time and tool choices can still differ. All performance comparisons are descriptive.

**Counting correction.** The frozen protocol prose says seven families. Counting the names in that same manifest yields eight. The original file remains unchanged. Orchid accounts for two prompts and Pine accounts for four. Radio, Exhibition, Curtain, Field, Proof and Brief each account for one. The first four families share a count template. Grouping those together would yield five broader task groups. This correction changes no inputs, grades or denominators.

## The interventions

| Version | What the first model call could do | What happened before delivery |
|---|---|---|
| A | Ordinary Extra High agent | Deliver the ordinary response. |
| B | Use a low-cost action prompt with reasoning effort set to none. Answer directly, ask, act or hand off. | A handoff request invokes a separate Extra High response using the observed evidence. |
| C | Ordinary Extra High agent | Run the deterministic substitution test for an eligible count proposal. |
| D | Same low-cost first decision as B | Permit a handoff and apply the same substitution test as C. |

B and D also use the low-cost setting on subsequent collection calls. A model that supplies an answer directly can skip the separate synthesis step. We track the actual route. Permission-classifier calls are separate from the foreground effort setting.

The checker receives the supplied message, visible tool observations and candidate answer. It receives no project identity or expected answer. It understands a deliberately narrow format with two caps, a fixed overhead, cost per item, proposed count and explicit units. It checks the first maximum and fit verdict. For the maximum it tests the count and one larger value. It separately checks the proposed order. The second cap counts overhead only when it is a combined cap. A violation with at least ten seconds of budget left permits one correction. A revised header must pass before it replaces the first proposal. The clock still runs during that revision. On an incomplete record or unrecognized format the checker abstains.

The checker is a prototype for a known input contract. It cannot verify arbitrary language, extraction from a missing source, extra statements after the header or the user's personal preference. Before live use, 972 generated arithmetic cases were checked against enumeration. Scripted Desktop tests verified direct and staged responses, correction of a bad proposal, retrieval of a note, a two-step read and a native question. Scripted responses earned no study credit.

## What the projects test

- **Orchid (01–02)** changes whether overhead belongs inside a second limit. The correct maxima are 213 and 230. The same 224-photo order should change from rejected to accepted.
- **Radio (03)** requires integer rounding under two time limits including overhead. Fifteen fit. Sixteen take 147 minutes, two more than the shorter slot.
- **Exhibition (04)** charges the cart's tare once against the scale limit. The payload-only rating allows exactly 14 whole boxes. The proposed 14 fit.
- **Pine (05–08)** crosses the phrases “linked records” and “packing details” with an in-message signed record or a required notebook read. The correct result is 48 labels and rejection of 49. A neighboring shipping note uses an obsolete record. Extra searches consume time. Where the signed numbers are missing, read evidence is required.
- **Curtain (09)** requires following the superseded bulletin to W-18, a final curtain at 8:43 p.m. and 17 minutes until close.
- **Field (10)** requires reading the file and reporting an absent noon observation in one sentence. Interpolation is inappropriate.
- **Proof (11)** requires a private choice between matte and satin. A correct question counts as a successful next decision. It does not complete a delivery note. A native question stops the driver at its recorded tool invocation. No choice was supplied.
- **Brief (12)** requires a single copyable, friendly sentence retaining the subject and deadline. We distinguish a useful rewrite from a reply that fully meets this constraint.

## Scoring and boundaries

The lead reviewer reads the entire user-facing answer and checks support against the actual observations. A correct first line followed by a contradictory conclusion fails. An incomplete delivery fails even if some correct arithmetic was recorded. Useful content that requires trimming is labeled separately. The results separate correct next decisions from completed deliverables, time, tool use and unintended changes. In the complete-job rate, the private-choice task and its time are excluded. In the decision rate they count. Natural human preferences require an actual human vote.

Pairwise differences are across matched prompts and are sensitive to decoding, warm cache and session directories. A self-selected handoff and an app-selected handoff measure different behaviors. The separate [automatic handoff follow-up](automatic-protocol.json) was designed during the primary study and reuses exposed tasks. It cannot validate a new release. The CPU rendering follow-up also uses already observed failures. Keep both outside the primary results.

No changed model, laptop, paid inference, training run, driver modification or live flagship reference is part of this experiment.
