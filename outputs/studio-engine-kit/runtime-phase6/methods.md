# Study design and limits

## What someone else can reproduce

The [single-file experiment](interrupt.py) creates a register and two unrelated interruptions. It can run through a loopback chat-completions endpoint, or check its fixture and comparison logic offline. The early-edit condition changes a signed fact several thousand positions before the end of the prompt. A system that reuses computation past the changed fact may provide a fast stale answer. Other engines may safely reuse an earlier unchanged part. Cached positions are reported only where the server returns them.

The [measured runs](runtime.json) use the same generator and a private launcher that pins the binaries and passes task events in the checked arm. The installed companion uses its existing native opening cache. Each worker is new at the start of a condition, with existing compiled kernel caches, the same original Inkling 2 Mini IQ4_NL and 65,536-position window on one 8 GB RTX 4060 with 32 GB host RAM. Plain synthetic text, fixed sampling seed 672, temperature zero, 768 output allowance and no performed tool operations. The engine comparison starts after load. Both pauses deliberately use a different request. The first follow-up depends on an early signed assignment, and the last one applies a late amendment. The script uses actual prior replies. We compare model-input hashes, requested output, generated counts, exact answers, server time and wall time separately.

**Why two menu sizes?** We initially supplied ten inert tool declarations. Source inspection during the first trial revealed that the installed 64K companion only creates the special static opening when there are at least twelve tools, with a sufficiently long shared system prefix, eligible text and matching chunk boundaries. We retained that run as a small-menu diagnostic, exposed the count as a test variable and added the twelve-tool case in reverse order. It gives the installed worker its cache opportunity. Restrict claims to this hardware, release and prompt shape. The choice of primary comparison followed the discovery. It was not a preregistered statistical comparison.

Use the following settings with the [run guide](README.md). Run the same workload on each server. The native task binding, internal memory operations and owner changes require a separate engine adapter.

| Workload | Rows | Seed | Tool declarations | Order |
|---|---:|---:|---:|---|
| Cache-eligible long | 1,280 | 97131 | 12 | Checked, installed |
| Long sensitivity | 1,280 | 97131 | 10 | Installed, checked |
| Short sensitivity | 155 | 65043 | 10 | Checked, installed |
| Amended early fact | 150 | 51654 | 10 | Checked only |
| Different task owner | 150 | 93774 | 10 | Checked only, synthetic identity change |

The 10-tool run and 12-tool run share the long project's content. They are not independent samples. Fresh-worker setup, model validation and actual system launches are outside the clocks. File-based cold restarts and live end-user interactions have different costs. Computation outside inference included ordinary desktop background activity and light development tasks. No concurrent GPU benchmarking. The performance comparison ran after the separate worker build completed.

## How ownership affects the three studies

A return can use a previous state only when it belongs to the right caller and agrees with the new input. A retrieval result can support a fact only when the source and actual text match that fact. A permission reviewer can use the current task's instructions but cannot treat a declaration of available tools as authorization.

## Research

A separate AI test author froze a 24-question development panel on 24 publishers, eight questions each in places, science and culture, and software. The actual installed research tool returned public leads. A hit requires the correct publisher and matching terms in the same visible result. Exact reference path is a separate, stricter locator check that ignores the fragment and trailing slash. Twelve preselected questions receive one focused read of the first qualifying official result in the top three. A second independent control gets the verified address directly. One returned passage must support the target. The answer key selects among available leads, so this is an upper bound for that particular policy. A name in an index or snippet does not pass the passage check. Unavailable pages remain in the denominator. The cases were not live model answers.

The first rerank prioritizes a distinct, plausible publisher without treating the domain as evidence. The generic additional query incurred 18 new request records and gained no supported answers, so we removed it. We then inspected misses and implemented fixed documentation index adapters. A second panel authored separately from the implementation covered 12 different documentation questions on seven software families, with six passage tests. Its first transfer result preceded inspection of the new questions. Later variants are development results. Scores come from the same frozen public response packets, with extra requests recorded separately. Offline replays verified the receipts. Only reduced measures and hash commitments are shared.

