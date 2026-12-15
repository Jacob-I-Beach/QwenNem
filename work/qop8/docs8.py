from base8 import *
from urllib.parse import unquote
import re
home=ROOT/'outputs'
edits={}
def replace(name,prefix,line):
    edits.setdefault(name,[]).append((prefix,line))
brief='local-assistant-project-brief.md'
master='local-AI-master-roadmap.md'
replace(brief,'**Next experiment.',"""**Evidence and recovery.** [47 Desktop sessions](Qwen4-evidence-recovery/report.md) · [Explorer](Qwen4-evidence-recovery/explorer.html). Both lessons scored 12/17. Six lost receipts produced no duplicates, two unresolved turns timed out. All nine undo trials passed. Role Trial adds live-first public tools with dated fallback. Only a small public index exists. Keep daily weights and prior lesson.

**Next experiment.** Test early delivery after decisive evidence against cases needing another source. Log tool waits and turn completion separately. [Prior cases](Qwen4-turns/development.json) · [29 new starts](Qwen4-evidence-recovery/teacher-states.json). Preserve the sealed reserve.""")
replace(master,'**Next decision.',"""**Next decision.** [Evidence and recovery](Qwen4-evidence-recovery/report.md) · [Explore](Qwen4-evidence-recovery/explorer.html). Both lessons scored 12/17. The optional text revision check got 5/5 on files. Test a selective answer stage on fresh read-only cases. Count premature stops and missing completion signals. Keep the revision check experimental.""")
replace(master,'- **09.',"""- **09. Teach source selection and independence.** Prefer live public evidence for external questions. Keep private and self-contained work local. Contrast offline snapshots with empty searches, stale copies, unconfirmed current facts and independent counterevidence. Grade the decisive record, date, scope and claim.""")
replace(master,'- **13.',"""- **13. Respect changing instructions mid-job.** [Queued changes](Qwen4-turns/report.md) and [conflicts and undo](Qwen4-evidence-recovery/report.md) tested. Preserve unrelated work, track transient effects and ask on a newer target value. Next test delayed commits, renewed authorization and recovery after restart.""")
replace(master,'- **67.',"""- **67. Build a reproducible offline library in stages.** The [Role Trial](Qwen4-evidence-recovery/report.md) tries public sources online and falls back to dated excerpts on failure. Six initial pages, SQLite FTS5, 3,000 passage limit. Extend with licensed [Wikipedia](https://dumps.wikimedia.org/), [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) and primary records. Preserve attribution, revision, effective date, units and sections. Keep authorized private data separate with deletion checks. Measure storage and rebuild cost before expanding.""")
replace('local-RLHF-rubric-v1.md','**Comparison supplement, items 98 and 104–109.',"""**Comparison supplement, items 98 and 104–109.** Separate [evidence](Qwen4-auto-format/review.json), [written state](Qwen4-action-study/review.json), [reverted effects](Qwen4-turns/verified.json) and [actual delivery](Qwen4-evidence-recovery/review.json). A lost receipt leaves status unknown. A correct edit can still end with an avoidable question. Credit host checks separately. Preserve strict scores and alternate readings.""")
replace('Qwen4-training-data/curriculum-map.md','**Width and action evidence.',"""**Width and action evidence.** [Width](../Qwen4-routing-observer/width-pilot/report.md) · [Reasoning](../Qwen4-reasoning-width/development.json) · [Format](../Qwen4-auto-format/development.json) · [Roles](../Qwen4-action-study/development.json) · [Multi-turn](../Qwen4-turns/development.json) · [Evidence and recovery](../Qwen4-evidence-recovery/development.json). Group related tasks. The 21 new scenarios are development material, separate from human votes and weight updates.""")
replace('Qwen4-human-feedback/batch-01/teacher-plan.md','**Current evidence.',"""**Current evidence.** [Width](../../Qwen4-reasoning-width/report.md), [roles](../../Qwen4-action-study/report.md), [multi-turn](../../Qwen4-turns/report.md) and [29 decision points](../../Qwen4-evidence-recovery/teacher-states.json). Use identical visible evidence and service guarantees. Withhold [review keys](../../Qwen4-evidence-recovery/teacher-key.json), later edits and hidden commits. Grade timely delivery separately.""")
replace('Qwen4-feedback-audit-01/next-chats.md','**Next cases, items 104–109.',"""**Next cases, items 104–109.** [Interruptions](../Qwen4-turns/report.md) and [evidence, retries and undo](../Qwen4-evidence-recovery/report.md) tested. Pair a decisive public result with a lookalike requiring another read. Compare live and saved evidence. Include a private choice. Keep the sealed reserve, two-compaction and image studies.""")
replace('Qwen4-routing-research/experiments.md','**Live update, December 12.',"""**Live update, December 12.** [Routing](../Qwen4-routing-observer/report.md) · [Width](../Qwen4-routing-observer/width-pilot/report.md) · [Reasoning](../Qwen4-reasoning-width/report.md) · [Format](../Qwen4-auto-format/report.md) · [Roles](../Qwen4-action-study/report.md) · [Multiple turns](../Qwen4-turns/report.md) · [Recovery](../Qwen4-evidence-recovery/report.md). Keep eight routed experts. Check pending input and actual effects. Test prospective stopping only on read-only evidence, with a counterexample requiring further investigation. Separate release of answer text from completion of a native turn.""")
def apply():
    new={}
    for name,changes in edits.items():
        file=home/name
        s=file.read_text(encoding='utf8')
        for prefix,line in changes:
            if line in s:continue
            before,=[z for z in s.splitlines()if z.startswith(prefix)]
            s=s.replace(before,line,1)
        new[name]=s
    name='Qwen4-action-study/Try the profile.md'
    old=(home/name).read_text(encoding='utf8')
    note="""## Public research with a local fallback

Role Trial now tries online search or a live source read by default when Qwen chooses the workbench’s public research tools. A failed route can return a saved public excerpt with its original URL and retrieval time. Published search terms and requested URLs leave the PC. Keep personal details in local files or notes. An empty search, an unreachable source and an outdated saved result have different meanings.

The small index starts with six reference pages. Later eligible reads can add excerpts from selected public sites. For these two tools, use the offline_only argument or place an empty file named offline-sources.flag in trial-profile before use. Removing that flag restores the usual behavior. This is limited to the two workbench research tools. Other tools have their own network behavior.

The new conflict check and early answer experiment remain in the lab. GuideOnly also skips the new research route. [Evidence, retries and undo](../Qwen4-evidence-recovery/report.md) · [Compare examples](../Qwen4-evidence-recovery/explorer.html)"""
    new[name]=old if note in old else old.replace('Uses RustingStrata',note+'\n\nUses RustingStrata')
    assert note in new[name]
    new['Qwen4-evidence-recovery/report.md']=(H/'report.md').read_text(encoding='utf8')
    pending={}
    for name,s in new.items():
        file=home/name;prev=file.read_bytes()if file.exists()else b''
        b=s.replace('\n','\r\n' if b'\r\n'in prev else '\n').encode()
        if b==prev:continue
        if prev:
            bak=H/'prior/docs'/name;bak.parent.mkdir(parents=True,exist_ok=True)
            if not bak.exists():bak.write_bytes(prev)
            assert bak.read_bytes()==prev
        pending[name]=(prev,b)
    total=sum(len(pending[name][1]) if name in pending else (home/name).stat().st_size for name in read(ROOT/'work/qop1/program.json'))
    print('Program bytes',total);assert total<240000
    for name,(prev,b)in pending.items():
        p=home/name
        assert (p.read_bytes() if p.exists()else b'')==prev
        tmp=p.with_suffix('.tmp8');assert not tmp.exists()
        tmp.write_bytes(b);tmp.replace(p)
    print('Updated',len(pending))
    for name,s in new.items():
        for url in re.findall(r'\]\(([^)]*)\)',s):
            if url.startswith(('http://','https://','#')):continue
            if not ((home/name).parent/unquote(url.split('#')[0])).exists():print('Broken',name,url)
if __name__=='__main__':apply()
