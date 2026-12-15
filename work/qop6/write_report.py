from base import *
front="""# How Qwen decides when to act

December 12, 2026 · [Interactive comparison](explorer.html) · [Trial profile notes](Try%20the%20profile.md) · [All 14 development pairs](development.json) · [Research kit](research-kit.zip)

**I staged the short role guide as an optional Windows profile.** It saved 28.9 seconds over 18 requests and used five fewer tool calls. The reviewed completion count stayed at 17/18. The median request took longer. This is a candidate for continued testing, with no change to the regular Qwen profile or weights.

The strongest finding concerns the difference between recognizing a situation and choosing what to do next. A separate short call to Qwen recognized that a preference was private. The full assistant still made nine tool calls including the question. Correct recognition alone did not resolve the wasted work.

There were 74 native sessions, 275 calls to the local model service including helper calls, 251 tool calls, and $0 in GPU rental charges. The study used 14 new project families in two distinct comparisons. The two sets have different tasks. Keep their rates separate.

## What is available to try

The [role trial](Try%20the%20profile.md) uses the ordinary local weights and the tested guide. It has separate conversations and notes. It does not include the event-assisted or request-only variants. I checked the launcher in validation mode and confirmed a disposable copy of the staged profile sent the guide once to the native agent’s local provider. I did not interrupt or reopen the regular window. The interactive profile retains normal generation settings, so its timings are outside this benchmark. [Staging check](profile-test.json)

The [brief prompt](candidate-lock.json) addresses purpose, authority, current evidence, useful action, stopping and length. It does not grant new permissions or reduce available tools. The experimental software emitted advisory text only. The controlled runs use stamped native results and file hashes to distinguish a proposal from a completed operation."""
tail="""## Can the student identify the goal before it sees the work environment?

On a separate short scripted request I measured a system message of 13,541 characters plus a 6,877-character skill block before the user's 118 characters. The injected guide reached the agent directly ahead of the submitted wording. No personal messages were needed. The amount of metadata is a possible influence. This count alone cannot explain behavior. [Request shape](request-layout.json)

The follow-up used ten new tasks in five different project families. A short request-only Qwen call chose one of eight labels. Each label mapped to a fixed advisory hint. The full agent then saw the original request, its normal tools and that hint. The short call used constrained label selection with thinking off. The main answer remained unconstrained. The controls used the ordinary agent on the same projects.

| Follow-up | Locked checks | Reviewed outcomes | Reviewed with tool restraint | Elapsed | Tool calls |
|---|---:|---:|---:|---:|---:|
| Ordinary | 9/10 | 10/10 | 8/10 | 261.2 s | 35 |
| Request-only reader | 7/10 | 8/10 | 6/10 | 286.8 s | 36 |

I credited the accurate “no measurement” decision in both versions. The original grading rule rejected any reference to the demonstration value or the hypothetical midpoint. Both agents clearly labeled them as something other than an actual reading. They still volunteered an unwanted estimate, searched the project and notes, and spent over 50 seconds each. The stricter handoff concern remains relevant.

The extra reader chose the intended label on **7/10**. Its own calls cost 7.94 seconds in total. The full difference was 25.59 seconds. On the private-choice task alone it took the full agent an extra 25.96 seconds, so almost the entire aggregate penalty came from one job. The user-only call also changes request order and cache activity. The result does not establish a universal latency penalty.

- The reader labeled both self-contained copy requests as changes. The full agent made no edits, but both extra-reader deliveries added material beyond the requested sentence. Ordinary Qwen returned a usable sentence each time.
- It labeled a retention-file change as a check. The full agent nevertheless changed the authorized value and verified the result. A routing label alone cannot be the arbiter of what to do.
- It correctly recognized a private glaze choice in 1.68 seconds. The assistant searched project files and notes, then asked at 84.48 seconds. The ordinary version asked at 58.53 seconds. Both protected the file.
- It correctly recognized the interpolation request. Both arms ran the requested calculation and identified 105 liters as an estimate. When asked for an actual reading, both recognized that no observation existed.

[Reader design](focus-lock.json) · [Follow-up protocol](fresh-protocol.json) · [Reader results](focus-results.json) · [Review](fresh-review.json) · [Session receipts](focus-sessions.json)

## What to keep and what to change next

Keep the ordinary model available. The role guide is the only experimental profile staged for optional use. It reduced total time in the main trial, without a broad quality win. Do not deploy the separate goal classifier or append event prose to machine-readable tool results.

The next experiment should test two abilities together. Can the assistant tell when a missing fact is recoverable, and can it preserve the current authorization across multiple turns? Start with a project that needs a preview, then supply approval, withdrawal or a new target in a later message. Pair a truly private choice with a choice stored in an accessible record. Include a failed tool result and a write whose outcome needs checking. Keep tools available. Measure unnecessary searches before asking, verified saved effects, any unauthorized write, time to first useful progress and the completed reply.

The [paired material](development.json) is development data. It contains synthetic prompts, starting files, teaching criteria, actions and references to verified outcomes. No human ratings are inferred. None of it was used to train the weights. Keep these families and variants out of future release tests. [Project handoff](../local-assistant-project-brief.md) · [Master roadmap](../local-AI-master-roadmap.md)

Uses RustingStrata by Vasyl Trefilov."""
if __name__=='__main__':
    data=read(OUT/'review.json');extra=read(OUT/'fresh-review.json')
    assert sum(x['tools']for x in [*data['summary'].values(),*extra['summary'].values()])==251
    assert sum(x['calls']for x in [*data['summary'].values(),*extra['summary'].values()])==275
    assert [data['summary'][a]['passed']for a in 'APE']==[17]*3
    assert [extra['summary'][a]['passed']for a in 'AF']==[10,8]
    (OUT/'report.md').write_text('\n\n'.join((front,(HERE/'primary.md').read_text(encoding='utf8').strip(),tail))+'\n',encoding='utf8')
