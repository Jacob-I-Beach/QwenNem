# Which part of the model carried the requested source?

[Matched prompts](probe-plan.json) · [Intervention plan](patch-plan.json) · [State interventions](patches.json) · [Numerical checks](diagnostic.json)

A wrong value in the final answer can arise at several stages. Qwen may look in the wrong place, fail to notice that an earlier answer is obsolete, or find two values and use the one from the wrong source. Even a correct value may never reach the user if the model opens a new search. An observation about the visible reasoning text does not by itself locate the cause.

## A deliberately small intervention

Twelve invented subjects had a local and public record, each containing a different digit. We reversed the order of the records, exchanged the digits between records and changed which one the question requested. This gives 96 prompts from twelve subjects. Each authority pair had exactly one changed token, 15 positions from the end of the rendered prompt.

We captured four residual streams after block 35 of the deployed model. This is upstream of every R3 and R4 weight change. For each intervention, the upper four blocks recomputed the answer in the higher-precision training path with the R3 increment applied. The outcome is the requested digit’s logit minus the opposing digit’s logit at the first generated position. This probe does not require an actual action and never grades a complete answer.

For one preselected pair per subject, each request was the donor for the other. We replaced different parts of one sequence with the matching positions from the other. Both directions count as interventions on one pair.

| Replacement after block 35 | Preference switches /24 | Average decrease in requested digit margin |
|---|---:|---:|
| Unchanged repeat | 0 | 0.00 |
| All tokens preceding the changed source word | 0 | 0.00 |
| Only the changed word | 0 | 0.01 |
| Tokens between that word and the last position | 11 | 12.03 |
| Only the last position | 13 | 12.35 |
| All positions except the last | 11 | 12.08 |
| Complete opposite request | 24 | 24.43 |

The figures support a narrow conclusion. By block 35 the single instruction had already altered later states. Replacing only its original position left those differences intact. Replacing later positions could reverse the output. The effects overlap. Adding the two switch counts cannot tell us how much intelligence resides in each position. Nor does the result establish what caused a particular error in ordinary use.

At this boundary, the earlier-word and unchanged controls did not shift any measured margin. In the 96 reconstructed R3 prompts, the correct digit ranked first regardless of order. Its mean lead was 11.98 when its record appeared first and 12.52 when it appeared last. That is a useful ceiling control. The digit task is much easier than interpreting two conflicting reports after an agent has performed several operations.

## A tempting but incorrect shortcut

The original native model opened with the correct digit 57 of 96 times, and R3 did so 96 times. We checked both weights through both execution paths. [Control results](path-control.json)

| Weights | Native | BF16 upper path |
|---|---:|---:|
| Original SC117 | 57 | 58 |
| R3 | 96 | 96 |

All the remaining original openings were the Markdown bold marker, token 332. No original opening selected the wrong digit. These first-token measurements do not establish a gain of 39 correct answers. The control separated a formatting effect from a possible numerical precision effect.

One preliminary BF16 control process yielded during a conflicting reload attempt. The guard ended the process before any scored result was admitted. The successful repeat ran on its own after native capture finished. The completed comparisons used the exact same token IDs.

## Implication for teaching

Contrast questions on the same records, then record orders for the same question, then the meanings of those records. A quote is not an invoice. A saved site is not proof that an observation occurred there. The separate [evidence sufficiency test](ambiguity-plan.json) asks the same question with those distinctions intact. In future experiments, vary the location of the instruction and the cue-to-answer distance independently, and measure the first answer-bearing position even when formatting precedes it.

The study borrows the idea of reversing supporting information from [Lost in the Middle](https://arxiv.org/abs/2307.03172). This test is short and offers no new long-context estimate.

Uses RustingStrata by Vasyl Trefilov.
