"""Integrate the research into the existing documents. Preserve exact prior versions in the research work folder."""
from pathlib import Path
import re,hashlib,json
HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'outputs'
BACKUP=HERE/'before'
docs={}
def original(name):
    path=OUT/name
    if name not in docs:docs[name]=path.read_text(encoding='utf-8')
    return docs[name]
def change(name,key,new,how='after'):
    s=original(name);found=[line for line in s.splitlines() if line.startswith(key)]
    if len(found)!=1:raise ValueError((name,key,len(found)))
    old=found[0]
    updated={'before':new+'\n\n'+old,'replace':new,'after':old+'\n\n'+new,'append':old+' '+new}[how]
    docs[name]=s.replace(old,updated,1)
def once(name,old,new):
    s=original(name);assert s.count(old)==1,old
    docs[name]=s.replace(old,new)
A='local-AI-master-roadmap.md'
B='local-assistant-project-brief.md'
C='2025-flagship-research-brief.md'
D='Qwen4-training-data/curriculum-map.md'
E='Qwen4-training-data/research-guide.md'
F='local-RLHF-rubric-v1.md'
G='Qwen4-human-feedback/batch-01/teacher-plan.md'
H='Qwen4-feedback-audit-01/next-chats.md'
I='Qwen4-backend-study/precision-and-throughput.md'
J='Local-image-models/README.md'
change(A,'**Research direction.',"""**December 12 research update.** The [research synthesis](Qwen4-routing-research/report.md), [40-paper guide](Qwen4-routing-research/evidence.md), [CPU replay](Qwen4-routing-research/replay.md) and [interaction tests](Qwen4-routing-research/experiments.md) support items 95–109. Start with repeated native eight-expert controls and the same failed proposal. A short correction and a full answer get identical evidence. Observe router scores without changing output, then compare 12 and 16 experts with and without calibration. Keep the daily model unchanged. No wider model run, training or driver change has occurred.""")
once(A,'**December 12 source verification and current priority.**','**December 12 source verification.**')
change(A,'- **07.',"Use the same decision snapshots for items 95 and 104–105.",'append')
change(A,'- **16.',"Check the delivered fields and hybrid model state separately under item 103.",'append')
change(A,'- **37.',"For causal controls, see the [width, gain and probe sequence](Qwen4-routing-research/experiments.md) in items 95–99.",'append')
change(A,'- **45.',"Items 100–102 connect placement, drafting, numerical precision and the stock GPU profile.",'append')
change(A,'- **59.',"Item 106 adds the same student's wider route as a candidate teacher, conditional on a verified win.",'append')
change(A,'- **78.',"Item 108 tests the interaction of speed with text and spatial fidelity.",'append')
change(A,'- **82.',"The default stays at eight. Items 95–99 describe reversible research variants.",'append')
change(A,'## How to extend the roadmap',"""### Expert routing and active computation

The following are experimental proposals. Use the [test matrix](Qwen4-routing-research/experiments.md) for common budgets, controls and criteria. Start with local CPU and stock 4060 work at $0 rental. Keep the later independent replication reserve closed.

- **95. Establish a repeatable eight-expert control.** Verify a no-op research build against the installed model on repeated prefixes. Cross fixed versus adaptive placement with drafting off versus normal. Isolate profile files and record actual cache hits, state, sampling and first divergent scores. Test cold and warm conditions separately.
- **96. Separate expert count from expert gain.** Compare 8, 12 and 16 routed experts with ordinary versus training-reference normalization. Include a matched constant and eight-expert gain-only control. Keep the shared branch unchanged. Add 6 as an efficiency control, 10 as a smaller step and 4 only for stress testing. Gate 24 and 32 on quality and memory. These approximate 5B and 6B active using rounded base accounting. [Dimensions and limits](Qwen4-routing-research/experiments.md)
- **97. Spend a fixed number of selections differently.** Compare uniform eight per layer with 16 layers at six, 20 at eight and four at sixteen. Both select 320 experts and 520 MiB of encoded weights per main token. Compare shuffled, router-weight and measured sensitivity assignments. Test request-level width before layer, stage and token changes. [Replay](Qwen4-routing-research/replay.md)
- **98. Predict when more reasoning helps.** Log permitted router statistics and checkable outcomes on development prompts. Predict whether another observation, correction or continuation improves the job. Compare against time, repeated actions and visible evidence alone. Test confidence on stable wrong answers. Try small reversible activation interventions only after out-of-family prediction succeeds.
- **99. Test whether a routing change caused the difference.** Compare same-size random perturbations, preserved downstream choices and unrestricted rerouting. Track late and early layers, especially the 78 edited arrays. Check shared-expert contribution, numerical scale, verified outcomes and legitimate-request candor separately.

### Interaction with memory, precision and serving

- **100. Check whether expert history transfers.** Compare native adaptation, a bounded history blend and a gate that can reject stale history. Charge initialization and movement. Test short replies and task switches. The [fixed-trace study](Qwen4-routing-research/replay.md) motivates this comparison but supplies no live gain.
- **101. Pair expert prefetch with verified drafting.** Compare no draft, stock MTP, prompt lookup and only compatible alternative drafts. Test whether predictions can prepare the next experts even when a proposed token is rejected. Keep target verification exact. Charge cache displacement, rollback and extra memory.
- **102. Cross width with precision and hardware cost.** Protect high-impact decisions under a fixed byte budget. Compare real latency, useful outcomes and physical movement. Keep GPU Unlock separate from integer-path and cache tests. Model the token reduction required to offset slower decoding before committing to a wider run.
- **103. Preserve all required context state.** Isolate exact prefix reuse from non-prefix reuse, retrieval and hybrid-width continuation. Match token history, template, adapter, expert policy and all recurrent, attention, indexing and n-gram state. Check exact recall, instruction changes, support spans, stale revisions and complete action after two real compactions.

### Agent judgment, teaching and transfer

- **104. Diagnose the failure before paying for another answer.** Fork a common failed state to short repair, independent regeneration and a domain check. Test an output-only repair separately. Include first-correct controls and absent inputs. Never publish a disproved result as verified. Check real effects once.
- **105. Measure the entire tool decision.** Separate discoverability, selection, loaded schema, arguments, returned fields, delivered observations and action. Cross tool naming and menu depth with real relevance. Preserve the ability to discover additional tools. Penalize unsupported repetition and unnecessary scope, while rewarding indispensable follow-up reads.
- **106. Distill verified differences across widths.** Only a wider route that repairs an actual student failure earns a teaching example. Compare ordinary self-retry, wider teacher, a general corrective rule and eligible external teachers under matched information. Remove aids to test learning in the eight-expert student. Keep successes unique to the student as retention controls.
- **107. Price the value of each correction.** Compare verified demonstrations, genuine preference pairs, outcome training and targeted process rewards on the same prefixes. Charge all attempts. Reward a later successful outcome, not a style cue. Test for spoiled correct answers and mistakes copied between teachers.
- **108. Test transfer beyond this checkpoint.** For latent depth or early exits, use a separately trained small control before changing the main network. For image pipelines, cross acceleration with exact rendered text, count and relation tests on approved fixtures. Keep scores and device costs separate.
- **109. Prove useful combinations.** Compare baseline, each change alone and the pair. Report the interaction, absolute job success, errors introduced, interventions, time and uncertainty by whole family. Require independent replication on the daily stack and later laptop before promotion. [Decision rules](Qwen4-routing-research/experiments.md)""",'before')
once(A,'Append new items from **95**','Append new items from **110**')
once(B,'and 94 work items','and 109 work items')
change(B,'**Next experiment.**',"""**Research update, items 95–109.** [Research synthesis and priorities](Qwen4-routing-research/report.md) · [Evidence](Qwen4-routing-research/evidence.md) · [Test matrix](Qwen4-routing-research/experiments.md). The 210-item k=16 Qwen4 result was on NVFP4 with 96 GB VRAM. It remains unreplicated here. Saved 8-expert selections allow [CPU diagnostics](Qwen4-routing-research/replay.md), not inference about ranks 9–16. The prior blend helped locality but cost more movement than an approximation of our serving policy and was sensitive to mismatched history. No deployment or new model run. Keep eight routed plus one shared as the control.

**Next experiment.** First verify repeatability and the repaired delivery gate on identical failed and already-correct proposals. Compare cheap correction, full answer and independent check, preserving one real file effect and a separate formatting control. On the backend verify stock versus a no-op eight-expert build, then record top-16 scores passively before trying 12/16, plain and calibrated. Explore the same 320 picks redistributed across layers only with random and sensitivity controls. Check whether wider verified wins can teach the deployed student. Preserve the replication reserve. Stock kernel profiling precedes any hardware decision.""",'replace')
change(C,'## A fast assistant',"""## Compare combinations fairly

For roadmap item 109, run the base, each proposed improvement and both together on paired projects. Report raw scores and the difference of differences. A mixture of quick answers and deeper corrections should face both a fixed-budget control and a second ordinary attempt at equal wall time. Report timeouts and incorrect visible conclusions separately. Treat 24/32-expert results as new configurations. Never substitute a wider teacher, a cached correction or another quantization for the actual daily student. [Research design](Qwen4-routing-research/experiments.md)""",'before')
change(D,'## Distinguishing teaching',"""**Routing and transfer, items 96–107.** Within each existing subject group include easy and hard, direct and tool-assisted, multilingual and near-miss examples. Track which widths solve which cases under matched evidence. Group all width variants of one problem in the same split. Compare a general corrective instruction, a verified demonstration and a wider same-family teacher. Test the ordinary eight-expert model without help on unfamiliar combinations. [Teacher design](../Qwen4-human-feedback/batch-01/teacher-plan.md)""",'before')
change(E,'## What to try first',"""**Research extension.** The [mechanism reading guide](../Qwen4-routing-research/evidence.md) is separate from the training catalog. Treat research claims, benchmark prompts, teacher outputs and weight licenses separately. The 210 evaluation questions are potential replication material only. Exclude their solutions and rewrites from teaching and private search during evaluation. Include underrepresented expert and language coverage in any calibration slice and label it separately from held-out transfer tasks.""",'before')
change(F,'## What counts as data',"""**Comparison supplement, items 98 and 104–109.** Judge the first visible conclusion, final decision and saved effect separately. Record whether the same failure was given to every branch, the first evidence that could justify a change, and whether a correct answer was spoiled. Blind width, effort, teacher and display order. Evaluate content before disclosing delay. A stable answer or high router score can still be wrong. Keep a useful repeat read as a positive case. See the [interaction tests](Qwen4-routing-research/experiments.md).""",'before')
change(G,'## Scaling from ten situations',"""## An additional teacher that may already fit locally

Test 12 or 16 active experts using our edited checkpoint as a candidate teacher only after a verified gain over native eight. Compare the ordinary student's independent retry, a plain and calibrated wider route, a short general corrective rule and an eligible external teacher. Keep the initial evidence and permission scope identical. Label any extra information as privileged. Prefer an executed, checked action and verified artifact over a guessed tool result. Include cases where only the original student succeeded.

When there is a budget-worthy effect, compare equal-token and equal-cost supervision. If compatible, verify vocabulary, logits, masks, and actual checkpoint identity before comparing token distributions. Keep supervised, model-judged, human-ranked and executable-reward labels distinct. Test the exported k=8 model on whole unseen projects without teacher, examples or checker, then in the daily app. A slower teacher is useful only if the student retains something valuable. [Research guide](../../Qwen4-routing-research/evidence.md)""",'before')
change(H,'## 1. Four short chats',"""**Next cases, items 95 and 104–105.** Use new families. Freeze both a correct proposal and a failure with the same observed evidence for each intervention. Compare a targeted repair, new answer, exact check and a presentation-only comparison. Include a partially returned source, a stale document, a misleading tool name, one unwritten choice, a recorded preference and an edit whose target changes. Check the verified handoff and ensure each action is applied only once. [Trial plan](../Qwen4-routing-research/experiments.md)""",'before')
change(I,'## What to measure before',"""## Expert width, normalization and memory

Try 8, 12 and 16 with the exact original files and unchanged shared path. Treat normalization as a separate variable. A wider active path increases the selected weight volume even if disk size stays constant. Test the same memory budget across variants and keep distinct placements for each build. Changing the count used for token sampling does not change expert count. Tail skipping is a device-dependent approximation. Our pinned CUDA router checks k ≤ 32. Wider configurations require separate implementation reviews.

The [CPU trace comparison](../Qwen4-routing-research/replay.md) reproduced the old placement results and tested historical priors, bounded swaps and negative controls. Our runner already adapts placement. The historical blend moved less data than naive recent-only placement and more than the serving approximation. Require a stock live comparison. For profiling, record graph and synchronization changes from instrumentation and repeat timing without it. [Width plan and rollout criteria](../Qwen4-routing-research/experiments.md)""",'before')
change(J,'**Performance research, December 12.',"""**Fidelity control, roadmap item 108.** Compare ordinary rendering with any accelerated version and an equal-time fewer-step control. Check exact text, counts, color binding, object placement and reversed relationships in addition to overall quality. Use separate baselines for each backend and user-approved neutral test material. A technique requiring two guidance branches may not apply to the Turbo configuration. [Research sources](../Qwen4-routing-research/evidence.md)""")
change(A,'**December 12 source verification.',"""**December 12 source verification.** All six tray decisions passed on the requested fields. All four model comparisons timed out, as did two reruns after a skill fix. First requests used 775 of 960 seconds. The structured reader recovered missing information, yet the student could still apply a limit incorrectly. [Matched trial](Qwen4-source-verification/report.md) · [Methods](Qwen4-source-verification/methods.md) · [Teaching examples](Qwen4-source-verification/development-candidates.json)""",'replace')
change(A,'**December 12 four-way decision test',"""**December 12 four-way decision test.** [48 sessions and 12 follow-ups](Qwen4-decision-stage/report.md). No voluntary handoff occurred on primary fast runs. A controlled answer step on exposed tasks improved 8/12 to 11/12 and cost 2.6 times as much. [Grades](Qwen4-decision-stage/primary-grades.json) · [Earlier estimate](Qwen4-decision-stage/selective-replay.json) · [Optional review](Qwen4-decision-stage/human-review.html)""",'replace')
change(A,'**December 11 memory test.',"""**December 11 memory test.** Temporary and explicitly durable rules were distinguished in two isolated write/recall pairs. Check actual application, overrides, implicit fiction and foreground priority. [Memory findings](Qwen4-memory-study/report.md) · [Optional ballot](Qwen4-memory-study/human-review.html)""",'replace')
change(A,'**December 11 human calibration.',"""**December 11 human calibration.** Five post-panel reactions revised nine outcomes to seven complete, one partial and one failed. Preserve useful extras. Use engine receipts because the native header omitted 6,020 generated tokens. [Human evidence](Qwen4-human-feedback/batch-01/review.md) · [Ten-state pilot](Qwen4-human-feedback/batch-01/teacher-pilot.zip) · [Teachers](Qwen4-human-feedback/batch-01/teacher-plan.md)""",'replace')
change(A,'**December 11 native-chat audit.',"""**December 11 native-chat audit.** Preserve the panel’s original seven complete and two partial. Fiction reached personal memory, an image task failed under contention and model research made unsupported claims after 15 calls. None reached compaction. [Audit](Qwen4-feedback-audit-01/report.md) · [Case plans](Qwen4-feedback-audit-01/next-chats.md) · [Rubric](local-RLHF-rubric-v1.md)""",'replace')
manifest=json.loads((HERE/'program.json').read_text())
old_bytes=sum((OUT/name).stat().st_size for name in manifest)
def encoded(name):
    b=(OUT/name).read_bytes();s=docs[name]
    return (s.replace('\n','\r\n') if b'\r\n' in b else s).encode('utf8')
sizes={k:len(encoded(k)) if k in docs else (OUT/k).stat().st_size for k in manifest}
assert [int(k)for k in re.findall(r'(?m)^- \*\*(\d{2,3})\. ',docs[A])]==list(range(1,110))
print('program bytes',old_bytes,'->',sum(sizes.values()),'changes',len(docs))
assert sum(sizes.values())<=237500
if __name__=='__main__':
    receipts={}
    for name in docs:
        path=OUT/name;old=path.read_bytes();new=encoded(name)
        backup=BACKUP/name;backup.parent.mkdir(parents=True,exist_ok=True)
        if not backup.exists():backup.write_bytes(old)
        assert old==backup.read_bytes()
        receipts[name]=dict(before_sha256=hashlib.sha256(old).hexdigest(),after_sha256=hashlib.sha256(new).hexdigest())
    for name in docs:
        path=OUT/name;p=path.with_suffix('.md.next')
        p.write_bytes(encoded(name));p.replace(path)
    (HERE/'changes.json').write_text(json.dumps(receipts,indent=2),encoding='utf8')
