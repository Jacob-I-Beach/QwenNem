from paths14 import *
import joint14 as j,run14 as r
def verify():
    plan=read(OUT/'joint-plan.json');results=read(OUT/'joint-answers.json')
    assert sha(H/'joint14.py')==plan['source']and plan['base']==sha(OUT/'verification-plan.json')
    assert j.tests()and enc(j.inputs())==enc(plan['items']) and j.order()==plan['order']
    assert j.evaluate(results)==read(OUT/'joint-results.json')
    calls=[]
    for key,arms in j.order().items():
        assert list(results[key])==arms
        prompt=next(u for k,u,v in j.inputs()if k==key)
        for arm in arms:
            row=results[key][arm]
            sys,schema=j.config(arm)
            msg=[dict(role='system',content=sys),dict(role='user',content=prompt)]
            used=0;i=0
            for c in row['calls']:
                p=r.request(msg,True,True,1280-used);p['tools']=schema
                assert digest(enc(p))==c['request']
                used+=c['output'];msg.append(c['message']);calls.append(c)
                for a in c['message'].get('tool_calls',[]):
                    if row['status']=='tool_limit'and i>=len(row['events']):break
                    en=row['events'][i];i+=1;fn=a['function'];args=fn.get('arguments',{})
                    if isinstance(args,str):
                        try:args=json.loads(args)
                        except json.JSONDecodeError:args=None
                    assert en['tool']==fn['name']and en['args']==args
                    expected=j.apply(dict(id=key),en['tool'],args)if arm=='linked'or en['tool']!='summarize_rows'else dict(error='Unknown operation.')
                    assert expected==en['result']
                    msg.append(dict(role='tool',tool_call_id=a['id'],content=enc(expected).decode()))
            assert i==len(row['events'])and used==row['tokens']
            if row['status']=='answer':assert msg[-1]['role']=='assistant'and msg[-1]['content']==row['answer']
    for c,x in zip(calls,read(OUT/'joint.json')['conditions']['release']['ledger'][1:],strict=True):
        assert(c['input'],c['cached'],c['output'])==(x['prompt_tokens'],x['cached_tokens'],x['completion_tokens'])
    return len(calls)
