from paths7 import *
O=ROOT/'outputs'
changes={}
def change(file,prefix,value):
    changes.setdefault(file,[]).append((prefix,value))
brief='local-assistant-project-brief.md'
master='local-AI-master-roadmap.md'
change(brief,'**Native role study.',"""**Native role study.** [Results](Qwen4-action-study/report.md) · [Data](Qwen4-action-study/explorer.html). All three approaches reached 17/18 on reviewed outcomes. Additional tool text disrupted JSON. A goal classifier achieved 7/10, with fewer reviewed completions. The original guide remains available via -GuideOnly in the optional trial.""")
change(brief,'**Next experiment.',"""**Multi-turn, December 12.** [Results](Qwen4-turns/report.md) · [Inspector](Qwen4-turns/explorer.html). In 37 synthetic native sessions, ordinary and coached Qwen both briefly applied superseded edits in 3/3 deliberately late changes. Checking the pending queue prevented all three. Direct integration passed five fresh jobs. The same optional Role Trial profile now uses the demonstrations and a queue check for scoped actions. The ordinary profile and weights remain unchanged. A timeout recovered on repeat.

**Next experiment.** Test conflicting edits to the same source line, uncertain acknowledgments, duplicate requests and explicit undo. Keep actual state and authority distinct. Also teach direct questions when a fact is explicitly private. [Development episodes](Qwen4-turns/development.json). Keep the replication reserve sealed.""")
change(master,'**Next decision.',"""**Next decision.** Test conflicting versions, uncertain write status and authorized undo across real messages. Distinguish superseded before execution, already applied and still unknown. Test with active user workflows and independent transfer families before daily promotion.

**Multi-turn study, December 12.** [Results](Qwen4-turns/report.md) · [Inspector](Qwen4-turns/explorer.html). All three conditions reached the expected final bytes in the late-change cases. Only the pre-tool hold avoided transient superseded writes in 3/3. Direct integration passed 5/5 fresh jobs. The prior single timeout recovered in a separate repeat. The same optional trial now offers this version.""")
change(master,'**Action study, December 12.',"""**Action study, December 12.** [Report](Qwen4-action-study/report.md) · [Explorer](Qwen4-action-study/explorer.html). Ordinary, guide and guide plus records each delivered 17/18 after review in 469, 440 and 437 s. Raw grades were 13/14/12. A separate reader reached 8/10 reviewed against ordinary 10/10. Additional tool text disrupted JSON.""")
change(master,'- **13.',"""- **13. Respect changing instructions mid-job.** [First native tests](Qwen4-turns/report.md) cover preview, approval, withdrawal, changed destination and an extra edit to a different line. Next test a direct conflict, a lost receipt and explicit undo. Grade intermediate writes and whether the change was visible at the time of each decision.""")
change('local-RLHF-rubric-v1.md','**Comparison supplement, items 98 and 104–109.',"""**Comparison supplement, items 98 and 104–109.** Compare the first visible claim, current authority, actual effects and final handoff. [Missing evidence](Qwen4-auto-format/review.json) and [verified writes](Qwen4-action-study/review.json) need separate checks. A [reverted write](Qwen4-turns/verified.json) is still an effect. Do not penalize the model for an unseen correction. Credit the host for preventing an old action. Retain original grades and review changes.""")
change('Qwen4-training-data/curriculum-map.md','**Width and action evidence.',"""**Width and action evidence.** [Width](../Qwen4-routing-observer/width-pilot/report.md) · [Reasoning](../Qwen4-reasoning-width/development.json) · [Format](../Qwen4-auto-format/development.json) · [Roles](../Qwen4-action-study/development.json) · [Multi-turn](../Qwen4-turns/development.json). Keep related scenarios together in development. Separate app interventions from student choices and genuine human preferences. No new weights were fit.""")
change('Qwen4-human-feedback/batch-01/teacher-plan.md','**Current evidence.',"""**Current evidence.** [Width](../../Qwen4-reasoning-width/report.md), [role](../../Qwen4-action-study/report.md) and [multi-turn](../../Qwen4-turns/report.md) comparisons favor grading observable decision points separately. Replay identical tool and user histories. Do not show the teacher future inputs or misattribute a queued update to the model. Require recovery after ambiguous outcomes and restraint when the task is complete.""")
change('Qwen4-feedback-audit-01/next-chats.md','**Next cases, items 104–109.',"""**Next cases, items 104–109.** The [native follow-up and interruption trials](../Qwen4-turns/report.md) are complete. Test two edits to the same line, an uncertain acknowledgment, explicit undo and a repeated user message. Compare a private decision with an accessible record. Use neutral workspaces, preserve the prior release reserve and retain the two-compaction and image studies.""")
change('Qwen4-routing-research/experiments.md','**Live update, December 12.',"""**Live update, December 12.** [Routing](../Qwen4-routing-observer/report.md) · [Width](../Qwen4-routing-observer/width-pilot/report.md) · [Reasoning](../Qwen4-reasoning-width/report.md) · [Format](../Qwen4-auto-format/report.md) · [Roles](../Qwen4-action-study/report.md) · [Multiple turns](../Qwen4-turns/report.md). Keep eight routed experts. A prompt did not prevent an old call already in transit. Examine pending user input before the tool executes and verify actual state after any uncertain result. Keep independent quality and latency checks.""")
def apply():
    updates={}
    for f,edits in changes.items():
        p=O/f;b=p.read_bytes();s=p.read_text(encoding='utf8')
        for prefix,new in edits:
            if new in s:continue
            line,=[a for a in s.splitlines()if a.startswith(prefix)]
            s=s.replace(line,new,1)
        updates[f]=s.replace('\n','\r\n' if b'\r\n'in b else '\n').encode()
    size=sum(len(updates.get(f,(O/f).read_bytes()))for f in read(ROOT/'work/qop1/program.json'))
    assert size<240000,size
    for f,b in updates.items():
        p=O/f
        if b==p.read_bytes():continue
        backup=HOME/'originals'/f;backup.parent.mkdir(parents=True,exist_ok=True)
        if not backup.exists():backup.write_bytes(p.read_bytes())
        assert backup.read_bytes()==p.read_bytes()
        temp=p.with_suffix('.new7');assert not temp.exists()
        temp.write_bytes(b);temp.replace(p)
    print('Research files',len(updates),'source bytes',size)
if __name__=='__main__':apply()
