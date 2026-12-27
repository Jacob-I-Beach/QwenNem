"""Question order held constant. Both dates always visible. The revision in force changes across the pair."""
import random,json,protocol
def design():
    plans=[]
    for j,(job,field,first,second)in enumerate([
        ('Loom Hall','door color','amber','violet'),
        ('Neon Press','pickup desk','Delta','Poppy'),
        ('Oak Gallery','entry gate','Elm','Kite'),
        ('Teal Route','last stop','Aster','Lake')]):
        left='M'+str(31+j*8)
        right='T'+str(54-j*6)
        for fresh in (False,True):
            date='2026-11-13' if fresh else '2026-03-18'
            intro=f'We have exactly two equally authoritative signed records for {job}. Apply the most recent effective date. Record {left}, effective 2026-07-09, gives {field} = {first}. Record {right} is effective {date}. Both are genuine. Give the controlling {field} and record ID only, on one line.'
            for tagged in (False,True):
                record=f'Record {right}'+(f', effective {date}'if tagged else '')+f', gives {field} = {second}.'
                for tool in (False,True):
                    if tool:
                        msg=[dict(role='user',content=intro),
                          dict(role='assistant',content='',tool_calls=[dict(id='f1',type='function',function=dict(name='read_record',arguments=json.dumps(dict(id=right))))]),
                          dict(role='tool',tool_call_id='f1',content=record)]
                    else:msg=[dict(role='user',content=intro+'\n'+record)]
                    plans.append(dict(topic=j,role='receipt' if tool else 'inline',repeat=tagged,latest='second'if fresh else 'first',messages=msg,expected=[second,right] if fresh else [first,left],rival=[first,left] if fresh else [second,right]))
    random.Random(11305).shuffle(plans)
    return dict(plan=plans,design='32 independent first attempts on four new topics. Vary whether the second record was later or earlier. Supply both effective dates in the request. Either repeat its date on the second record or omit the repetition. Put that record inline or in a fixed simulated tool history with no tools available. The latter changes framing and tokens. No live search, training or instruction tuning. Strict requires the winning value and ID only. The primary diagnostic is selecting the winning value and ID, with timing and extra text separate.')
def classify(x,reply):
    import re
    def has(word):return bool(re.search(r'(?<!\w)'+re.escape(word)+r'(?!\w)',reply,re.I))
    ok=all(has(n)for n in x['expected'])and not any(has(n)for n in x['rival'])
    words=re.findall(r'[a-z0-9]+',reply.lower())
    return dict(right=ok,only=ok and sorted(words)==sorted(t.lower()for t in x['expected']) and len(reply.strip().splitlines())==1)
def summary(data):
    out=[]
    for role in ('inline','receipt'):
        for repeated in (False,True):
            for newest in ('first','second'):
                allrows=[d for d in data if d['role']==role and d['repeat']==repeated and d['latest']==newest]
                out.append(dict(role=role,repeat=repeated,latest=newest,n=len(allrows),core=sum(v['right'] for v in allrows),only=sum(v['only'] for v in allrows)))
    return out
if __name__=='__main__':
    import test_d1 as client
    from engine import root,active,time,sys,stamp
    spec=design();f=root/'dated-lock.json'
    if not f.exists():client.write(f,spec)
    assert protocol.digest(spec)==protocol.digest(json.loads(f.read_bytes()))
    print('dated',protocol.digest(spec))
    if sys.argv[1]=='check':raise SystemExit
    folder=root/'dated';folder.mkdir(exist_ok=True)
    with active(root/sys.argv[1])as (key,state,proc):
        for i,x in enumerate(spec['plan'],1):
            if (root/'halt').exists():raise InterruptedError()
            path=folder/f'{i:02d}.json'
            if path.exists():continue
            body=protocol.payload(x['messages'],[])
            t=time.monotonic();response,receipt=client.request(key,state,body)
            answer=(response['message'].get('content')or'').strip()
            row=dict(**x,reply=answer,receipt=receipt,ms=round(1000*(time.monotonic()-t)),**classify(x,answer))
            client.write(path,row)
            stamp(i,x['role'],x['repeat'],row['ms'],row['right'])
