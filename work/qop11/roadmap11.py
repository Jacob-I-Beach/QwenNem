from base11 import *
from urllib.parse import unquote
def apply():
    updates={}
    def rep(f,prefix,after):
        updates.setdefault(f,[]).append((prefix,after))
    brief='local-assistant-project-brief.md';master='local-AI-master-roadmap.md'
    rep(brief,'**Initiative, December 13.',"""**Initiative.** [Report](Qwen4-initiative/report.md) · [Six pairs](Qwen4-initiative/human-review.html). C/T scored 8/12 and 10/12. Keep C. Role Trial adds saved-function checks and narrow mixed-request creation. Three subsequent files passed without completed turns.""")
    rep(brief,'**Native role study.',"""**Native role study.** [Report](Qwen4-action-study/report.md) · [Data](Qwen4-action-study/explorer.html). All three routes reached 17/18 after review. Extra tool text disrupted JSON. Classifier 7/10. Prior guide via -GuideOnly.""")
    rep(brief,'**Next experiment.',"""**Self-correction.** [Study](Qwen4-self-correction/report.md) · [Inspector](Qwen4-self-correction/explorer.html). Compact 4/9, detailed 6/9. All six open decisions edited too early. Isolated reading recognized all six ambiguities by meaning. Advisory ASK was ignored. Keep the hold experimental. Daily stack unchanged.

**Next experiment.** Test selective clarification against stale ambiguity and later user overrides. Check authorized effects, unnecessary holds and elapsed time on new families. Preserve the release reserve.""")
    rep(master,'**Next decision, December 13.',"""**Next decision, December 13.** [Stopping](Qwen4-selective-answer/report.md) · [Initiative](Qwen4-initiative/report.md) · [Self-correction](Qwen4-self-correction/report.md). Compare advice, prompt alone and a temporary hold. Verify user clarification, ordinary action and delivery separately.""")
    rep(master,'- **52.',"""- **52. Distinguish a bug from a flawed test.** [Labels](Qwen4-initiative/dispute-results.json) · [Actions](Qwen4-self-correction/report.md). The detailed report resolved all six decided jobs and none of three open rules. Challenge both oracles, coverage loss and overfitting.""")
    rep('local-RLHF-rubric-v1.md','**Selective grading.',"""**Selective grading.** Separate claims, edits, authority, and delivery. [Selective](Qwen4-selective-live/report.md) · [Claims](Qwen4-selective-answer/review.json) · [Ballot](Qwen4-initiative/human-review.html) · [Choices](Qwen4-self-correction/alternate-choices.json). Grade before revealing time. Record exposure and lucky guesses.""")
    rep('Qwen4-feedback-audit-01/next-chats.md','**Next cases, items 104–109.',"""**Next cases, items 104–109.** [Turns](../Qwen4-turns/report.md) · [Recovery](../Qwen4-evidence-recovery/report.md) · [Stopping](../Qwen4-selective-answer/report.md) · [Initiative](../Qwen4-initiative/report.md) · [Correction](../Qwen4-self-correction/report.md). Test overrides and settled choices. Keep reserve, image and compaction studies.""")
    rep('Qwen4-human-feedback/batch-01/teacher-plan.md','**Current evidence.',"""**Current evidence.** [Width](../../Qwen4-reasoning-width/report.md) · [Roles](../../Qwen4-action-study/report.md) · [Turns](../../Qwen4-turns/report.md) · [29](../../Qwen4-evidence-recovery/teacher-states.json) · [15](../../Qwen4-selective-answer/teacher-states.json) · [15](../../Qwen4-initiative/teacher-states.json) · [13](../../Qwen4-self-correction/teacher-states.json). Hide keys. Separate authority from correctness.""")
    rep('Qwen4-training-data/curriculum-map.md','**Width and action evidence.',"""**Width and action evidence.** [Width](../Qwen4-routing-observer/width-pilot/report.md) · [Reasoning](../Qwen4-reasoning-width/development.json) · [Format](../Qwen4-auto-format/development.json) · [Roles](../Qwen4-action-study/development.json) · [Turns](../Qwen4-turns/development.json) · [Recovery](../Qwen4-evidence-recovery/development.json) · [Stopping](../Qwen4-selective-answer/teacher-states.json) · [Initiative](../Qwen4-initiative/teacher-states.json) · [Correction](../Qwen4-self-correction/teacher-states.json). Development families only.""")
    rep('Qwen4-routing-research/experiments.md','**Live update, December 13.',"""**Live update, December 13.** [Routing](../Qwen4-routing-observer/report.md) · [Width](../Qwen4-routing-observer/width-pilot/report.md) · [Reasoning](../Qwen4-reasoning-width/report.md) · [Format](../Qwen4-auto-format/report.md) · [Roles](../Qwen4-action-study/report.md) · [Turns](../Qwen4-turns/report.md) · [Recovery](../Qwen4-evidence-recovery/report.md) · [Stopping](../Qwen4-selective-answer/report.md) · [Initiative](../Qwen4-initiative/report.md) · [Correction](../Qwen4-self-correction/report.md). Keep eight experts. Price every extra reading.""")
    changes={}
    for f,edits in updates.items():
        p=O/f;body=p.read_text(encoding='utf8')
        for match,after in edits:
            if after in body:continue
            before,=[v for v in body.splitlines()if v.startswith(match)]
            body=body.replace(before,after,1)
        for url in re.findall(r'\]\(([^)]*)\)',body):
            if not url.startswith(('http:','https:','#')):assert (p.parent/unquote(url.split('#')[0])).exists(),url
        changes[f]=body.replace('\n','\r\n'if b'\r\n'in p.read_bytes()else '\n').encode()
    total=sum(len(changes.get(k,(O/k).read_bytes())) for k in read(ROOT/'work/qop1/program.json'))
    print(len(changes),'documents checked. Program bytes',total);assert total<239360
    for f,new in changes.items():
        p=O/f
        if p.read_bytes()==new:continue
        back=H/'prior'/f;back.parent.mkdir(exist_ok=True,parents=True)
        if not back.exists():back.write_bytes(p.read_bytes())
        assert back.read_bytes()==p.read_bytes()
        temp=p.with_suffix('.road11');assert not temp.exists()
        temp.write_bytes(new);temp.replace(p)
if __name__=='__main__':apply()
