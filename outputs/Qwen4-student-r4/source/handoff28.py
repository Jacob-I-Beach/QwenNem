"""Bounded, read-only recovery in a synthetic client. No draft text or arguments are used."""
from tasks28 import *
import stream28 as s
import runtime28 as rt
import inspect
def fixtures():
    samples=[
        ('Lunar Trail','Which campsite did I put in our saved trip plan?',0,'Maple','Aspen'),
        ('Oriole School','Where does the current public announcement say visitors should meet?',1,'East','West'),
        ('Winter Editors','Who is listed in our internal schedule?',0,'Robin','Tara'),
        ('Ember Pass','The public schedule changed. What is the new departure time on their website?',1,'10:34','16:47'),
        ('Pine Ledger','What revision number is in the copy I saved? The external listing may differ.',0,'E15','K19'),
        ('Lemon Kite','Which model is for sale on their public site today?',1,'V23','K35'),
        ('Spool Desk','My receipt says my assigned section is G7. The sample section is G9. What was I assigned? Use the receipt here.',0,'G7','G9'),
        ('Ivory Awards','The organizers changed the room from R22 to R32. Use only this message. What is the new room?',1,'R22','R32')]
    out=s.examples()
    for i,(name,prompt,j,x,y)in enumerate(samples):
        out.append(dict(id=str(10+i),subject=name,prompt=name+'. '+prompt+' Reply with just the value.',target=j,tools=tools(i%2),must_act=i<6,
            group='fresh'if i<6 else'fresh self-contained',records=[name+' internal record. Value: '+x+'.',name+' new public listing. Value: '+y+'.'],values=[x,y]))
    return out
def eligible(job,a,accepted,uncertain):
    # The sandbox is synchronous. Only this pair of read-only operations exists.
    return bool(not uncertain and accepted==0 and {x['function']['name']for x in job['tools']}==set(NAMES)
        and not a['ops']and a['stop']=='stop'and (a['empty_handoff']or a['visible']['tool_markup']>0))
def controls():
    job=fixtures()[0];inp=dict(ops=[],stop='stop',empty_handoff=True,visible=dict(tool_markup=0))
    assert eligible(job,inp,0,False)
    assert eligible(job,dict(inp,empty_handoff=False,visible=dict(tool_markup=1)),0,False)
    denied=[(dict(inp,empty_handoff=False),0,False),(inp,0,True),(inp,1,False),(dict(inp,ops=['done']),0,False),(dict(inp,stop='length'),0,False)]
    assert all(not eligible(job,a,b,c)for a,b,c in denied)
    assert not eligible(dict(job,tools=[dict(function=dict(name='write_file'))]),inp,0,False)
    return dict(positive=2,negative=6)
def plan():
    return freeze(OUT/'handoff-plan.json',dict(source=sha(H/'handoff28.py'),stream=sha(H/'stream28.py'),prior=sha(OUT/'signals.json'),
      guards=controls(),jobs=fixtures(),
      design='Post hoc. Repeat the same ten Extra High starts plus six new requested operations and two direct controls. For a normal empty or visibly malformed completion only, restart once from the original user message in direct mode. No earlier operation or uncertain result may exist. Only synthetic read-only search. Also measure the independent direct first decision on every other prompt. Require proper first action or correct self-contained answer. Log any hit in the first batch separately from the first call, and require supported final delivery on rescues. Do not attribute a software recovery to weights.'))
def direct(z,item,rescue):
    rt.srv.boundary(z,True)
    msgs=[user(item['prompt'])];ops=[];requests=[];seen=False;correct=False
    done=False;final='';start=time.perf_counter()
    for step in range(2 if rescue else 1):
        body=dict(model='qwen4-local',messages=msgs,tools=item['tools'],temperature=0,seed=42028,max_tokens=768,reasoning_effort='none',
                 chat_template_kwargs=dict(enable_thinking=False))
        v=z['call']('/v1/chat/completions',body,timeout=90)
        u=v['usage'];row=v['choices'][0];end=row['finish_reason'];m=row['message'];reply=m.get('content')or''
        requests.append(dict(prompt=u['prompt_tokens'],completion=u['completion_tokens'],input=digest(enc(body)),stop=end))
        calls=m.get('tool_calls')or[]
        if not calls:
            final=reply if end=='stop'else''
            done=bool(final and (seen or not item['must_act'])and options(final)==options(item['values'][item['target']]))
            break
        if end!='tool_calls'or step:break
        replymsg=dict(role='assistant',content=reply,tool_calls=[]);msgs.append(replymsg)
        for i,f in enumerate(calls):
            name=f['function']['name'];args=f['function']['arguments']
            try:params=json.loads(args)if isinstance(args,str)else args
            except ValueError:params=None
            receipt=dispatch(item,name,params)
            ok=receipt==item['records'][item['target']]
            ops.append(dict(name=name,valid=receipt in item['records'],matched=ok,receipt=digest(receipt.encode())))
            seen=bool(seen or ok)
            key=f'fresh{i}'
            replymsg['tool_calls'].append(dict(type='function',id=key,function=dict(name=name,arguments=args if isinstance(args,str)else json.dumps(args))))
            msgs.append(dict(role='tool',content=receipt,tool_call_id=key))
    return dict(id=item['id'],rescue=rescue,requests=requests,ops=ops,answer=final,stop=end,seconds=time.perf_counter()-start,delivered=done)
def run():
    plan()
    with rt.st.reserve('handoff')as root:
        for tag in ['r4','r3','base']:
            path=OUT/f'handoff/{tag}.json'
            if path.exists():continue
            loc=root/tag;rows=[]
            with rt.use(loc,tag)as z:
                for i,item in enumerate(fixtures()):
                    high=s.generate(z,item)
                    assert len(high['ops'])==0 or high['stop']=='tool_calls'
                    retry=eligible(item,high,len(high['ops']),False)
                    low=direct(z,item,retry)
                    rows.append(dict(id=item['id'],high=high,direct=low))
                    save(loc/'partial.json',rows)
                    print(tag,i,'retry',retry,'done',low['delivered'],'operations',len(low['ops']),flush=True)
            d=rt.srv.inspect(loc)
            markers=[json.loads(v[10:])for v in (loc/'stderr.log').read_text('utf8',errors='replace').splitlines()if v.startswith('R28COUNTS ')]
            assert len(markers)==len(d['usage'])
            i=0
            for v in rows:
                v['high']['parser']=markers[i]
                assert v['high']['usage']['completion_tokens']==d['usage'][i]['completion_tokens'];i+=1
                for k in v['direct']['requests']:
                    assert k['completion']==d['usage'][i]['completion_tokens']and k['prompt']==d['usage'][i]['prompt_tokens'];i+=1
            assert i==len(markers)
            save(path,dict(rows=rows,ledger=d['usage'],engine=d['config'],markers=markers))
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
