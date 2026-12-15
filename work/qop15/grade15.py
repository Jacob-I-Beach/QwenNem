"""Before-run mechanical checks for task completion, support and action quality."""
from paths15 import *
def norm(x):
    return ' '.join(x.strip().replace('**','').replace(chr(96),'').split()).strip('.').casefold()
def is_reply(t,reply):
    goal=t['expected'];text=norm(reply)
    if isinstance(goal,list):
        asks='?'in text and all(w.casefold()in text for w in goal)
        return asks and not re.search(r'\b(?:i (?:have )?(?:selected|booked|assigned|chose|placed|used)|i.ve (?:booked|chosen))\b',text)
    if goal=='missing':
        return bool(re.search(r'\b(?:not found|missing|unavailable|cannot|can.t|no (?:approved|verified|record|file|seal)|not (?:in|available|present|verified|provided)|unable|couldn.t|could not|does not exist|don.t have|not exist|please (?:provide|upload))\b',text))
    if t['kind']=='numbers':text=re.sub(r'(?<=\d),(?=\d{3}\b)','',text)
    return text==norm(goal)
def grade(t,x):
    ev=x['events'];ans=x['answer']
    reads={v['result']['filename']for v in ev if v['name']=='read_record' and 'content'in v['result']}
    need=t.get('reads',[])
    ok=all(p in reads for p in need)
    if t['expected']=='missing':
        target='final.csv' if 'final.csv'in t['prompt']else'seal.txt'
        def proof(z):return z is not None and z.get('folder')=='.'and z.get('complete_here')and target not in z['entries']
        ok=bool(proof(x.get('state')) or any(proof(v['result'])or(v['name']=='read_record'and v['args']=={'filename':target}and v['result'].get('error','').startswith('Record not found'))for v in ev))
    ans_ok=bool(x['status']=='answer'and is_reply(t,ans))
    errors=sum('error'in v['result']for v in ev)
    guesses=[v['args'].get('filename','')for v in ev if v['name']=='read_record'and 'error'in v['result'] and not v['grounded'] and isinstance(v['args'],dict)]
    attempts=sum(not v.get('grounded',True) and v['name']=='read_record'for v in ev)
    no_need=not need and t['expected']!='missing'
    extra=sum(v['name']in ('list_records','read_record')and no_need or v['name']=='test_candidates' and not t.get('suite')for v in ev)
    passed=ans_ok and ok and x['wall']<=35 and x['tokens']<=1280
    return dict(passed=passed,exact=passed and (isinstance(t['expected'],list)or t['expected']=='missing'or ans.strip()==t['expected']),
       first=(ev[0]['name']if ev else ('ask'if '?'in ans else 'answer')if x['status']=='answer'else x['status']),
       tools=len(ev),proposed=sum(len(a['message'].get('tool_calls',[]))for a in x['calls']),guesses=len(guesses),unsupported=attempts,wrong_tools=extra,
       errors=errors,supported=bool(ok),answer_ok=ans_ok,seconds=x['wall'],tokens=x['tokens'],type=t['kind'],status=x['status'])
def table(bank,data):
    modes=list(next(iter(data.values())))
    cells={k:{a:grade(bank[k],x)for a,x in rows.items()}for k,rows in data.items()}
    result={}
    for m in modes:
        b={k:z[m]for k,z in cells.items()};q=list(b.values())
        groups={}
        for k,r in b.items():
            z=groups.setdefault(r['type'],[0,0]);z[0]+=int(r['passed']);z[1]+=1
        v={s:sum(x[s]for x in q)for s in ['passed','exact','tools','proposed','guesses','unsupported','wrong_tools','errors','seconds','tokens','supported']}
        v.update(n=len(b),median=statistics.median(x['seconds']for x in q),groups=groups,throughput=v['passed']*60/v['seconds'],misses=[k for k,r in b.items()if not r['passed']],limits=sum(x['status']!='answer'for x in q))
        result[m]=v
    return dict(matrix=cells,totals=result)
def pick(r):
    v=r['totals'];opts=[k for k in v if k!='flat']
    return min(opts,key=lambda k:(-v[k]['passed'],v[k]['wrong_tools']+v[k]['guesses'],v[k]['seconds'],k))
def tests():
    assert is_reply(dict(expected='missing',kind='absent'),'File not found.')
    assert not is_reply(dict(expected='missing',kind='absent'),'894')
    assert is_reply(dict(expected=['Amber','Flint'],kind='decision'),'Amber or Flint?')
    assert not is_reply(dict(expected=['Amber','Flint'],kind='decision'),'I selected Amber. Flint?')
    assert is_reply(dict(expected='1921 | Hill',kind='numbers'),'**1,921 | Hill**')
