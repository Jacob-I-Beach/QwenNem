**Closed on December 13, 2026.** The [six replays and audit](report.md) are complete. The pause notes below are retained as a historical record.

# Paused checkpoint — December 10, 2026

**The research GPU is free for Rocket League.** The supplementary replay worker and the temporary Rocket League observer have exited. The research listener on port 18287 is closed and the study has released its GPU lease. the user ordinary Qwen service and chats were left open. Nothing is scheduled to resume automatically.

## Results already saved

- Both exact-base Q8 candidates are trained, exported and frozen. The decision-point and final-answer arms each used 59 fitting cases and the same 424 supervised positions and 108 optimizer steps. Full source shard hashes and export checks are saved. [Frozen candidates](candidates-lock.json) · [Training audit](training-audit.json)
- All **24 held-out Desktop attempts** are saved, along with their actual file states. The arm-blinded review of all 24 is recorded. The current primary counts are **5/8 unchanged, 5/8 final-answer teaching and 4/8 decision-point teaching**. The original daily model stays selected. [Checkpoint with file fingerprints](paused-checkpoint.json)
- All **39 behavioral controls** are saved, including four hard questions, eight next-action controls and one cold 131,072-token task for each arm. Hard reasoning scored **3/4, 4/4 and 3/4** in the same order. Every arm recovered all three long-context codes in order. The separate public and development likelihood checks also finished.
- The additional replication reserve still contains two untouched project families. The four families already used in this transfer evaluation remain evaluation material. [Study design](study-lock.json)

## Exact point to resume

The supplementary six-run test revisits the two previously exposed release-manifest jobs. **Two final-answer replay receipts exist.** Their timing is provisional because the user used ordinary Qwen during the final replays. The unchanged-model replay was interrupted after simultaneous ordinary and research inference was detected. There is no accepted unchanged or decision-point replay receipt yet. The research worker was stopped deliberately so that the user own request could continue.

When the user resumes, compare the two existing replay windows against ordinary Qwen’s **request timing metadata only**. Preserve any overlapping or unverifiable attempt with its reason and repeat it on an idle GPU. Check the timestamps of the earlier scored blocks if the operational record suggests contention began earlier. Then run the remaining unchanged and decision-point replays, starting from fresh synthetic workspaces. The experiment can continue from the frozen tensors and saved receipts. Training, the blind review and the 128K controls are complete.

The operational files are in \`work/qwen4-supervision\`. The held-out runs are in \`runs/\`, control outputs in \`control-runs/\`, and provisional replays in \`scope-rehearsal/\`. \`blind-review.json\` contains the 24 reviewer decisions. \`supplementary-conflict.json\` identifies the interrupted arm, and \`game-presence.jsonl\` contains only process-presence samples from after the gaming question. The final comparison package, replay audit and roadmap recommendation are pending until those supplementary checks are reconciled. [Experimental methods](methods.md)
