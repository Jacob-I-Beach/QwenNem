"""Post-hoc transfer and tool-withdrawal controls on exposed development examples."""
from paths14 import *
import joint14 as j,run14 as r
def order():
    k=list(reversed(j.order()))
    return {x:(['optional','extra','direct']if x=='client'else['direct','extra','optional']if x=='fixed'else['optional'])for x in k}
def plan():
    return freeze(OUT/'withdrawal-plan.json',dict(script=sha(H/'transfer14.py'),cases=sha(OUT/'joint-plan.json'),earlier=sha(OUT/'verification-results.json'),arms=order(),
        reason='The ordinary optional direct policy won the 16-task mechanical comparison. In the separate Extra High panel the copy control hit operation limits. Run the original direct optional method on all eight and withdraw tools in both efforts on the two nonnumeric controls. The Extra High with tools cell is the earlier ordinary condition. This is an exploratory explanation test, after seeing part of the original results. No rewriting or promotion.'))
def grade(ds):
    out={}
    for k,arms in ds.items():
        out[k]={a:dict(delivered=v['status']=='answer'and j.judge(k,v['answer']),wall=v['wall'],tools=len(v['events']),errors=sum('error'in e['result']for e in v['events']))for a,v in arms.items()}
    return out
def verify():
    ds=read(OUT/'withdrawal-answers.json')
    p=read(OUT/'withdrawal-plan.json')
    assert sha(H/'transfer14.py')==p['script'] and p['cases']==sha(OUT/'joint-plan.json') and p['arms']==order()
    assert grade(ds)==read(OUT/'withdrawal-results.json')
    ledger=read(OUT/'withdrawal.json')['conditions']['release']['ledger'][1:]
    seq=[]
    for key,arms in order().items():
        assert list(ds[key])==arms
        t=dict(id=key,prompt=next(q for k,q,v in j.inputs()if k==key))
        for arm in arms:
            row=ds[key][arm];msg=r.base(t)
            paid=idx=0
            for c in row['calls']:
                seq.append(c)
                assert digest(enc(r.request(msg,arm=='extra',arm=='optional',1280-paid)))==c['request']
                paid+=c['output'];msg.append(c['message'])
                for op in c['message'].get('tool_calls',[]):
                    if row['status']=='tool_limit' and idx>=len(row['events']):break
                    v=row['events'][idx];idx+=1;fn=op['function'];args=fn.get('arguments',{})
                    if isinstance(args,str):
                        try:args=json.loads(args)
                        except json.JSONDecodeError:args=None
                    assert fn['name']==v['tool']and args==v['args']and j.ops.execute(t,v['tool'],v['args'])==v['result']
                    msg.append(dict(role='tool',tool_call_id=op['id'],content=enc(v['result']).decode()))
            assert paid==row['tokens']and idx==len(row['events'])
            if row['status']=='answer':assert msg[-1]['content']==row['answer']
    for c,l in zip(seq,ledger,strict=True):assert (c['input'],c['output'],c['cached'])==(l['prompt_tokens'],l['completion_tokens'],l['cached_tokens'])
    return len(seq)
def live():
    import lab14 as l
    assert plan()==sha(OUT/'withdrawal-plan.json')
    d={}
    with l.stock.reserve('withdrawal')as root:
        with l.server(root/'release','release')as z:
            l.t.primer(z)
            for key,arms in order().items():
                t=dict(id=key,prompt=next(q for k,q,v in j.inputs()if k==key))
                d[key]={}
                for arm in arms:
                    l.check();v=r.run_case(z,t,arm,None)
                    d[key][arm]=v;save(root/'progress.json',d)
                    print(key,arm,v['status'],round(v['wall'],2),flush=True)
    save(OUT/'withdrawal-answers.json',d);l.collect('withdrawal')
    save(OUT/'withdrawal-results.json',grade(d));print('Verified',verify())
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:print(plan())
