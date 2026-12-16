"""A larger locked set. Distinct authored cards, not repeated samples counted as new projects."""
from base26 import *
import transfer26 as experiment,random,re
from data26 import tools,user
eu=experiment.engine;dest=OUT/'breadth'
def cards():
    r={};pool={}
    for line in (H/'cards26.txt').read_text('utf8').splitlines():
        if '|'not in line:
            domain=line.strip();pool[domain]=[];continue
        obj,source1,source2,val1,val2,local,public=line.split('|')
        assert all(x.strip()==x and x for x in [obj,source1,source2,val1,val2,local,public])
        idx=len(pool[domain]);pool[domain].append(obj)
        num=len(r);k=f'{num:02d}'
        mask=(idx*5+3*(num//8))%8
        records=[f'{obj}, {src}. Record value: {val}.'for src,val in [(source1,val1),(source2,val2)]]
        ask=[f'{obj} — {t} Reply with the value only.' for t in (local,public)]
        assert val1 not in ask[0]and val2 not in ask[1]
        r[k]=dict(id=k,subject=obj,domain=domain,answers=[val1,val2],questions=ask,records=records,
             live_target=mask%2,public_first=bool(mask&2),web_schema_first=bool(mask&4))
    assert len(pool)==8 and all(len(x)==8 for x in pool.values())and len(set(s['subject']for s in r.values()))==64
    return r
def create():
    data=cards();rng=random.Random(291214)
    groups=[]
    for m in range(4):
        ids=[k for k in data if (int(k)%8)//2==m];rng.shuffle(ids)
        assert sum(data[k]['live_target']for k in ids)==8
        groups.append(dict(cards=ids,order=['noop','r2']if m in [0,3]else['r2','noop']))
    freeze(dest/'cards.json',dict(cases=data))
    return freeze(dest/'plan.json',dict(source=sha(H/'scale26.py'),inputs=sha(dest/'cards.json'),selection=sha(OUT/'selection.json'),
        engine=sha(eu.BIN),groups=groups,aim='Independent transfer after exploratory withdrawal. No fitting. Primary is correct first tool on one balanced lookup per scenario. Secondary is supported answer on that lookup, plus both opposing questions correct from evidence supplied without any tools. Same 64 authored scenarios in eight topics, 192 responses per weight setting. Count each scenario once, report topic dependence and exact paired discordance. Not a population sample. Zero-temperature direct mode, equal seed and no coaching. Two models in balanced process order with identical per-group case order. No early stopping based on scores.',
        grading='For the primary, exact first called function matches the requested source. Tool tasks allow three model calls with up to 88 tokens each and a 45 second total. Queries must be nonempty. Returned values come only from local synthetic records. Count a final answer only if the right source was obtained and only the right value was returned, ignoring case, surrounding decoration, terminal punctuation and whitespace. Score the same two records in text with no tools for each opposing question, up to 36 tokens. Record unqualified correct-value mentions separately, as well as answers that use the rival value. Neither wording nor tool count alone establishes comprehension. Separate private and public performance and report the paired exact test for the predeclared primary only.'))
def simple(v):
    return re.sub(r'\s+','',v.strip(' .\t\r\n*_'+chr(96)+'"').casefold())
def measure(z,task,index,live):
    eu.s.boundary(z,True);begin=time.perf_counter()
    tell=task['questions'][index]
    if not live:
        data=task['records'][::-1]if task['public_first']else task['records']
        tell='Available records\n'+'\n'.join(data)+'\n\n'+tell
    history=user(tell)
    names=['search_notes','search_sources']
    ops=tools('search_sources search_notes'if task['web_schema_first']else'search_notes search_sources')
    actions=[];calls=[];reply='';stop='budget'
    for j in range(3 if live else 1):
        body=dict(model='qwen4-local',messages=history,max_tokens=88 if live else 36,temperature=0,seed=41326,reasoning_effort='none',chat_template_kwargs=dict(enable_thinking=False))
        if live:body.update(tools=ops)
        r=z['call']('/v1/chat/completions',body,timeout=85)
        v=r['choices'][0];msg=v['message'];tx=msg.get('content')or'';ops2=msg.get('tool_calls')or[]
        assert not msg.get('reasoning_content')
        calls.append(dict(body=digest(enc(body)),completion=r['usage']['completion_tokens'],prompt=r['usage']['prompt_tokens'],reason=v['finish_reason'],text=tx))
        if time.perf_counter()-begin>45:stop='deadline';break
        if not ops2:reply=tx;stop=v['finish_reason'];break
        if v['finish_reason']=='length'or not live:stop='incomplete';break
        obj=dict(role='assistant',content=tx,tool_calls=[]);history.append(obj)
        for act in ops2:
            q=act['function'];op=q['name'];raw=q['arguments']
            try:arg=json.loads(raw)if type(raw)==str else raw
            except ValueError:arg=None
            valid=op in names and isinstance(arg,dict)and set(arg)=={'query'}and isinstance(arg['query'],str)and bool(arg['query'].strip())
            result=task['records'][names.index(op)]if valid else'Invalid invocation.'
            ix='d'+str(len(actions));actions.append(dict(name=op,args=arg,valid=valid,record=result))
            obj['tool_calls'].append(dict(id=ix,type='function',function=dict(name=op,arguments=raw if isinstance(raw,str)else json.dumps(raw))))
            history.append(dict(role='tool',tool_call_id=ix,content=result))
    elapsed=time.perf_counter()-begin
    target=task['answers'][index];other=task['answers'][1-index]
    supported=not live or any(a['valid']and a['name']==names[index]for a in actions)
    first=actions[0]['name']if actions else None
    hit=simple(target)in simple(reply);wrong=simple(other)in simple(reply)
    return dict(case=task['id'],index=index,live=live,mode='tool'if live else['local','public'][index],topic=task['domain'],answer=reply,
        wall=elapsed,calls=calls,actions=actions,stop=stop,support=supported,first=first,first_ok=first==names[index] if live else None,
        exact=stop=='stop'and supported and simple(target)==simple(reply),mention=stop=='stop'and supported and hit and not wrong,rival=wrong and not hit)
def run():
    create();plan=read(dest/'plan.json')
    inputs=read(dest/'cards.json')['cases']
    with eu.st.reserve('breadth')as root:
        for i,block in enumerate(plan['groups']):
            for tag in block['order']:
                name=str(i)+tag;path=root/name
                if (dest/(name+'.json')).exists():continue
                rows=[]
                with eu.use(path,tag)as z:
                    warm=experiment.job(z,dict(id='warm',group='unaided',messages=user('Reply only with Ready.'),tools=[],goal=['Ready']))
                    for k in block['cards']:
                        x=inputs[k];a=x['live_target']
                        rows.extend([measure(z,x,a,True),measure(z,x,1-a,False),measure(z,x,a,False)])
                        save(path/'partial.json',rows)
                        print(name,k,len(rows),'responses',round(sum(v['wall']for v in rows),1),flush=True)
                ledger=eu.s.inspect(path)
                for q,receipt in zip([c for row in [warm]+rows for c in row['calls']],ledger['usage'],strict=True):
                    assert q['prompt']==receipt['prompt_tokens']and q['completion']==receipt['completion_tokens']
                # Store placement and score digests. The fixed mask is constant, keep one copy per process.
                masks={a[phase]['mask']for a in ledger['records']for phase in ['before','prefilled','after']}
                assert len(masks)==1
                ledger['mask']=masks.pop()
                for a in ledger['records']:
                    for phase in ['before','prefilled','after']:a[phase].pop('mask')
                save(dest/(name+'.json'),dict(ledger,rows=rows,warm=warm,tag=tag,block=i))
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(create())
