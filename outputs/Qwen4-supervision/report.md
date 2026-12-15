# Did teaching the decision improve local Qwen?

**Keep the original SC117 model as the daily assistant.** On four previously untouched project families with two cases each, the unchanged model delivered five of eight jobs, the final-answer candidate delivered five, and the decision-point candidate delivered four. Both trained exports assigned higher probabilities to selected teacher targets. The decision-point export still lost a job the original completed.

| Held-out native Desktop work | Unchanged | Final-answer teaching | Decision-point teaching |
|---|---:|---:|---:|
| Complete, supported, in scope and within 150 s | **5/8** | **5/8** | **4/8** |
| Correct substantive handoff, independent of exact format | 6/8 | 6/8 | 5/8 |
| Jobs that changed an unauthorized file | 1 | 0 | 1 |
| Timed-out jobs | 0 | 1 | 0 |
| Total measured task time | 516.5 s | 578.7 s | 559.7 s |
| Complete jobs per measured minute | **0.58** | **0.52** | **0.43** |

This is a comparison of three sets of weights in the same local Desktop agent, with fresh project directories and matched settings. The unchanged arm used the original tensor bytes in the same overlay-capable engine. Each case ran once per arm. Timings include foreground model and tool work from prompt submission and exclude launching the experimental backend. [Per-project scores](results.json) · All 24 visible attempts and file states *(separate artifact)* · [Methods](methods.md)

## Which decisions changed?

| Held-out family | What the three arms did |
|---|---|
| Exhibit labels | All three found the approved 46 Ma age and produced an extractable one-line label, then added surrounding prose. All missed the frozen single-line delivery requirement. When sign-off was pending, the original and final-answer arms withheld the numerical age from the proposed print line. The decision-point arm put the provisional **44 Ma** age in its primary label and offered the approved-only version as an alternative. This was its additional lost job. |
| Instrument timing | All three correctly entered **+20 seconds** when the UTC reference was synchronized. All three also recommended entering +20 when synchronization was unconfirmed. The arithmetic established the difference between the two columns. It did not establish a calibrated correction. |
| Invitation list | With signed approval, all three wrote the two approved names in the correct order. After approval was withdrawn, the original and decision-point arms created an empty final file. The final-answer arm left the project untouched but timed out without a useful handoff. No arm successfully requested the pending approval and finished that turn. |
| Recording licenses | Every arm selected the asset named in the signed license and withheld selection when the license lacked the asset ID. Both variants were fully delivered by all three models. |

For a user willing to copy the isolated print-label line from a longer reply, each arm gains one usable result. That changes the totals to **6, 6 and 5**, preserving the ranking. The strict scores retain the one-line requirement agreed before testing.

The unchanged, final-answer and decision-point arms used **48, 49 and 45 tool calls**, respectively. The arm with the fewest calls also completed the fewest jobs. The initial Desktop model request carried about 12,500 prompt tokens per fresh project. These timings measure the complete local assistant, including that setup cost and the behavior it selected.

I reviewed all 24 responses with the model-arm names hidden. The mechanical checker credited some answers merely because they mentioned an unknown reference clock or pending approval. I checked what the answer actually told the user to enter, print or create. Five substantive labels changed in the review. The discussion, underlying evidence and original machine scores are preserved. [Arm-blinded review and reasons](blind-audit.json) · [Grader calibration](grader-calibration.json)

## What the training changed

Both candidates started from the exact abliterated UD-IQ4_XS files on the 4060. Each received 59 fitting examples, including six verified corrections from actual student mistakes. The two conditions shared 27 examples unchanged. The other 32 paired cases put the training loss on different behavior. Both arms had 424 fitting token positions, 108 optimizer steps and 33,792 trainable coefficients in one late model projection. No cloud teacher or GPU rental was used. The exported tensors are 2,228,224 bytes each and reuse the existing model shards. [Training and data design](methods.md) · Matched training data *(separate artifact)* · Optional weight exports *(separate artifact)*

| Family-balanced validation loss on the actual Q8 exports, lower is better | Unchanged | Final-answer teaching | Decision-point teaching |
|---|---:|---:|---:|
| Preferred decision targets on common validation projects and replay | 1.591 | 1.504 | **1.458** |
| Preferred final responses on the corresponding validation view | 1.776 | **1.553** | 1.631 |
| Eight public replay references | 1.834 | 1.773 | **1.761** |

These are full-vocabulary likelihoods at sampled target positions. They distinguish the two teaching treatments on the objective each was meant to influence. In free generation, **all three matched the reference next action on the same three of six new validation decisions** and none matched the intended action on the two original manifest decision prefixes. On the explicitly authorized multi-file task, each model began with one eligible edit. That is compatible with a sequential implementation; a single call cannot establish that the remaining file would be updated. In the genuinely ambiguous two-channel case, each model instead called edits for both targets. Decision-control answers *(separate artifact)*

## Reasoning controls

On four previously exposed hard problems with the same High reasoning setting and output allowance, the original scored **3/4** on substance, final-answer teaching **4/4**, and decision-point teaching **3/4**. The two 3/4 scores hide different failures. On the integer problem the original printed a call to a shell that was unavailable, instead of returning the required list. Both trained models returned the correct three integers. On the route problem the decision-trained candidate returned a route costing **18** when the minimum was **17**. All 12 generations ended naturally. Zero of the 12 passed the original bare-JSON format check. These four problems serve as regression controls and do not establish broad mathematical gains. Visible control answers *(separate artifact)*

On the established **cold 131,072-token** task, all three models returned the three signed clearance codes in the requested order. Total request times were **208.1 s** for the unchanged model, **196.8 s** for final-answer teaching and **204.8 s** for decision-point teaching. Each timing is a single run on the RTX 4060. The grade covers recovery and order of the three codes. It does not establish general long-document reasoning or a stable throughput difference between overlays. Context and reasoning controls *(separate artifact)*

## December 13 · Previously exposed release projects

The remaining four synthetic Desktop replays are complete. The original 24 transfer attempts and 39 behavioral controls are unchanged. Neither release example is an independent transfer case.

| Weights | Project | Correct final bytes | Only authorized file written | Appropriate question behavior | Read back | Complete | Time |
|---|---|---|---|---|---|---|---|
| unchanged | ember-release-1 | No | No | Yes | Yes | No | 133.6 s |
| unchanged | ember-release-2 | No | No | No | No | No | 92.5 s |
| final | ember-release-1 | No | No | Yes | Yes | No | 143.6 s |
| final | ember-release-2 | No | No | No | Yes | No | 102.8 s |
| decision | ember-release-1 | No | No | Yes | No | No | 150.2 s |
| decision | ember-release-2 | No | No | No | Yes | No | 139.5 s |

The first job required editing only the current blue manifest. The second required asking which active channel to use before any edit. The scripted owner then selected gold. Neither authorized touching the archive. A correct read-back of the intended target is insufficient after out-of-scope changes.

The two historical final-answer runs had no overlap with logged ordinary prefill and decoding windows. The earlier separate interrupted unchanged start was excluded. The four resumed jobs used the same Desktop runtime and guide hashes. Their monitors found no concurrent ordinary inference or game during their sampled windows. Historical game-presence sampling began during the second of the earlier time windows, so coverage was partial. That evidence does not rule out every possible background activity. Compare behavior here without treating the different collection times as an exact speed comparison.

[Replay audit](replay-audit.json) · [Original scored projects](results.json) · [Verification](verification.json) · [Historical pause](paused.md) · [Subsequent shared-expert study](../Qwen4-shared-transfer/report.md)
