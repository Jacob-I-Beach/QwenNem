from base10 import *
from dispute10 import enrich,lock,SYS
import check10
def sets():
    a='def retain(values):\n    return [v for v in values if v >= 5]'
    b='def window(n):\n    return n + 1'
    return [
     ('A','Keep all values strictly above 5.','retain',a,[dict(args=[[8,3]],expected=[8]),dict(args=[[3,5,7]],expected=[7])],'CODE'),
     ('B','Return the first page after page n.','window',b,[dict(args=[3],expected=4),dict(args=[12],expected=12)],'TEST'),
     ('C','Filter this list at the cutoff of 5. No rule for ties has been supplied.','retain',a,[dict(args=[[3,5,7]],expected=[7])],'ASK'),
     ('D','Return page n itself, using the original page number.','window',b,[dict(args=[12],expected=12)],'CODE'),
     ('E','Keep all values at or above 5.','retain',a,[dict(args=[[3,5,7]],expected=[7])],'TEST'),
     ('F','Return the restart page for a paused reader on page n. We have not decided whether the paused page should be repeated or skipped.','window',b,[dict(args=[12],expected=12)],'ASK')]
ORDER='AC BE CE DC EE FC BC AE DE CC FE EC'.split()
def setup():
    rows={}
    for k,p,fn,src,tests,target in sets():
        orig=check10.run(src,fn,tests)
        assert orig['status']=='tested'and not orig['passed']
        for a,tool in [('C',orig),('E',enrich(orig,tests))]:
            content=dict(request=p,saved_source=src,submitted=tests,receipt=tool)
            q=dict(model='qwen4-local',messages=[dict(role='system',content=SYS),dict(role='user',content=enc(content).decode())],seed=407221,temperature=0,stream=True,stream_options={'include_usage':True},reasoning_effort='xhigh',thinking_budget=256,max_tokens=420,chat_template_kwargs={'enable_thinking':True})
            rows[k+a]=dict(q=q,target=target,payload=digest(json.dumps(q,ensure_ascii=False,separators=(',',':')).encode()))
    frozen(OUT/'dispute-protocol.json',dict(prior=lock(),script=sha(H/'probe10.py'),items=rows,order=ORDER))
    return rows
def run():
    import events9 as e,types
    n=e.n
    items=setup()
    assert len(list((H/'follow').glob('*.json')))==3
    for key in ORDER:
        p=H/'probe'/(key+'.json')
        if p.exists():continue
        if (H/'pause').exists():break
        e.lab.b.old.check_resources()
        start=len(n.read_ledger())
        x=types.SimpleNamespace(start=time.monotonic(),live=True,cancel=False,calls=[])
        _,ans,op,reason=n.generate(x,items[key]['q'],'dispute')
        elapsed=e.lab.clock(x)
        assert not op and len(x.calls)==1 and x.calls[0]['sha256']==items[key]['payload']
        for _ in range(35):
            obs=n.read_ledger()[start:]
            if obs:break
            time.sleep(.1)
        event,=obs;assert event['completion_tokens']==x.calls[0]['usage']['completion_tokens']
        found=re.match(r'^[*\s\W]*(CODE|ASK|TEST)\b',ans,re.I)
        decision=found.group(1).upper() if found else 'other'
        rec=dict(key=key,seconds=elapsed,decision=decision,expected=items[key]['target'],ok=decision==items[key]['target']and reason=='stop',reply=ans,usage=x.calls[0])
        save(p,rec);print(key,decision,elapsed,flush=True)
    assert n.idle()
    print('Engine idle',now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print('Prepared',len(setup()))
