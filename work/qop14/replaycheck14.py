"""Offline verification of the exploratory native ledger replay."""
from paths14 import *
import follow14 as f,run14 as r,tools14 as ops
def verify():
    plan=read(OUT/'follow-plan.json')
    assert plan['script']==sha(H/'follow14.py')and plan['archive']==sha(OUT/'archive.json')
    report=read(OUT/'follow-replies.json')
    ledger=read(OUT/'follow.json')['conditions']['check']['ledger'][1:]
    seq=[]
    assert list(report)==f.ORDER
    for name,run in report.items():
        msg,add=f.begin(name)
        assert digest(msg[-1]['content'].encode())==plan['initial']
        for tr in run['turns']:
            total=0;it=iter(tr['events'])
            msg.append(dict(role='user',content=f.arc.ASK2 if tr['tag']=='sum'else add))
            for q in tr['calls']:
                assert digest(enc(r.request(msg,name=='short_extra_tools',name!='short_direct',1280-total)))==q['request']
                seq.append(q);total+=q['output'];msg.append(q['message'])
                assert q['input']+q['output']<=135168
                for act in q['message'].get('tool_calls',[]):
                    ev=next(it)
                    fn=act['function'];args=fn.get('arguments',{})
                    if isinstance(args,str):
                        try:args=json.loads(args)
                        except json.JSONDecodeError:args=None
                    assert ev['args']==args and ev['tool']==fn['name']and ops.execute({'id':'ledger'},ev['tool'],args)==ev['result']
                    msg.append(dict(role='tool',tool_call_id=act['id'],content=enc(ev['result']).decode()))
            assert not list(it)
            if tr['status']=='stop':assert tr['answer']==msg[-1]['content']
    for c,l in zip(seq,ledger,strict=True):assert (c['input'],c['output'],c['cached'])==(l['prompt_tokens'],l['completion_tokens'],l['cached_tokens'])
    return len(seq)
