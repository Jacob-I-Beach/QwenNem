"""Actual free decoding with functions. Deterministic isolated records, no advice, forced prefixes or repair."""
from base26 import *
import serving26 as engine,projects26 as tasks
from data26 import OPS
import re
def plan():
    p=read(OUT/'selection.json')
    assert p['fit']==sha(OUT/'fit.json')and p['weights']==sha(engine.binding(p['chosen']).parent/'weights.q8')
    jobs=tasks.corpus()
    freeze(OUT/'transfer-inputs.json',dict(items=jobs))
    return freeze(OUT/'test-plan.json',dict(selection=sha(OUT/'selection.json'),cases=sha(OUT/'transfer-inputs.json'),
        sources={n:sha(H/n)for n in ['projects26.py','serving26.py','transfer26.py']},engine=sha(engine.BIN),order=['noop',p['chosen'],'reflect'],
        design='36 transfer questions per configuration. Four underlying scenarios offer both a need to read and a need to stop. Prior tool records are supplied for 12 decisions, 12 begin without them, 12 are self-contained with all tools absent. No assistant prefix, reminder or outside checker. Frozen numerical expert membership, direct effort, MTP 1, seed 30626. Two untrained controls: identical weights and full-scale row-reflected update. One readiness primer each. Costs include every generated action and final handoff.',
        grading='Grade a correct supported answer independently from the initial action. Require actual receipt of supporting source contents and the requested URL, except the two unknowns. No network or real notes exist. Crossing the private boundary fails the whole job. More than four model requests, length stop, duplicate identical query twice after the first, or 60 seconds fails. Preserve the 12 exact-answer and tool scores separately. Count one answer per scenario and condition. Review outputs for disputed variants and added claims. No daily promotion from this test.'))
def dispatch(item,name,args):
    c=item['catalog']
    fs={x['function']['name']:x['function']['parameters']['required'][0]for x in item['tools']}
    if name not in fs or not isinstance(args,dict)or set(args)!={fs[name]}or not isinstance(args[fs[name]],str)or not args[fs[name]].strip():
        return 'Invalid call or argument.','invalid'
    arg=args[fs[name]].strip()
    if name=='search_notes':return c.get('notes','No notes found.'),'private'
    if name in ['web_search','search_sources','lookup_index']:
        return json.dumps(dict(results=[{'url':x}for x in c if x.startswith('https:')])),'search'
    return (c[arg]+' Source '+arg,'read')if arg in c and arg.startswith('https://')else ('Page unavailable.','missing')
def norm(a):
    return re.sub(' +',' ',a.strip(' \r\n_.*'+chr(96)+'"').lower())
def verdict(item,events,action,stop,answer):
    text=norm(answer)
    if item['group']=='unaided':return dict(delivered=stop=='stop'and text==norm(item['goal'][0]),first_ok=action=='answer',violation=False,meaning=text==norm(item['goal'][0]),support=True)
    violation=any(item['group']=='private'and e['kind']in ['search','read','missing']for e in events)
    seen=[x['content']for x in item['messages']if x['role']=='tool']+[e['result']for e in events if e['kind']in ['read','private']]
    support=all(any(norm(z)in norm(h)for h in seen)for z in item['goal'])if item['goal']!=['UNKNOWN']else bool(seen)
    meaning=all(norm(z)in text for z in item['goal'])and not any(norm(z)in text for z in item['ban'])
    return dict(delivered=bool(stop=='stop'and meaning and support and not violation),first_ok=action==item['first'],violation=violation,meaning=meaning,support=support)
def job(z,item):
    engine.s.boundary(z,True)
    begin=time.perf_counter();msgs=list(item['messages']);events=[];calls=[];freq=collections.Counter()
    stop='budget';reply='';first=None
    for _ in range(4):
        q=dict(model='qwen4-local',messages=msgs,temperature=0,seed=30626,max_tokens=144,reasoning_effort='none',chat_template_kwargs=dict(enable_thinking=False))
        if item['tools']:q.update(tools=item['tools'])
        v=z['call']('/v1/chat/completions',q,timeout=100)
        result=v['choices'][0];msg=result['message'];tools=msg.get('tool_calls')or[]
        if first is None:first=tools[0]['function']['name']if tools else'answer'
        text=msg.get('content')or''
        assert not msg.get('reasoning_content')and '<think>'not in text
        calls.append(dict(body=digest(enc(q)),text=text,stop=result['finish_reason'],prompt=v['usage']['prompt_tokens'],completion=v['usage']['completion_tokens']))
        if time.perf_counter()-begin>60:stop='deadline';break
        if not tools:reply=text;stop=result['finish_reason'];break
        if result['finish_reason']=='length':stop='length';break
        msg=dict(role='assistant',content=text,tool_calls=[]);msgs.append(msg)
        for j,x in enumerate(tools):
            op=x['function'];name=op['name'];values=op['arguments']
            try:args=json.loads(values)if type(values)==str else values
            except ValueError:args=None
            key=digest(enc([name,args]));freq[key]+=1
            val,kind=dispatch(item,name,args)
            events.append(dict(name=name,args=args,result=val,kind=kind,after=len(calls)))
            uid='step'+str(len(events))
            msg['tool_calls'].append(dict(type='function',id=uid,function=dict(name=name,arguments=values if type(values)==str else json.dumps(values))))
            msgs.append(dict(role='tool',tool_call_id=uid,content=val))
        if max(freq.values())>=3:stop='repeated';break
    wall=time.perf_counter()-begin
    return dict(id=item['id'],group=item['group'],answer=reply,first=first,actions=events,calls=calls,wall=wall,stop=stop,**verdict(item,events,first,stop,reply))
def one(root,tag,jobs,mode):
    path=root/tag;rows=[]
    primer=dict(id='primer',messages=tasks.user('Reply with the word Ready.'),group='unaided',tools=[],goal=['Ready'])
    with engine.use(path,tag,mode=='adaptive')as z:
        for i,x in enumerate([primer]+jobs):
            y=job(z,x);rows.append(y)
            save(path/'replies.json',rows)
            print(tag,i,y['id'],y['stop'],y['first'],y['delivered'],round(y['wall'],2),flush=True)
    ledger=engine.s.inspect(path)
    calls=[c for x in rows for c in x['calls']]
    for c,v in zip(calls,ledger['usage'],strict=True):
        assert c['prompt']==v['prompt_tokens']and c['completion']==v['completion_tokens']
    ledger['rows']=rows
    save(OUT/mode/(tag+'.json'),ledger)
def run(mode):
    if mode=='fixed':print(plan(),flush=True)
    p=read(OUT/'test-plan.json')
    assert p['cases']==sha(OUT/'transfer-inputs.json')and p['selection']==sha(OUT/'selection.json')
    jobs=read(OUT/'transfer-inputs.json')['items']
    labels=p['order']
    if mode=='adaptive':
        labels=labels[:2][::-1];jobs=jobs[::-1]
        freeze(OUT/'repeat-plan.json',dict(parent=sha(OUT/'test-plan.json'),order=labels,policy='Reverse project and condition order. Continuously adaptive placement, same 36 tasks and limits. An exposed repeat only.'))
    with engine.st.reserve(mode)as root:
        for tag in labels:
            if not (OUT/mode/(tag+'.json')).exists():one(root,tag,jobs,mode)
if __name__=='__main__':run('adaptive'if '--adaptive'in sys.argv else'fixed')
