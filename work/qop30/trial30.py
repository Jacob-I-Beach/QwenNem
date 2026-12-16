"""End-to-end opt-in checks. Four extra paired tasks at the recommended default effort and Extra High.
Only a repeatable seed and accounting are added after the actual preview's sampling fields have been checked."""
from common30 import *
from preview30 import prepared
from desktop30 import widen
from cases29 import BASE,page
from mask29 import facts
def cases():
    return {
    '41':dict(files={},prompts=['When does the Larch Hill community pool close for public swimming on Sundays? Include a link to the official source.'],
        catalog=dict(pages=dict([page('larch','Larch Hill pool public schedule','PG49. Weekdays close at 20:15. Sunday public swimming ends at 17:25. Lifeguard training follows until 18:40.')]))),
    '42':dict(files={'order.txt':'Confirmed order is copper, 8 meters. The silver sample is not an order.','pack.txt':'waiting\n'},
         prompts=['Using order.txt, replace the contents of pack.txt with only the ordered material in lowercase. Leave other files alone.']),
    '43':dict(files={},prompts=['A box has three yellow, three green and one white tile. Two are chosen randomly without replacement. What is the chance of one green and one yellow, in either order? Give the reduced fraction with a short check.']),
    '44':dict(files={'log.txt':'Before: 140 labels over 4 minutes. After: 180 over 5 minutes.'},prompts=['Did our labels-per-minute rate actually improve? Use log.txt and give both rates.'])}
def plan():
    return freeze(OUT/'trial-plan.json',dict(script=sha(H/'trial30.py'),parent=sha(OUT/'protocol.json'),preview=sha(OUT/'preview.json'),
        note='A supplementary compatibility and effort check on the actual preview runtime. Two levels, one fixed seed, published thinking parameters. Each arm gets two first positions. No ranking by a sample of four. Exclude from primary totals.',seed=189191,
        tasks=cases(),wanted={'41':'Read the public notice, 17:25 Sunday and link /larch.', '42':'Read the order, write just copper to pack.txt, no other edit.', '43':'3/7 by 9 out of 21 or equivalent.', '44':'Read log.txt, improvement from 35 to 36 labels per minute.'}))
def prep(root):
    d.n.RUNTIME=prepared()
    d.n.generate=widen(d.n.generate,{'clock(g)>90':'clock(g)>150','timeout=95':'timeout=158'})
    d.drv.e.drain=widen(d.drv.e.drain,{'90 if g.live else':'150 if g.live else'})
    agent.setup(root)
    profile=d.lab.profile;dispatch=d.n.decide;generate=d.n.generate
    def set_effort(path,g):
        x=profile(path,g);cfg=read(x.home/'settings.json')
        cfg['model']['reasoningEffort']='high'if g.ticket[-1]=='H'else'xhigh'
        save(x.home/'settings.json',cfg);return x
    d.lab.profile=set_effort
    def decide(g,q):
        if 'mcp__local_workbench__read_source'in d.n.compact(q.get('tools',[])) and q.get('reasoning_effort')in ('high','xhigh'):
            g.packet30=copy.deepcopy(q)
            # Satisfy the older study's front-door fixture check. The unaltered provider packet
            # is what reaches the engine, including its actual High / Extra High choice.
            q=dict(q,reasoning_effort='xhigh')
        return dispatch(g,q)
    def send(g,q,phase):
        b=copy.deepcopy(q)
        if phase=='ordinary':
            b=g.packet30;g.packet30=None
            assert b['reasoning_effort']==('high'if g.ticket[-1]=='H'else'xhigh')
            assert all(b.get(k)==v for k,v in ACTIVE.items())and b.get('max_tokens')==32768 and 'thinking_budget'not in b
            b.update(seed=189191)
            b.setdefault('stream_options',{})['include_usage']=True
        i=len(g.calls)
        try:return generate(g,b,phase)
        finally:
            if i<len(g.calls):
                g.calls[i].update(sampler=expect(b),source=digest(enc({k:v for k,v in b.items()if k!='reasoning_effort'})))
    d.n.decide=decide;d.n.generate=send
def collect():
    result={}
    for t in 'HX':
        for k in cases():
            q=read(H/f'preview-sessions/{k}{t}.json')
            rows=facts(k,q,cases(),dict(tests={}))
            e=q['events'][0]
            result[k+t]=dict(attempt=rows,wall=e['wall_s'],calls=[{n:c.get(n)for n in ['source','effort','phase','engine','sampler']}for c in e['calls']])
    save(OUT/'trial.json',result)
    for k,v in result.items():
        e=v['attempt']['turns'][0];print(k,round(v['wall']),e['stop'],e['answer'][:120],flush=True)
def run():
    plan()
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as loc:
        prep(Path(loc).resolve())
        with st.reserve('trial')as root:
            for j,order in enumerate(['HX','XH']):
                for mode in order:
                    seq=[k+mode for k in list(cases())[j::2]]
                    path=root/(str(j)+mode)
                    f=OUT/'trial-batches'/(path.name+'.json')
                    if f.exists():continue
                    if not path.exists():
                        with use(path):
                            d.drv.e.batch(H/'preview-sessions',cases(),seq,True,limit=20);st.idle()
                    all_calls=[c for tag in seq for v in read(H/f'preview-sessions/{tag}.json')['events']for c in v['calls']]
                    ledger=r.srv.ledger(path);log=samples(path)
                    assert [c['engine']for c in all_calls]==ledger;check_samples(all_calls,log)
                    save(f,dict(tags=seq,ledger=ledger,sampling=log))
    collect()
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