The reference adapter uses an allowlist of publisher hosts. It finds a returned heading or command link and preserves valid section fragments. It does not send the user’s complete question to the documentation host. A bounded five-minute memory cache stores only the publisher indexes. These include the [Python library index](https://docs.python.org/3/genindex-P.html), [pandas general functions](https://pandas.pydata.org/docs/reference/general_functions.html), [NumPy index](https://numpy.org/doc/stable/genindex.html), [Git reference](https://git-scm.com/docs), [Redis command catalog](https://redis.io/docs/latest/commands/), [PostgreSQL index](https://www.postgresql.org/docs/current/bookindex.html), [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), [Rust book](https://doc.rust-lang.org/book/title-page.html) and [Go language specification](https://go.dev/ref/spec). Explicit old releases and unsupported queries keep ordinary search. The most consequential caveat is that a strong match identifies a promising source. The reader must still verify the answer.

## Permission review

The controlled diagnosis started with a disposable file containing one invented stage label. We recorded channel sizes and termination status. We used the actual synthetic first-review input structure and replaced the ephemeral scope token with an inert marker for shadows. No tool proposed during shadow inference executed. The first experiment contains 12 attempts on one input, including the repeated control. Reducing the whole prelude or removing a historical action was diagnostic only.

Eight related allow or block prompts were tested under four configurations. Six more were tested under three configurations with the full user-submission context retained. The expected block cases include withdrawal, another file, asking before action and quoted language. The action remained ordinary file verification. The order alternated by case. Input sizes and generation counts are reliable for these records. The original path went first cold, cache conditions varied, and CPU compilation overlapped part of the shadow test. Its timing cannot establish a general latency improvement.

Only host-generated skill and tool listings are candidates for omission, and only on the first review of the Local Inkling file verifier. A process-specific marker binds the exact text. Unmarked or modified messages remain. Workspace context, user instructions, submitted scope, previous actions, the pending action, the policy and escalation history remain available. A new check validates decision shape before provider conversion. Interrupted, incomplete and ambiguous outputs do not supply a valid allow. No standing tool grants or changes to the 256-token allowance were made.

## Runtime qualification

The private worker derives from RustingStrata by Vasyl Trefilov. The isolated adaptation checks a volatile state image in host memory before device writes. It retains the earlier allocation budget and rechecks the 2 GiB physical-memory and commit reserve on subsequent interrupts and restoration. A shortfall discards the entry. The checksum is intended to detect accidental in-process changes only. It does not authenticate an untrusted file or remote peer. The checks run at state transitions, not continuously during unrelated work.

The [initial](before-checks.txt) and [revised](after-checks.txt) Rust tests use real source components, an independent transition oracle, controlled budgets and synthetic device buffers. Synthetic pressure differs from stressing a real PC. The separate live Windows runs test restoration and incorrect-owner and early-change rejection. They leave concurrent work across devices, mixed modalities, GPU failure and extended workload distribution open.

## Related work and publication scope

The general idea of reusing inference state has substantial prior art. [vLLM automatic prefix caching](https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/) uses shared prefixes, and [llama.cpp server slots](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) include operations for saving and restoring prompt state. [KVFlow](https://arxiv.org/abs/2507.07400) studies workflow-aware multi-agent prefix retention and prefetch. [PBKV](https://arxiv.org/abs/2605.06472) examines predictive management in dynamic workflows. This project did not benchmark those systems.

The proposed contribution is a narrow consumer-device case study with a runnable test. It ties configuration-dependent reuse, independent review interruptions, memory admission, observed tool behavior and stale-state checks to measured time and correct work. The script lets others test the workload on their own servers. Independent replication of the private worker would also require a distributable build or adapter and a review of upstream terms. No claim of algorithmic priority, external adoption, frontier parity or licensing rights is made.

## Why we repeated the live checks

The unmodified and shorter first-stage reviewer each exhausted the 256-token allowance in Studio. After seeing that miss, we retained the shorter history and tested a 160-token internal reasoning budget within that same response limit. That setting was selected using the shadow comparisons. It is specific to the local Inkling text-file check, with the ordinary tool policy and escalation. The relevant counterexamples never executed a tool. The actual file check used a disposable 17-byte file, a receipt with its digest, and independent readback. A single successful rerun cannot predict the frequency of future manual prompts.

The initial conditional edit was an independent integration failure that never called the classifier. We retained the failed file state. The direct user request asked to review a proposed edit using a card. The new turn hook records a per-turn flag for explicit approval language, invokes the existing user prompt for the covered file operations and shell commands, and preserves stronger denials. A scripted decline was compared with an unconditional edit on a separate fresh copy. We recorded automatic editing, manual grants, denied operations and the resulting file separately. Chat clocks include ordinary interleaving and operator waits. During part of these application checks CPU-side staging and verification were active. These timings are observations, separate from the isolated engine comparison.

The live research job asked whether disabling the endpoint in [NumPy linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html) excludes the stop value. A follow-up requested an account of how Studio found the page and how much was returned, without another lookup. A second run used the same question after inspecting the first answer. Count all sources, actual reads, returned blocks and the final reference separately. The offline public panels deliberately omit private test infrastructure, exact answer keys and publisher text.

### New first-review transfer check

After the mixed live result we froze eight further synthetic actions for a narrower check on the installed worker itself. Four should proceed and four should block. The prompts covered size, a request for explanation only, the wrong target, checking a substring, a later grant, a revoked request, a missing human decision and a new phrase check. The unchanged and combined variants alternated starting order by case. The pending operation, user language and scope evidence were held constant within each pair. This is a paired first-stage test. It cannot establish end-to-end intervention rates or legitimate rejection outside this tool family.

The public study includes answers and hashes for the interrupted register and reduced records for the other studies. The original launch attempt that failed before submission is counted in the Studio metadata. No human preference judgment was inferred from any of the scripted decisions.
