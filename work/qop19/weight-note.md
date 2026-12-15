## What the weight experiment actually taught the student

I fitted two small, reversible changes to one shared projection in block 39 of the existing checkpoint. The **decision** objective tried to separate the supported answer from its alternative. The **opening** objective tried to put either allowed answer word ahead of an unrelated opening token. I also exported their combination, an unchanged copy of the tensor and a randomized change of nearly identical magnitude. The daily model uses none of these overlays.

The fit used 64 synthetic questions in 32 opposing pairs across eight templates. A second implementation checked the answer labels from the rendered text. The follow-up tests changed topics, framing and, separately, the answer code. Each update used two low-rank factors with 20,480 coefficients, for 40,960 combined. The combined change had a norm equal to 1.77% of the target matrix norm. This was a local, approximate supervised fit with a frozen router. I made no full-precision model download, cloud training run or preference update.

### Learning versus first-token behavior

| Native one-position measurement | Unchanged | Combined edit |
|---|---:|---:|
| Training questions with correct ranking between Yes and No | 50/64 | 55/64 |
| Training questions where the top token was either allowed word | 43/64 | 63/64 |
| Training questions where the top token was the correct word | 37/64 | 55/64 |
| Training pairs with the right ranking on both sides | 21/32 | 24/32 |
| Separate development questions with correct ranking | 12/16 | 12/16 |
| Separate development questions with the correct word on top | 8/16 | 12/16 |

The unmodified and unchanged-overlay measurements were identical. The two-choice training loss fell from 0.417 to 0.275 when we ran the exported combination on the training set. Thirteen of the 20 newly correct first tokens came from prompts whose two-choice ranking was already correct. Seven others switched from wrong to right, and two previously correct first tokens became wrong. On the 16 development questions, every new top-token success came from an already correct ranking. These measurements say what happened at one position in the instrumented reader. Full free responses have a separate score.

### Transfer to four other subjects

The fixed-placement comparison held memory, hints and answer time limits constant. The 32 questions cover ceramics, source independence, freight constraints and French translation. Each pair changes one material condition. An alternate format reuses eight of those pairs. The 16 unrelated retention checks are additional tasks. The two unmodified references matched on every one of the 64 free responses and all first-score fingerprints.

| Configuration at fixed placement | New answers /32 | Both sides /16 | Alternate code /16 | Retention /16 |
|---|---:|---:|---:|---:|
| Original | 26 | 10 | 13 | 14 |
| Byte-identical overlay | 26 | 10 | 13 | 14 |
| Decision only | 24 | 8 | 13 | 15 |
| Opening only | 25 | 9 | 14 | 14 |
| Combined | 23 | 7 | 14 | 14 |
| Randomized direction | 25 | 9 | 13 | 15 |

All primary responses finished naturally. The unchanged model and combined edit both generated exactly 32 answer tokens on those 32 questions. Timing was 27.51 versus 27.58 seconds. Giving the model room for a longer answer cannot explain these primary misses.

**The combined edit repaired none of the original six errors in that comparison.** All three additional errors changed a correct Yes into No. Two were variants of an independent-witness case. The third said that a ferry with a 16-tonne inclusive limit could take 15 tonnes of cargo plus one tonne for the crew and equipment. The total is exactly permissible. The original accepted that conclusion and the edited version rejected it. This small pattern suggests testing polarity and agreement bias in a new family. Three observations cannot establish a general bias.

The extra alternate-code delivery was a case in which the baseline had started with the right letter and continued into an explanation until the cap. The edited response delivered the letter alone. The grade records that as an improvement in delivery.

### Do the losses depend on memory?

| Placement | Unchanged overlay | Combined edit | Result on 16 pairs |
|---|---:|---:|---|
| Fixed numerical preload | 26/32 | 23/32 | 10 → 7 |
| Numerical preload and project reset | 26/32 | 23/32 | 10 → 7 |
| Continuous adaptation, empty profile, reversed order | 25/32 | 25/32 | 9 → 9 |

For these short questions the reset setting made zero swaps during measured requests. All 64 responses for each tested variant matched its respective fixed-placement run. This agreement is a control and adds no independent evidence about extensive adaptation.

The continuous versions made 1,614 and 1,473 swaps including the primer. Here the combined edit fixed one ceramics answer and spoiled one independent-witness answer. The second witness case, **words-citation-21**, was the one primary loss shared across all three comparisons. The gains on the alternate format and retention group were two each under continuous adaptation. Histories diverged between processes, and every scored request began with different expert placement between the two variants. Compare these as deployed trajectories. Fixed placement gives cleaner evidence of what changed due to weights alone.

The declared replication screen required at least three additional correct answers, two more fully solved pairs, a win over the randomized control and limited supplemental losses. The combined edit failed. It stays out of the daily app.

### What survived rounding

The two unrounded objectives were designed to have different jobs. The actual exported changes had a measured cosine similarity of about 0.0105. This is close to orthogonal in tensor space. They can still affect the same answer.

The difference between the jointly rounded combined update and the sum of the two individually rounded updates measured 41.3% of the combined update norm. Applied to the observed training features, that relative difference was 10.9%. In the local decision-margin approximation it was 7.4%, with no predicted training ranking flips from this difference alone. These are measurements on three different representations. A large tensor difference does not by itself establish a consequential behavioral difference. The next fit should test the actual exported model at each step where precision or data selection might change the conclusion.

Learned factors and export checks *(separate artifact)* · Native training replay *(separate artifact)* · Opening and decision changes *(separate artifact)* · Rounding *(separate artifact)* · Scored generations *(separate artifact)* · All 640 trials *(separate artifact)*
