# Which operation can still change the answer?

A page can be about the right subject and the wrong edition. Two highly relevant pages can disagree. A correction can appear far below a convincing paragraph. Each case needs a different action. This study treats locating a passage, establishing its authority, interpreting it and completing the turn as separate results.

## Retrieval and relevance

| Evidence | Decision in this experiment |
|---|---|
| [Dense Passage Retrieval](https://arxiv.org/abs/2004.04906) and [BEIR](https://arxiv.org/abs/2104.08663) offer complementary evidence on learned retrieval and domain transfer. | Preserve the existing lexical reader as the control. Use different subjects for the second sample. Compare actual returned text and coverage as well as rank. |
| The [Sentence Transformers guide](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html) describes using a cheaper first pass and scoring selected question-passage pairs jointly. | Run the two steps on the CPU. Retain the lexical leader and check a comparison where a corrective paragraph competes with strong matches. |
| [Self-RAG](https://arxiv.org/abs/2310.11511), [Corrective RAG](https://arxiv.org/abs/2401.15884) and [Adaptive-RAG](https://arxiv.org/abs/2403.14403) investigate when to retrieve or reconsider evidence. | Test a transparent workbench policy before any learning. Distinguish a new source, a new block, a revised document and a failed query. No reproduction of the papers' training algorithms is claimed. |
| [FActScore](https://arxiv.org/abs/2305.14251) separates factual claims. [ALCE](https://aclanthology.org/2023.emnlp-main.398/) assesses text quality and citation quality separately. | Check the controlling fact, scope, missing evidence and attribution separately. A syntactically valid URL or a similarity score cannot establish entailment. |
| [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) examines how evidence position affects its use. | Add unrelated paragraphs at deterministic positions, compare the text actually sent, and keep a separate measure of the model's interpretation. |
| [Search-R1](https://arxiv.org/abs/2503.09516) explores learning to interact with a search engine. | Only consider student training after diagnosing what remained wrong with the decisive evidence in view. Log the first actionable error, opposite premise and retention control separately. |

## Local execution

The sentence model is [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41). The worker normalizes masked sums, equivalent to normalizing masked means for nonempty sequences. The second is [MS MARCO MiniLM L6 v2](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2/tree/233902d25c440f23af6f7d6e94d2946bac0bee0a). Each uses a revision-pinned AVX2 ONNX export and tokenizer. The two graphs total 46,247,505 bytes. Both run with the CPU provider, limited threads and spinning disabled. The models and tokenizer files are checked before use. The execution choices follow [ONNX Runtime's threading controls](https://onnxruntime.ai/docs/performance/tune-performance/threading.html). These are English relevance models. Their scores are uncalibrated signals for selecting text.

For local focused prose reads, Studio tries a bounded complete short-page return before running a model. It checks size including headings, leaves room for metadata, and preserves ordinary navigation. The lexical stage can inspect all extracted blocks. At most 144 blocks enter semantic matching. Larger pages supply a mix of lexical candidates and positions sampled across the page. The joint scorer looks at up to 16 dense candidates plus the first eight inputs, with overlap removed. Scoring uses truncated copies. The reader delivers the original selected text, with its block IDs, and keeps an explicit route to other blocks.

The local helper receives bounded text through a pipe. If busy, missing, invalid or too slow, the reader falls back to keywords. It holds no permanent index or background model. Public searches still send authorized terms to configured providers. Existing access restrictions, local-only work, source provenance and provider terms apply. No general-purpose Internet crawler or alternate route around a denied request was added.

## Judgment and stopping

An empty result does not disprove the existence of a source. A result list is a set of leads. A stored or clipped passage cannot verify a hidden suffix. A reworded query with the same leads earns no new corroboration. A change of edition, a genuinely different source or new blocks can justify more work. A changed page can invalidate an earlier quote. The revision check uses the newest returned version for explicit current questions and preserves historical comparisons. It is a narrow provenance control, with no general claim verifier.

After three misses within a closely defined search strategy, repeated requests return a local receipt. A new source or real progress can reopen the route. The managed client checks two consecutive completed batches containing only matching stalled receipts before removing one search operation for a single decision. A new user message, another operation, a valid sibling, a different strategy or incomplete tool data breaks the pattern. Changes to search wording can still escape this rule. The workbench and client have separate tests. A cap on all reasoning would have hidden both hard problems and late corrections.

## Recovery

The trial retains one volatile checkpoint for the current serialized, text-only Inkling 64K worker. It requires exact task ownership, revision, generation, token prefix and compatible local buffer layout. The old limits are 24,576 positions and 640 MiB. The experiment allows 49,152 positions and 960 MiB. Both arms require at least 2 GiB of free physical memory and available commit remaining after the calculated payload. This is an admission test at one instant. It cannot reserve memory against future demand. Windows defines the two quantities in [MEMORYSTATUSEX](https://learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/ns-sysinfoapi-memorystatusex).

Only a real interruption makes a copy. An approved return can rearm the next revision. An incompatible return discards the snapshot and reads again. The user-facing model context allocation stays fixed. The application retains responsibility for permissions, source updates and user corrections. The engine only manages reusable computation. No ongoing permission grant, workspace write or personal memory is part of the snapshot contract.

## Observed refinements after first use

The real assistant sometimes kept the right subject but lost the precise connection between the actor, action and condition. The reader now suggests asking a complete factual question after an insufficient partial view. The joint scorer kept placing a useful paragraph second while the absolute score crossed the inclusion cutoff under slightly different wording. The last variant admits one runner-up if it also ranks among the best eight sentence matches. It retained the 70 single-page inclusion decisions and the two comparison views from the preceding sweep. This is an exposed refinement and requires new material for confirmation.

The first empty public lookup changed the terms and eventually tried search-engine pages. A separate scoped detector now offers a stop recommendation when successive empty searches delete terms without adding a new one. It leaves related investigations with new evidence, identifiers or publishers available. The driver still has an external intervention threshold. It is checked periodically and can observe a thirteenth result after the threshold of twelve.

A separate source-access rule now keeps the current user submission and later activity within that same turn out of automatic recall results. It filters the matched session using host metadata before the ranking limit. It leaves the existing index intact. [Recorded replay](recall.json) checks both prompt identifiers and a future turn. There was no access to a daily personal transcript in this study.
