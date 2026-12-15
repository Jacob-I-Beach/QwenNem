from base9 import *
import urllib.parse
def do():
    changes={}
    def rep(doc,prefix,value):
        changes.setdefault(doc,[]).append((prefix,value))
    top='local-assistant-project-brief.md'
    master='local-AI-master-roadmap.md'
    rep(top,'Updated December 12, 2026.',"""Updated December 13, 2026. [Master roadmap and all 109 items](local-AI-master-roadmap.md)""")
    rep(top,'**Next experiment.',"""**December 13.** [Selective answers](Qwen4-selective-answer/report.md) · [Inspector](Qwen4-selective-answer/explorer.html). Both routes delivered 9/9 with identical first evidence. All three required extra reads slowed down. The extra raw pass preceded intervention. Both produced faulty extras. Use the [tested observer](Qwen4-selective-answer/recovery9.py) for lost events in single-turn experiments.

**Next experiment.** Test when an extra claim helps and when it needs verification. Contrast named exceptions, useful alternatives and optional details on fresh families. Keep the reserve sealed.""")
    rep(master,'**Next decision.',"""**Next decision, December 13.** [Selective delivery](Qwen4-selective-answer/report.md) · [Compare](Qwen4-selective-answer/explorer.html). Both routes delivered 9/9 with matched first evidence. Test extra claims and necessary reads. Use a verified saved result if the research observer disconnects. No daily change.""")
    rep(master,'- **07.',"""- **07. Test search, stop and ask.** [Study](Qwen4-selective-answer/report.md). All three dependencies were followed at extra cost. Repeat with an exception hidden in an ordinary document, a misleading optional link and a current claim backed only by a dated copy. See items 95 and 104–105.""")
    rep(master,'- **105.',"""- **105. Measure the whole tool decision.** The [menu](Qwen4-auto-format/menu-results.json) was order-sensitive. Test [private choices](Qwen4-action-study/report.md), [uncertain writes](Qwen4-evidence-recovery/report.md) and repeated [identical inputs](Qwen4-selective-answer/prefix-results.json). Separate model, user, permission and delivery failures.""")
    rep('local-RLHF-rubric-v1.md','**Live selective grading note.',"""**Selective grading.** Separate a question from a conditional offer, and score the request and volunteered claims independently. [Earlier review](Qwen4-selective-live/report.md) · [December 13 counterexamples](Qwen4-selective-answer/review.json). A lost event stream cannot establish model failure.""")
    rep('Qwen4-training-data/curriculum-map.md','**Width and action evidence.',"""**Width and action evidence.** [Width](../Qwen4-routing-observer/width-pilot/report.md) · [Reasoning](../Qwen4-reasoning-width/development.json) · [Format](../Qwen4-auto-format/development.json) · [Roles](../Qwen4-action-study/development.json) · [Turns](../Qwen4-turns/development.json) · [Recovery](../Qwen4-evidence-recovery/development.json) · [15 answer decisions](../Qwen4-selective-answer/teacher-states.json). Development only. Group related families.""")
    rep('Qwen4-human-feedback/batch-01/teacher-plan.md','**Current evidence.',"""**Current evidence.** [Width](../../Qwen4-reasoning-width/report.md), [roles](../../Qwen4-action-study/report.md), [turns](../../Qwen4-turns/report.md), [29 points](../../Qwen4-evidence-recovery/teacher-states.json) and [15 more](../../Qwen4-selective-answer/teacher-states.json). Match visible evidence, hide the keys and future events, verify extra claims separately.""")
    rep('Qwen4-feedback-audit-01/next-chats.md','**Next cases, items 104–109.',"""**Next cases, items 104–109.** [Interruptions](../Qwen4-turns/report.md), [recovery](../Qwen4-evidence-recovery/report.md) and [stopping](../Qwen4-selective-answer/report.md) tested. Vary when additional help is desirable and test counterexamples. Preserve the reserve and image and compaction studies.""")
    rep('Qwen4-routing-research/experiments.md','**Live update, December 12.',"""**Live update, December 13.** [Routing](../Qwen4-routing-observer/report.md) · [Width](../Qwen4-routing-observer/width-pilot/report.md) · [Reasoning](../Qwen4-reasoning-width/report.md) · [Format](../Qwen4-auto-format/report.md) · [Roles](../Qwen4-action-study/report.md) · [Turns](../Qwen4-turns/report.md) · [Recovery](../Qwen4-evidence-recovery/report.md) · [Stopping](../Qwen4-selective-answer/report.md). Keep eight experts. Match actual observations and distinguish true model gains from earlier divergence and lost delivery events.""")
    updates={};folder=ROOT/'outputs'
    for name,patches in changes.items():
        p=folder/name;raw=p.read_bytes();s=p.read_text(encoding='utf8')
        for prefix,value in patches:
            if value in s:continue
            line,=[x for x in s.splitlines()if x.startswith(prefix)]
            s=s.replace(line,value,1)
        for url in re.findall(r'\]\(([^)]*)\)',s):
            if not url.startswith(('http://','https://','#')):assert (p.parent/urllib.parse.unquote(url.split('#')[0])).exists(),url
        updates[name]=s.replace('\n','\r\n'if b'\r\n'in raw else '\n').encode()
    total=sum(len(updates.get(f,(folder/f).read_bytes())) for f in read(ROOT/'work/qop1/program.json'))
    print(len(updates),'documents checked, program bytes',total);assert total<239370
    for name,b in updates.items():
        p=folder/name
        if p.read_bytes()==b:continue
        bak=H/'prior'/name;bak.parent.mkdir(parents=True,exist_ok=True)
        if not bak.exists():bak.write_bytes(p.read_bytes())
        assert bak.read_bytes()==p.read_bytes()
        tmp=p.with_suffix('.road9');assert not tmp.exists()
        tmp.write_bytes(b);tmp.replace(p)
if __name__=='__main__':do()
