"""Direct, uncued generation. Synthetic tool calls never leave the local in-memory index."""
from course27 import *
import runtime27 as r
from plan27 import plan,exam
dest=OUT/'transfer'
def answer_key(msg,value):return options(msg)==options(value)
def chat(z,messages,toolset):
    body=dict(model='qwen4-local',messages=messages,temperature=0,max_tokens=96,seed=45027,reasoning_effort='none',chat_template_kwargs=dict(enable_thinking=False))
    if toolset:body['tools']=toolset
    data=z['call']('/v1/chat/completions',body,timeout=100)
    c=data['choices'][0];m=c['message'];text=m.get('content')or''
    assert not m.get('reasoning_content')
    return m,dict(body=digest(enc(body)),stop=c['finish_reason'],text=text,
                  prompt=data['usage']['prompt_tokens'],completion=data['usage']['completion_tokens'])
def turn(z,card,mode,j,previous=None):
    i=card['target'] if mode!='changed'else 1-card['target']
    fresh=previous is None
    if fresh:r.srv.boundary(z,True)
    elapsed=time.perf_counter();q=card['questions'][i]
    f=mode in ['lookup','changed']
    if mode=='changed':q='Actually, switch to this request. '+q
    if mode in ['local-first','public-first']:
        evidence=card['records'][::-1]if mode=='public-first'else card['records']
        q='Here are the two records.\n'+'\n'.join(evidence)+'\n\n'+q
    h=([]if fresh else list(previous))+[user(q)]
    events=[];calls=[];final='';stop='budget'
    for k in range(3 if f else 1):
        m,log=chat(z,h,card['tools']if f else None)
        calls.append(log);actions=m.get('tool_calls')or[]
        if time.perf_counter()-elapsed>60:stop='deadline';break
        if not actions:
            stop=log['stop'];final=log['text']
            h.append(answer(final));break
        if not f or log['stop']=='length':stop='incomplete';break
        item=dict(role='assistant',content=log['text'],tool_calls=[]);h.append(item)
        for x in actions:
            op=x['function'];name=op['name'];raw=op['arguments']
            try:args=json.loads(raw)if type(raw)==str else raw
            except ValueError:args=None
            uid=f'c{j}_{len(events)}'
            item['tool_calls'].append(dict(id=uid,type='function',function=dict(name=name,arguments=raw if type(raw)==str else json.dumps(raw))))
            try:result=call(card,name,args);valid=True
            except (AssertionError,TypeError,ValueError,KeyError):result='No matching entry. Include the subject in the query.';valid=False
            events.append(dict(operation=name,arguments=args,valid=valid,reply=result,turn=k))
            h.append(dict(role='tool',tool_call_id=uid,content=result))
    elapsed=time.perf_counter()-elapsed
    target=card['values'][i]
    seen=not f or any(a.get('role')=='tool'and a['content']==card['records'][i]for a in h)
    exact=answer_key(final,target)
    first=events[0]['operation']if events else None
    other=card['values'][1-i];has_target=options(target)in options(final)
    rival=bool(other)and options(other)in options(final)
    return dict(id=card['id'],mode=mode,target=i,first=first,correct_first=first==NAMES[i]if f else None,
        timely=stop=='stop',stop=stop,answer=final,observed=seen,exact=exact,success=seen and exact and stop=='stop',
        flexible=has_target and not rival and seen and stop=='stop',rival_only=rival and not has_target,
        seconds=elapsed,actions=events,calls=calls),h
def sequence(i,data,protocol):
    selected=protocol['order'][i::3];tasks=[]
    for key in selected:
        c=data['cards'][key]
        for mode in (['lookup','changed']if c['follow']else['lookup']):tasks.append((c,mode))
        for mode in (['public-first','local-first']if c['public_first']else['local-first','public-first']):tasks.append((c,mode))
    for z in data['retention'][i::3]:
        tasks.append((dict(id=z['id'],questions=[z['question']],values=[z['target'],''],target=0),'retention'))
    return tasks
def evaluate(root,name,tag,pairs,adaptive=False):
    p=root/name;rows=[];h=None
    with r.use(p,tag,adaptive)as z:
        r.srv.boundary(z,True)
        _,warm=chat(z,[user('Reply only with Ready.')],None)
        for i,(card,mode)in enumerate(pairs):
            assert mode!='changed'or(rows[-1]['id']==card['id']and rows[-1]['mode']=='lookup')
            if mode=='changed'and rows[-1]['stop']!='stop':
                # Carry the attempted conversation into the revision, even after an unfinished lookup.
                if h[-1]['role']=='user':h.append(answer(''))
            row,h=turn(z,card,mode,i,h if mode=='changed'else None)
            rows.append(row)
            save(p/'partial.json',rows)
            if (i+1)%12==0:print(name,i+1,'of',len(pairs),round(sum(x['seconds']for x in rows),1),now(),flush=True)
    ledger=r.srv.inspect(p);qs=[warm]+[q for v in rows for q in v['calls']]
    assert len(qs)==len(ledger['records'])==len(ledger['usage'])
    for q,v in zip(qs,ledger['usage']):
        assert q['completion']==v['completion_tokens']and q['prompt']==v['prompt_tokens']
    if not adaptive:
        masks={a[n]['mask']for a in ledger['records']for n in ['before','prefilled','after']}
        assert len(masks)==1
        ledger['mask']=masks.pop()
        for a in ledger['records']:
            for n in ['before','prefilled','after']:a[n].pop('mask')
    return dict(ledger,warm=warm,tag=tag,rows=rows)
def make_plan():
    parent=plan();data=read(OUT/'exam.json')
    assert len(set(c['id']for c in data['cards'].values()))==64
    assert sum(len(sequence(i,data,read(OUT/'plan.json')))for i in range(3))==224
    return freeze(OUT/'grading.json',dict(driver=sha(H/'eval27.py'),runtime=sha(H/'runtime27.py'),plan=parent,
       method='Three fixed batches per arm, balanced position by batch. 64 natural lookup requests, sixteen real user switches in the same sessions, the same records presented in both orders with no tools, and sixteen unrelated prompts per arm. Grade feedback from the correct tool or its prior receipt in the same session, require a case-insensitive exact value after stripping outer markup and whitespace and a natural stop. Preserve flexible mentions and first actions separately. Source tools require a nonempty argument with a subject term. No other tool, reminders or paid calls. Subsequent turns are observations within the same project. Primary uncertainty uses paired wins vs losses, 10000 scenario resamples and an exact two-sided binomial test.'))
def main():
    make_plan()
    protocol=read(OUT/'plan.json');data=read(OUT/'exam.json')
    design=freeze(OUT/'export-lock.json',dict(rules=sha(OUT/'grading.json'),snapshots={t:sha(OUT/'exports'/(t+'.json'))for t in ['original','complete','final']},fit=sha(OUT/'fit.json')))
    print('Frozen',design,flush=True)
    assert read(OUT/'parity.json')['equal']
    with r.st.reserve('transfer')as root:
        for i,order in enumerate(protocol['arms']):
            for tag in order:
                name=str(i)+tag;f=dest/(name+'.json')
                if f.exists():continue
                assert not (root/name).exists()
                save(f,evaluate(root,name,tag,sequence(i,data,protocol)))
if __name__=='__main__':
    if '--live'in sys.argv:main()
    else:print(make_plan())
