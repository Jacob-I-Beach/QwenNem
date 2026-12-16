# What makes a better teacher for R3?

A model qualifies through a verified solution that the student can learn from, compared on the same task and source environment. A higher benchmark score is grounds for an audition. A verified student failure that another model repairs is a more useful unit for this project. The most important test is still the student's performance on new projects after the teacher is withdrawn.

## Who actually participated

The connected [DeepSeek account](https://api-docs.deepseek.com/quick_start/pricing/) exposed the official Pro and Flash aliases. We tested both at high effort. The [December 14 release notes](https://api-docs.deepseek.com/updates/) describe a substantial update to Flash. We make no assumption that Pro wins every category. The [official platform agreement, section 4.2](https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html), addresses training and distillation subject to the applicable terms. Neither API weights nor internal activations were available.

The local CPU comparisons used Q5_K_M copies of [Qwen3-4B-Instruct-2507](https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF) and [Ministral-3-3B-Instruct-2512](https://huggingface.co/unsloth/Ministral-3-3B-Instruct-2512-GGUF). The local and hosted generation settings differ. The following numbers describe an intentionally narrow source and value contract, with 64 questions across only 32 families.

| Teacher | One correct call and exact value | Unique strict passes among these four | Starting query demonstrations used |
|---|---:|---:|---:|
| DeepSeek V4 Pro | 35 | 1 | 13 |
| DeepSeek Flash | 27 | 0 | 13 |
| Qwen3 4B | 35 | 3 | 13 |
| Ministral 3B | 47 | 12 | 12 |

The union covers 57 of 64 questions. A demonstration also needs a usable query. We removed unsupported dates, incomplete subject terms and a memory-capacity search that asked for a price. We selected 51 original queries from the four teachers and wrote 13 checked reference queries. Rotation among accepted demonstrations encouraged coverage. The numbers are neither a learned teacher ranking nor an optimal mixture. The student target values are canonical answers from the synthetic records. This is supervised learning from approved actions and outcomes. The contrast with final-only learning cannot identify which teacher contributed any transfer gain.

## What happened to more active teachers?

The first round stopped before execution when the assistant proposed several actions together. This made it useful for collecting unambiguous one-call paths but unfavorable to parallel work. In a new round with up to five actual searches in a single group, Pro reached 23/32 versus its earlier 16/32 on those subjects and Flash reached 22/32 versus 15/32. Nine Pro successes and ten Flash successes involved several calls. The second round also used a new sample and a different generation cap. Pro and Flash followed a user change correctly on 11/16 and 12/16 separate revisions. The initial table is not a general-purpose intelligence ranking. See [strict and parallel responses by ID](auditions.json) and the [review](teacher-review.json).

## Better candidates and a fair next audition

- [Kimi K3.1 Pro](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) is a candidate for conflicting sources, synthesis and long projects. Published evidence discusses different harnesses and model revisions. Verify the actual endpoint and permitted use separately from the [weight license](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/main/LICENSE).
- [Qwen4-Max](https://www.alibabacloud.com/help/en/model-studio/qwen4-max) is a candidate for a same-family benchmark with high and extra-high effort. The [Model Studio section of the international terms](https://www.alibabacloud.com/help/en/legal/latest/alibaba-cloud-international-website-product-terms-of-service-v-3-8-0) includes a restriction on using outputs for competing products or services without permission. Confirm the intended use under the serving agreement before admitting training examples.
- For a subsequent DeepSeek comparison, audition high versus maximum effort on the same difficult cases. Greater output length earns no credit without better verified work. Keep wall time, limits, cost and unanswered cases visible.

No Kimi or Qwen4-Max request was made. No additional provider connection is required to review any result here.

Next, use unfamiliar projects that the untouched student demonstrably fails. Fork each teacher from the actual observation before the student's mistake. Include a direct student retry, a verified reference, reversed evidence order, a changed user request and plausible unrelated evidence. Grade each step against authoritative records and allow legitimate parallel calls. Preserve student-only solutions as retention checks. Compare single-teacher and multi-teacher updates at matched training-token and compute budgets on different held-out families.

## What stayed local

The only hosted inputs were new synthetic development prompts, function schemas, matching synthetic records and their own necessary API conversation history. No user's documents or existing chats were used for teacher requests. The service did not receive the transfer cases, model weights or activation captures. The public record contains code, task inputs, checksums and scores but no keys, provider transcripts or raw emitted reasoning. A provider's reasoning field is not a measurement of an activation.

The [recorded counts](auditions.json) cover 360 billable completion requests. The peak-price estimate uses reported input, cache-hit and generated-token counts. Actual account charges may differ due to billing time, discounts and cache pricing. The usage prediction and observed balance deltas are distinct.

Uses RustingStrata by Vasyl Trefilov.
