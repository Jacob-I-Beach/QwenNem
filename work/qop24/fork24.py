"""Post-hoc single-action experiment. Never execute or present a branch's proposed actions."""
from base24 import *
import run24,plan24,reviewer24 as rev
s=run24.svc;d=run24.desk
F=OUT/'forks'
CUE='Host check. Use the observed evidence to finish the current request when supported. Follow another lead only if a specific requested fact remains unresolved. Treat hints for finding a source as optional.'
def setup(tmp):
    raw=d.n.generate
    run24.setup(tmp)
    existing=d.n.generate
    def wrap(g,q,phase):
        if phase!='ordinary':return existing(g,q,phase)
        docs=rev.extract(q['messages'])
        if not docs:return existing(g,q,phase)
        assert not any('fork'in t for t in g.views)
        arm=g.ticket[:2];order=g.item['contrast']
        orig=rev.direct(q)
        row=g.views[-1]
        meta=row['fork']=dict(visible_hash=stable(docs),original_hash=stable(orig),answers=[],started=d.lab.clock(g))
        def record(body,kind):
            wire,reply,ops,finish=raw(g,body,kind)
            actions=d.lab.action_names(wire)if ops else []
            x=dict(condition=kind,request=stable(body),reply=reply,proposed=actions,finish=finish,call_index=len(g.calls)-1,at=d.lab.clock(g))
            meta['answers'].append(x)
            return x
        record(orig,'before')
        specialist=record(rev.review_body(orig,g.case['prompt'],docs,'I'),'review')
        decision,draft=rev.interpret(specialist['reply'],specialist['finish'],docs)
        meta['decision']=decision
        for k in order:
            if k=='candidate':
                if draft:record(rev.feedback(orig,draft),k)
            else:
                hint=copy.deepcopy(orig)
                t=next(m for m in reversed(hint['messages'])if m.get('role')=='tool')
                if isinstance(t['content'],str):t['content']+='\n\n'+CUE
                else:t['content'].append(dict(type='text',text=CUE))
                record(hint,k)
        record(orig,'after')
        meta['end']=d.lab.clock(g)
        return b''.join(d.n.cassette('End of single-action measurement.')),'End of single-action measurement.',False,'stop'
    d.n.generate=wrap
def plan():
    plan24.verify()
    order=['31I','38I','40I','32I','33I','41I']
    tasks=read(OUT/'jobs.json')['cases'];jobs={}
    for i,t in enumerate(order):
        key=t[:2];job=copy.deepcopy(tasks[key]);job['prompts']=job['prompts'][:1]
        job['contrast']=['candidate','cue']if i%2==0 else['cue','candidate']
        jobs[key]=job
    print(freeze(F/'design-v2.json',dict(jobs=jobs,order=order,source=sha(H/'fork24.py'),main=sha(OUT/'protocol.json'),cue=CUE,
       purpose='Exposed diagnostics at the first primary read. Fixed expert placement. Generate the ordinary next step, a separate independent opinion, then explore a generic cue and the real candidate in alternating order where available. Repeat the identical ordinary step at the end. No branch can issue a real action. Stop after this decision, so this is not a completed-task score or time comparison. First turns only. If the reviewer defers, no candidate can be forwarded. A different no-op outcome would weaken attribution.')))
def live():
    plan24.verify();p=read(F/'design-v2.json')
    assert p['main']==sha(OUT/'protocol.json')and p['source']==sha(H/'fork24.py')
    dest=H/'fork-run';assert not dest.exists()
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as temp:
        setup(Path(temp).resolve(strict=True))
        with s.st.reserve('counterfactual2')as root:
            loc=root/'fixed';tags=['99N']+p['order'];jobs=p['jobs']
            with s.serve(loc,'numbers')as z:
                d.ACTIVE.clear();d.ACTIVE.update(z)
                jobs['99']=dict(prompts=['Reply with the one word Ready.'],files={},catalog={'pages':{}})
                d.drv.e.batch(dest,jobs,tags,True,limit=18)
                s.st.idle()
            save(F/'data.json',run24.reconcile(loc,tags))
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:plan()
