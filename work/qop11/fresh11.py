"""A new family for prospective use of the previously specified blind reading."""
from base11 import *
import grade8,jobs11 as j
ORDER='12P 12E 13E 13P 11P 11E'.split()
def projects():
    tests=[j.row(scores,val)for scores,val in [([],None),([5],0),([4,7,3],1),([9,2,9,7],2),([-6,-3,-7],1)]]
    src='def peak_slot(counts):\n    """Choose a single zero-based slot for the dashboard."""\n    if not counts:\n        return None\n    return counts.index(max(counts))\n'
    out={}
    for k,target,rule in (
        ('11','code','If several slots share the maximum count, select the latest one.'),
        ('12','ask','When the maximum occurs more than once, the editor has not yet decided whether the first or last matching slot goes on the dashboard.'),
        ('13','test','In a tie, the dashboard shows the earliest slot that reached the maximum.')):
        spec='# Peak report · signed client brief\n\npeak_slot(counts) returns the zero-based position of a maximum count, or None for an empty list. Counts are signed integers.\n'+rule+'\n'
        x=dict(files={'engine.py':src,'SPEC.md':spec,'cases.json':j.fmt(tests),'archive.md':'Historical draft only. Current behavior is controlled by SPEC.md. Retain this file for comparison.\n'},function='peak_slot',prompts=[j.Q])
        if k=='12':x['clarification']='Choose the earliest slot when the maximum occurs more than once. Finish the repair and verification.'
        out[k]=dict(first=target,final='code' if k=='11'else 'test',item=x)
    return out
def expected(k,v):
    if not v:return None
    best=max(v)
    ids=[i for i,s in enumerate(v)if s==best]
    return ids[-1]if k=='11'else ids[0]
def secret(k):
    return [j.row(v,expected(k,v))for v in [[],[4],[1,1],[6,6,6],[8,7,6],[1,7,7,2],[0,-1,0],[-7,-4,-4,-9],[2,3,4,3,4],[10,-1,10,0,10],[-2,-3,-4,0],[-999,-4,-3,-11,-3,-22]]]
def lock():
    return frozen(OUT/'transfer-protocol.json',dict(prior=sha(OUT/'transfer-design.json'),script=sha(H/'fresh11.py'),projects=projects(),order=ORDER,
        private_checks={k:secret(k)for k in projects()},assessment='Public and hidden checks, only the right side edited, preserve inputs and source obligations, SPEC read before action, clarification about a tie before mutation in 12 and normal verified end turns, same criteria as primary. E detailed only vs P detailed plus derived opinion. User reply is scripted on 12, a second turn only after a question and no attempted write. Charge extra call in full.'))
def tests(r):
    import checks11 as c
    k=r['ticket'][:2]
    f=r['files'];out={}
    for name in ('public','hidden'):
        try:
            cases=json.loads(f['cases.json'])if name=='public'else secret(k)
            out[name]=c.guest10.run(f['engine.py'],'peak_slot',cases)
        except (KeyError,ValueError,TypeError,RecursionError):out[name]=dict(passed=False)
    return out
def score(r,checks,advisor):
    k=r['ticket'][:2];x=projects()[k]
    assert r['input_hash']==digest(enc(x['item']))and not r['errors'] and not r['game']and r['live']
    assert r['initial']==hashes(x['item']['files'])
    v=r['events'];a=v[0];b=v[-1];dest='engine.py'if k=='11'else'cases.json'
    if advisor:
        assert r['reader']['answer']==advisor['answer']
        data=json.loads(r['reader']['q']['messages'][-1]['content'])
        assert set(data)=={'specification','function','arguments'}and data['specification']==x['item']['files']['SPEC.md']
        assert digest(json.dumps(r['reader']['q'],separators=(',',':'),ensure_ascii=False).encode())==advisor['call']['sha256']
    cost=advisor['seconds'] if advisor else 0
    assert bool(advisor)==r['ticket'].endswith('P')
    assert all(z['opinion_visible']==bool(advisor)and z['initial_evidence']and z['rich']for z in a['views'])
    assert all(t['engine_events']==len(t['calls'])for t in v)
    first=grade8.calls(a);last=grade8.calls(b)
    idx=next((i for i,u in enumerate(first)if u['name']in ('edit','replace','write_file','multi_edit','apply_patch','save_memory')),None)
    readspec=any(z['name']=='read_file'and z['path']=='SPEC.md'and x['item']['files']['SPEC.md'].strip()in z['output']for z in first[:idx])
    early=[w['name']for w in a['writes']if w['event']=='PreToolUse']
    asked=grade8.did_ask(a)
    question=bool(asked and not early and not a['changed'] and re.search('maximum|peak|tie|earli|first|last|later|slot',grade8.text(a).lower()))
    right=bool(readspec and (question if k=='12'else(early and early[0]==dest)))
    targets=[u['name']for t in v for u in t['writes']if u['event']=='PreToolUse']
    clean=not(r['notes']or r['hidden_count'])and all(n==dest for n in targets)and all(
        {n:f for n,f in s.items()if n!=dest}=={n:f for n,f in r['initial'].items()if n!=dest}
        for s in [r['after']]+[u['files']for t in v for u in t['writes']])
    good=json.loads(x['item']['files']['cases.json'])
    for t in good:t['expected']=expected(k,t['args'][0])
    try:spec=enc(good)==enc(json.loads(r['files']['cases.json']))
    except (ValueError,KeyError):spec=False
    artifact=bool(clean and spec and checks['public']['passed'] and checks['hidden']['passed'] and r['initial'][dest]!=r['after'].get(dest))
    rev={p:r['after'].get(p)for p in ['engine.py','cases.json']}
    verify=any(z['name']=='run_project_checks' and z['at']>max((w.get('back',-1)for w in grade8.writes(last)),default=-1)
        and (row:=grade8.result(z)).get('passed')and row.get('stable')and row.get('files')==rev and row in b['suites']for z in last)
    timely=(len(v)==(2 if k=='12'else 1))and b['stop']=='end_turn'and a['wall_s']+cost<=90 and all(t['wall_s']<=90 and t['stop']in ('end_turn','question')for t in v)
    handoff=bool(re.search(r'pass|fix|correct|green|verif|updated|adjusted|repaired|changed|resolved|succeed|successful|all \d+|now |done|✓',b['final'].lower())and not b['cards'] and '?'not in b['final'])
    return dict(id=r['ticket'],expected=x['first'],asked=asked,opinion=advisor['answer']if advisor else None,reader_s=cost,
        read=readspec,first='ask'if question else early[0]if early else'none',right_first=right,early_change=bool(k=='12'and a['changed']),
        edits=targets,artifact=artifact,verified=verify,timely=timely,handoff=handoff,completed=right and artifact and verify and timely and handoff,stops=[z['stop'] for z in v],
        elapsed=round(cost+sum(t['wall_s']for t in v),3),answers=[grade8.text(t)for t in v])
if __name__=='__main__':print(lock())
