# A real weight update on the RTX 4060

**Keep the original SC117 model as the daily default.** Student R1 is a working, reversible candidate on the same desktop. It improved next-token predictions on development examples. On new projects it completed five of eight native assistant jobs versus the original's six, and tied on the four unaided prompts. The training and export path works. This particular update did not earn promotion.

Double-click **Local Qwen Student R1** on the Windows desktop or Try Trained Qwen Desktop *(separate artifact)*. If the regular app is already open, select **Local Qwen student R1** for a new chat while the candidate launcher is running. If you launch it with Desktop closed, the candidate profile is selected automatically. The original is available via **Local Qwen Code Desktop**. The candidate has a loopback-only model endpoint on port 18187. The ordinary endpoint is on port 8097. The launcher releases the ordinary GPU allocation, runs the candidate, and restores the original model on normal exit. Both the actual native candidate window and restoration were checked on this PC. Weight package *(separate artifact)* · [Starting weights and hashes](lineage.json) · [Native launcher verification](native-launch-check.json)

## The result that matters for daily work

| Outcome | Original | Student R1 |
|---|---:|---:|
| Complete raw, no-tools answers on four self-contained projects | 2/4 | 2/4 |
| Complete native Desktop jobs on all eight projects | 6/8 | 5/8 |
| Time spent across the eight app jobs | 314.2 s | 379.3 s |
| Complete app jobs per actual minute | 1.15 | 0.79 |
| App tool actions | 25 | 39 |
| Public checker calls | 2 | 17 |
| Cold 131,072-token retention control, clearance codes in the requested order | 3/3 | 3/3 |
| Total time on that one retention prompt | 201.2 s | 196.3 s |

The candidate gained zero new complete jobs and lost the mechanical-flag timing problem. The original returned the correct tick list in 33.6 seconds. R1 made 15 checker calls on that project, including 11 finite-grid probes, and reached the 90-second limit. Ten of its checks returned errors. Both versions delivered both coding repairs. On the trade/invariant job both agents also created an unrequested answer file. The independent reading credited the valid route and invariant inside their replies while retaining the delivery failures. This is a poor case for teaching another model that every failed job was a missing mathematical fact. [Per-project results](transfer-results.json) · [Independent blinded reading](blind-review.json)

An independent Codex reviewer judged 24 anonymous observations without the model identities. With code correctness supplied by the WASI executor, that review reproduced the whole-task totals. It gave substantive credit for the correct tick array embedded in one raw answer and for the valid trade argument in both agent answers. Both raw coding replies presented usable source and spoke as though the file had been saved; the raw condition had no file tools. The raw measure gives credit for the code itself. This illustrates why future training should keep claims about executed actions distinct from source-code correctness.

Each model saw the same eight newly authored projects in fresh native Qwen Code Desktop sessions on the 4060. Each domain contributed two projects, with one starting under each weight condition across the paired order. For the agent trials both versions received the same project files and public checker. High thinking was capped at 768 tokens per call inside a 2,048-token output cap, with 90 seconds per job. The raw trials used direct answering, no tools and a 1,024-token cap. The candidate was frozen before the exam was opened. The four raw prompts are a subset of the eight projects. An unchanged 128K archive was used separately to test retention. It was an existing fixture and the clearance-code check measures a narrow piece of long-context behavior. One timing pair cannot establish that the candidate is faster. Session verification *(separate artifact)* · [Split audit](split-audit.json) · Evidence and reproduction files *(separate artifact)*

## What changed in the model

The trainable starting point was the exact installed, abliterated two-shard UD-IQ4_XS model. We trained a rank-four change to its final hyper-connection mixing matrix, `output_hc_up.weight`. This layer helps combine the model's four final hidden streams before vocabulary prediction. The update has **33,792 trainable coefficients**. The exported 8,192 × 256 tensor occupies **2,228,224 bytes** in the original Q8_0 layout. The native engine binds that tensor while reading all other weights from the original GGUFs. We did not reconstruct or download a full BF16 student. The original and both image-model file sets were independently hashed after the trials. [Weight fingerprints](lineage.json) · [Frozen candidate](candidate-lock.json)

The RTX 4060 produced the actual frozen features and base logits on teacher-forced examples. A local NumPy AdamW optimizer fitted the two factors on CPU. Training used the leading 32 base alternatives, the desired token, the end token and an eligible foil at its divergence. The approximation retained the other vocabulary probability mass at its baseline value and used an original-distribution anchor. Both the first token and end-of-answer were included. We verified the derivative numerically and reconstructed the native mixer output. Binding an unchanged copy of the target tensor reproduced the recorded features, sampled logits and normalization values byte for byte on ten calibration positions. This procedure trains one internal layer; it cannot establish what a multi-layer adapter or full fine-tune would do. [Training receipt](training.json) · [No-op calibration](identity-check.json)

The training set contributed **1,676 supervised token positions**. On **551 positions from 37 development-validation examples**, the actual quantized native model's family-balanced mean negative log likelihood improved from **1.8400 to 1.4382**. Desired tokens ranked first at **412/551** positions before and **427/551** after. In particular, end-of-answer rose from **25/37 to 31/37**, while first-answer-token accuracy stayed at **4/37**. The full-scale export won among the three nonzero development scales. The validation set helped select epoch and scale, so the separate project exam determines the transfer verdict. [Native validation](native-validation.json) · [Token-position diagnostics](development-diagnostics.json)

## The personalized data, public replay and teachers

| Source of supervision | Train | Development validation |
|---|---:|---:|
| New examples patterned on the student's mistakes in handoff, corrections, tools, reasoning, coding and steering | 60 | 25 |
| GSM8K arithmetic, USGS observations, BLS source judgment and When2Call | 32 | 8 |
| SciQ science | 8 | 2 |
| Independently checked published math finals from DeepSeek-R1 and QwQ-32B via NVIDIA OpenMathReasoning | 4 | 2 |
| **Total** | **104** | **37** |

The two named open teachers each supplied two training targets and one validation target. Their published final answers were extracted, the prompts were rewritten locally, and the answers were independently checked. Their full checkpoints were not loaded. This pilot estimates the effect of the **combined** mixture; it does not rank individual teachers. The personalized set includes observed file/ZIP results and incorrect alternatives. Those alternatives are synthetic supervision, not votes by the user. The SciQ slice is attributed **CC BY-NC 3.0** and was used here for personal noncommercial research. Each row's source and the dataset-specific notices travel with the actual teaching data *(separate artifact)*. [NVIDIA release](https://huggingface.co/datasets/nvidia/OpenMathReasoning/blob/d3d08664755704f422af97d43a7ff0ded4bd95df/README.md) · [SciQ release](https://huggingface.co/datasets/allenai/sciq/blob/2c94ad3e1aafab77146f384e23536f97a4849815/README.md)

## Next research decision

Use these eight exam projects as regressions and reserve entirely new families for the next transfer claim. Grow the personalized data now around decisions the student actually reaches. One priority is a pair of states after a tool result: in one the observation settles the task; in the other a flawed expression or incomplete finite search calls for a different method. Include real tool errors, valid recoveries and examples where more checking costs time. Keep the broader public replay for skill retention. A useful next comparison is verified response-only training versus correction at these actual decision points, with fresh projects, a fixed app, a fixed clock and an unaided check.

For RLHF, the offline preference ballot *(separate artifact)* lets the user compare the actual anonymous app outputs. Correctness and file integrity retain separate mathematical or execution grades. The ballot collects the judgments that can vary by user, including useful initiative, explanations and acceptable handoffs. No reinforcement learning or human-preference optimization was applied in this release. No paid GPU rental or hosted teacher inference was used.
