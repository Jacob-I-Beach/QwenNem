"""Last release checks for both studies, internal documentation and the conditional replay."""
from score import *
from auto import design
from grade import confirm
import math
def run():
    design();confirm()
    raw,rows,proof=gather();raw2,rows2=secondary()
    assert len(rows)==48 and len(rows2)==12 and len({r['session'] for r in rows+rows2})==60
    assert len({v['family'] for v in rows})==8
    assert not any(r['game_seen'] or r['changed_files'] for r in rows+rows2)
    assert all(r['first_request']==next(t['first_request'] for t in rows if t['id']==r['id'])for r in rows2)
    assert not any(x['stage']for x in rows) and all(x['stage'] for x in rows2)
    assert len(FIRST)==48 and len(SECOND)==12
    for trials,rs,labels,tag in [(raw,rows,FIRST,'primary'),(raw2,rows2,SECOND,'second')]:
        outcomes=[grade(x,y,labels) for x,y in zip(trials,rs,strict=True)]
        z=load(OUT/(tag+'-grades.json'));assert z['labels']==outcomes and z['stats']==compare(rs,outcomes)
    assert len(load(OUT/'teaching-candidates.json'))==8
    assert len(load(HERE/'ballot-key.json'))==5
    subset=set(SECOND.keys());base=[r for r in rows if r['id'] in subset]
    first=sum(FIRST[k][0]=='pass' for k in subset)
    assert first==8
    assert sum(SECOND[k][0]=='pass' for k in subset)==11
    replay=load(OUT/'selective-replay.json')
    assert replay['summary']['early_certified']==8
    passed=0
    for k in replay['decisions']:
        if k['accept_early']:
            assert flag(k['id'][:2],k['checked']['answer'])
            passed+=1
        else:passed+=SECOND[k['id']][0]=='pass'
    assert passed==11
    ledger=[json.loads(l) for l in (ROOT/'outputs/Qwen4-local/state/usage.json').read_text().splitlines() if l.strip()]
    used=[c for a in raw+raw2 for c in a['calls']]
    events=[e for e in ledger if int(used[0]['at'])<=e['at']<=int(used[-1]['at_end'])]
    assert len(events)==len(used)==247
    for c,y in zip(used,events):assert all(y[k]==v for k,v in c['engine'].items())
    assert sum(c['engine']['completion_tokens']for c in used)==74710
    docs=[OUT/'report.md',OUT/'methods.md']+[OUT.parent/k for k in ('local-AI-master-roadmap.md','2025-flagship-research-brief.md','local-assistant-project-brief.md','local-RLHF-rubric-v1.md','Qwen4-training-data/curriculum-map.md','Qwen4-feedback-audit-01/next-chats.md','Qwen4-backend-study/precision-and-throughput.md','Local-image-models/README.md')]
    from urllib.parse import unquote
    broken=[];count=0
    for p in docs:
        for k in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
            if k.startswith(('http','#')):continue
            count+=1
            if not (p.parent/unquote(k.split('#')[0])).exists():broken.append((p.name,k))
    assert not broken,broken
    roadmap=(OUT.parent/'local-AI-master-roadmap.md').read_text(encoding='utf8')
    assert [int(s) for s in re.findall(r'(?m)^- \*\*(\d{2})\. ',roadmap)]==list(range(1,95))
    for p in OUT.glob('*.json'):load(p)
    record=dict(sessions=len(raw+raw2),primary=len(raw),followup=len(raw2),requests=len(used),generated=sum(r['generated'] for r in rows+rows2),primary_named_families=8,arithmetic_template_jobs=8,
       independent_human_votes=0,project_changes=0,other_engine_rows_in_interval=0,
       primary_selects_own_synthesis=sum(x['stage'] for x in rows),automatic_synthesis=sum(x['stage']for x in rows2),
       primary_matched_subset_s=round(sum(r['wall'] for r in base),3),matched_primary_answers=first,
       automatic_s=sum(x['wall']for x in rows2),automatic_answers=11,controlled_tasks=12,matched_initial_requests=True,posthoc_preserved=passed,
       project_documents=len(docs),relative_links=count,roadmap_numbering='01–94',reservation='No weight training, alteration to daily profile, GPU unlock or rental. No human ratings were inferred.')
    save(OUT/'checks.json',record)
    print(record)
if __name__=='__main__':run()
