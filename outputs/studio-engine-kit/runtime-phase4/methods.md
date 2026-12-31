# Why a reset, a search and a restore need different evidence

## Conversation boundaries

The unit of consent is the actual user submission. A quote from a page, a tool receipt, a suggested response and a user request are different events. The question the assistant is allowed to answer can change even if every prior message remains visible.

An explicit fresh text conversation begins with an empty set of previous turns. Subsequent turns can recover recent admitted user text and completed visible replies. The local marker stores hashes of prompt identifiers, scope and membership. Conversation text remains in the normal transcript. A one-answer instruction leaves an existing ongoing boundary in place. Restoring earlier visible chat is distinct from reopening ordinary Studio context and actions. The boundary controls foreground inference. It does not encrypt the user’s files, erase earlier chat, delete account settings or anonymize traffic from the host.

The implementation uses a request-local frame to separate simultaneous calls. A final projection supplies neutral instructions and a bounded dialogue, omitting previous tool declarations, stored reasoning and application context. The model output is text only in that path. The normal tool dispatcher and private action authorizations do not run there. The close reading of real code paths was necessary because standard call preparation can insert ambient material well after a message is initially written. The mechanism uses [Node’s async context API](https://nodejs.org/api/async_context.html).

[LongMemEval](https://arxiv.org/abs/2410.10813) assesses memory behaviors including updating and abstaining. The added question here is whether an assistant can intentionally leave out a *true* older fact while preserving a *new* fact in the same visible session. A correct refusal alone cannot pass the continuity checks. [Lost in the Middle](https://arxiv.org/abs/2307.03172) provides another reason to grade position, selection and actual use separately. Neither publication evaluates this Studio implementation.

## Which link belongs to the question?

The Phase 3 CPU reader works on already extracted passages. Phase 4 changes the earlier candidate stage. The lead score uses the name, punctuation and compound terms, model identifier and edition, title coverage, phrase order, change or archive cues, and a limited publisher-host preference for identified products. An exact catalog result can establish identity. It cannot establish all facts about that item. Related projects with a different owner or repository suffix need care. Claims remain subject to inspection of the actual source.

The separation of candidate retrieval and reranking has a research precedent in [zero-shot entity linking](https://aclanthology.org/2020.emnlp-main.519/). Studio uses conservative lexical and structural features for public lead selection. It does not run a trained entity linker for every search. [BEIR](https://arxiv.org/abs/2104.08663) motivates evaluating retrieval outside the distribution used to select the method. A deliberately hard additional lowercase set tests how much the first result depends on presentation. Its initial check was independent. Later changes after seeing the misses are developmental.

The paired public check uses the ordinary personal search route. Provider responses are cached by provider and arguments for repeat scoring, with errors retained. A reader can trigger a separate fallback when the first providers supplied no qualifying lead. An accepted host and all predeclared terms in the same visible title or excerpt define a hit. This can miss a good paraphrase or accept a bad relationship. It is a locator measurement. The first harness run omitted Windows resolver settings and returned only lookup failures. It was excluded from the measured network comparison. The revised, cached run was also replayed with the network closed. Only domain labels, case-level hit metadata and fingerprints are included.

Rendered reading tests use a local synthetic page with over 300 blocks, a hidden decoy, a navigation decoy, short linked names and a late revision. Short labels have their own index-entry marker. The compact overview samples across the document. A focused read includes headings. The browser still reports partial coverage, limits the extraction and cannot prove that an unreturned fact is absent.

## Assessing the assistant’s account of itself

The self-audit guide works from matched structured calls and responses. It counts outcomes separately for each recognized provider. Missing results, an empty provider response, an unavailable provider, a denied read and partial coverage are different findings. The summary omits user queries, arbitrary page text and credentials. It is a recent-turn aid. It cannot recover evicted receipts, identify an external provider’s internal failure mechanism or certify a current service from a prior result.

The style experiment uses short, situation-specific guidance on requested brevity, listening, uncertainty, public evidence and topic changes. It neither fits weights nor enforces a universal length. These are agent interventions. The new prompts are development exercises, not human preference labels.

## Runtime

Use an isolated verified copy of the original installed Inkling binary with its ordinary opening persistence. The two research arms use the same verified expanded binary and differ in its active ceiling. The fixed question directory and inert tool declarations make opening reuse available in the installed condition. Independent short reviews carry no permission to act. Score the actual reply, signed change, reported input processing, and emitted cache positions. Capture dominates neither the proof of correctness nor the release decision.

The phase compares one desktop, one checkpoint, two jobs and one ordering pair. Wall times are the sums of five requests after engine readiness. Code development and lightweight CPU checks accompanied the trials. Workspace builds were kept outside the direct comparison. Monitor available RAM, total observed GPU use and startup separately. The native Qwen worker has its own parking path and receives no inference-speed claim from these tests.

## Late public recovery test

A lead can be unavailable because a competition is named for the calendar year of its final while the question asks about the season. The Local recovery keeps the requested year as a verification requirement. It can make one dated-event recovery per current question for a named relationship. In that recovery, try the supplied name as a phrase with the other event terms through a public news provider. If there is no candidate headline, a secondary directory can supply a possible name. A domain restriction, special search operator, multiple years or a version lock excludes that expansion. Only an opened document can support the answer. The original news release and its syndication are one source.

A second failure concerned page reading. The reader reserved 620 characters for links. On a fresh fetch of the same results page with the same link count, the previous ranker spent the allowance on navigation. The revised reader prioritizes visible headings and subject matches when the user has not explicitly asked for a particular start position. Both comparisons used the exact same new body. Its hash differed from the live attempt. The final public run found the syndicated article from the index. Distinguish this from the separate controlled page comparison.

The research guide can withhold ordinary search for one decision after four complete, entirely empty batches with two common terms, preserving other tools. A changed edition, another source domain, an alternate lead or new user input can prevent the pause. This is a bounded interruption of a known pattern. It does not make every long research sequence terminate. The earlier same-strategy rule remains. Neither mechanism forces an answer when a distinct useful read is available.

The final receipt update was checked offline on the saved tool messages. Claims about how the model describes the new receipt require a fresh live run. The operator used two one-time permissions on public search prompts across the full development sequence. No ongoing allowance was granted.
