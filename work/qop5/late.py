"""Deliver a late formatting pass through the same isolated native agent, preserving the full tool loop."""
import sys,threading,json,time,os
from transfer import *
import desktop as d
n=d.n
def rewrite(wire,replacement):
    chunks=[];emitted=False
    for ln in wire.splitlines(keepends=True):
        if ln.startswith(b'data: {'):
            obj=json.loads(ln[5:]);changed=False
            for choice in obj.get('choices',[]):
                delta=choice.get('delta') or {}
                assert not delta.get('tool_calls')
                if delta.get('content'):
                    delta['content']=''if emitted else replacement
                    emitted=True;changed=True
            if changed:ln=('data: '+n.compact(obj)+'\n').encode()
        chunks.append(ln)
    assert emitted
    return b''.join(chunks)
def smoke():
    assert finish.finish('22',finish.requested(d.JOBS['07']['prompt']).kind)['mode']=='original'
    assert finish.requested(d.JOBS['07']['prompt']).kind=='open'
    x=b''.join(n.cassette('**14**'))
    assert rewrite(x,'14')==b''.join(n.cassette('14'))
    assert finish.finish('**14**\n\nThe result may be wrong.', 'integer')['mode']=='original'
    assert finish.finish('**14**', 'integer',action=True)['mode']=='original'
    assert finish.finish('**14**', 'integer',ended='length')['mode']=='original'
def run():
    d.freeze();smoke();print('Late protocol',lock(),flush=True)
    where=HERE/'late-receipts';where.mkdir(exist_ok=True)
    n.JOBS={k:{name:v for name,v in t.items()if name!='expected'}for k,t in TASKS.items()}
    old_save=n.save;orig=n.generate
    def redirect(path,obj):
        if path.parent==HERE/'receipts':path=where/path.name
        old_save(path,obj)
    def after(g,q,phase):
        assert 'grammar' not in q if phase=='ordinary' else True
        data,text,action,done=orig(g,q,phase)
        if phase!='ordinary' or action or done!='stop':return data,text,action,done
        start=time.perf_counter()
        p=finish.requested(g.case['prompt'])
        shape,why=selector.choose(p,q['messages'])
        if p.file:
            g.plan=p
            try:shape,why=d.response_gate(q,g)
            finally:g.plan=Contract()
        decision=finish.finish(text,shape,done,action)
        if decision['mode']=='rendered':data=rewrite(data,decision['text'])
        dt=time.perf_counter()-start
        g.flags.setdefault('terminal',[]).append(dict(raw=text,selected=p.record(),ready=shape,evidence=why,delivery=decision,seconds=round(dt,8)))
        return data,decision['text'],action,done
    n.save=redirect;n.generate=after
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=True;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for k in TASKS:
                ident=k+'L'
                if (where/(ident+'.json')).exists():continue
                d.check_resources()
                n.run_one(g,ident)
                r=read(where/(ident+'.json'))
                assert not r['game_seen'] and r['engine_events_in_interval']==len(r['calls']) and not r['errors']
                term=r['flags'].get('terminal',[])
                if term:
                    det=term[-1]
                    print(ident,det['ready'],det['delivery']['mode'],assess(k,det['raw'],r),assess(k,r['final'],r),flush=True)
        finally:g.shutdown();th.join(3)
    print('Late native experiment complete.',utc(),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='live':run()
    if sys.argv[1]=='freeze':smoke();print(lock())
