from engine import active,root,stamp,ask,time,sys,json,hashlib
import tasks, judge, protocol
from pathlib import Path
db={c['id']:c for c in tasks.cases}
def write(f,value):
    tmp=f.with_suffix('.new')
    tmp.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
    tmp.replace(f)
def preflight():
    assert judge.tests()
    assert len(db)==44 and len(tasks.order())==len(set(tasks.order()))==76
    assert len(list(c for c in db.values()if c['variant']==0 and not c['transfer']))==16
    for c in db.values():
        assert all(tasks.prompt(c,a)==protocol.textcue(c,a)for a in ('first','method'))
        if c['lookup']:assert c['lookup']in tasks.bulletins and c['lookup']in c['prompt']
    assert [db[f'{key}{i}']['answer']for key in ('signal','lanes','factory','tablets','stones')for i in (0,1)]==['5/32','1/16','4/9','2/3','4/25','12/137','7/15','1/2','7/10','20/37']
    frozen=protocol.project(tasks,root)
    f=root/'frozen.json'
    if not f.exists():write(f,frozen)
    assert protocol.digest(json.loads(f.read_bytes()))==protocol.digest(frozen)
    stamp('plan',protocol.digest(frozen))
def request(key,state,body):
    uf=state/'usage.json'
    n=len(uf.read_bytes().splitlines()) if uf.is_file()else 0
    data,seconds=ask(key,body)
    for _ in range(50):
        if uf.is_file() and len(uf.read_bytes().splitlines())>n:break
        time.sleep(.04)
    logs=uf.read_bytes().splitlines()
    assert len(logs)==n+1
    r=json.loads(logs[-1])
    assert r['prompt_tokens']==data['usage']['prompt_tokens'] and r['completion_tokens']==data['usage']['completion_tokens']
    receipt={k:r[k]for k in ('prompt_tokens','cached_tokens','completion_tokens','prefill_ms','decode_ms','finish')}
    ch=data['choices'][0]
    return ch,receipt
def run(key,state,case,arm):
    t=time.monotonic()
    dialog=[dict(role='user',content=tasks.prompt(case,arm))]
    start_id=protocol.digest(protocol.payload(dialog,tasks.tools(case)))
    calls=[];receipts=[];budget=6144
    answer=''
    for sequence in range(3):
        if budget<32 or time.monotonic()-t>180:break
        body=protocol.payload(dialog,tasks.tools(case),budget)
        ch,r=request(key,state,body);receipts.append(r);budget-=r['completion_tokens']
        message=ch['message'];tc=message.get('tool_calls',[])
        if not tc:
            answer=(message.get('content')or'').strip()
            break
        dialog.append(message)
        for part in tc:
            fn=part.get('function',{});n=fn.get('name');args=fn.get('arguments')
            try:args=json.loads(args)if isinstance(args,str)else args
            except ValueError:args=None
            code=args.get('code')if isinstance(args,dict)and set(args)=={'code'} else None
            valid=(case['group']=='Evidence'and n=='get_bulletin' and isinstance(code,str) and code in tasks.bulletins)
            doc=tasks.bulletins[code] if valid else 'No matching bulletin. Use the exact code in the request.'
            dialog.append(dict(role='tool',tool_call_id=part['id'],content=doc))
            calls.append(dict(name=n,code=code,hit=valid,round=sequence+1))
    ms=round((time.monotonic()-t)*1000)
    result=dict(id=case['id'],family=case['family'],group=case['group'],arm=arm,ms=ms,first_request=start_id,reply=answer,finish=receipts[-1]['finish'],usage=receipts,calls=calls)
    if case['group']=='SQL':result['tests']=judge.suite(case['family'],case['variant'],answer)
    return result
if __name__=='__main__':
    preflight()
    if sys.argv[1]=='check':raise SystemExit
    with active(root/sys.argv[1])as(key,state,proc):
        for index,(k,arm)in enumerate(tasks.order(),1):
            dest=root/'runs'/f'{index:02d}-{arm}-{k}.json'
            if dest.exists():continue
            if (root/'halt').exists():break
            stamp('start',index,k,arm)
            r=run(key,state,db[k],arm)
            write(dest,r)
            stamp('end',index,k,arm,r['ms'],sum(q['completion_tokens'] for q in r['usage']),r['finish'],len(r['calls']))
