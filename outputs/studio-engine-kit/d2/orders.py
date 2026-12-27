"""Post-study check of parameter schema field order. The labels are unchanged."""
import itertools,copy,hashlib,json,collections,statistics,random
TOKEN=248058
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True).encode()).hexdigest()
def encode(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def tool_items(plan):
    return [r for r in plan['fit']+plan['validation'] if r['tools']]
def input_order(plan):
    rows=tool_items(plan)
    assert len(rows)==10
    original=list(rows[-1]['tools'][0]['function']['parameters'])
    assert all(list(r['tools'][0]['function']['parameters'])==original for r in rows)
    return original
def jobs(plan):
    inputs=tool_items(plan)
    original=input_order(plan)
    cases=[]
    for row in inputs:
        cases.append(dict(row,d2_score=True))
        cases.append(dict(row,d2_score=True,ordered_request=encode(dict(messages=row['messages'],tools=row['tools']))))
    indices=list(itertools.permutations(range(4)))
    series=[(r,o) for r in inputs[4:]for o in indices]
    random.Random(4902).shuffle(series)
    for r,o in series:
        q=copy.deepcopy(dict(messages=r['messages'][:1],tools=r['tools']))
        f=q['tools'][0]['function']
        f['parameters']={original[i]:f['parameters'][original[i]] for i in o}
        assert q['tools']==r['tools']
        cases.append(dict(q,id=r['id']+'-'+''.join(map(str,o)),probe=True,ordered_request=encode(q)))
    return cases
def design(plan):
    names=input_order(plan)
    out=jobs(plan)
    return dict(keys=names,client='0123',alphabetic=''.join(str(names.index(n)) for n in sorted(names)),count=len(out),
        order_digest=digest(out),policy='After primary delivery and CPU prefix comparison. Change the input renderer only. Keep both checkpoints frozen. Compare all 10 reference tool dialogues twice, in sorted and original order. Replay all 24 orders on each of the six validation openings, with reasoning off. Repeat the first 20 and the first six randomized probes after rollback. No choice of a winning order.',
        prediction='Canonicalizing only the parameters will account for the prefix mismatch. A predicted tool opener should depend on key order more after the update than before. This is a diagnostic of the off setting and cannot attribute live High behavior.')
def check(rows,arm,plan,native,headers):
    prompts={v['id']:v for v in native['native'][arm]}
    prefix={(v['key'][0],v['key'][1]):v['ids']for v in headers['variants'] if v['key'][-1]=='ordered'}
    defs=design(plan);cases=jobs(plan)
    assert len(cases)==len(rows)==164
    assert [v['id']for v in cases]==[v['id']for v in rows]
    anchors={}
    changed=[]
    for i in range(0,20,2):
        old,new=rows[i:i+2]
        pid=new['id'];original=prompts[pid]
        assert digest(old['tokens'])==original['tokens_digest']
        assert old['positions']==original['positions'] and old['spans']==original['spans']
        assert len(new['tokens'])==len(old['tokens'])-1
        assert all([a-1,b-1]==c for (a,b),c in zip(old['spans'],new['spans'],strict=True))
        for j,(a,b) in enumerate(new['spans']):
            assert new['tokens'][:a]==prefix[pid,j]
        assert [p[2]for p in old['positions']]==[p[2]for p in new['positions']]
        assert all(p[0]==q[0]-1 and p[1]==q[1] for p,q in zip(new['positions'],old['positions'],strict=True))
        for v,key in [(old,defs['alphabetic']),(new,defs['client'])]:
            anchors[pid,key]=v
        if (old['positions'][0][3]==TOKEN)!=(new['positions'][0][3]==TOKEN):changed.append(pid)
    bank=collections.defaultdict(dict)
    for r in rows[20:]:
        name,k=r['id'].split('-')
        assert sorted(k)==list('0123') and k not in bank[name]
        assert len(r['top'])==len(r['scores'])==16 and not r['spans'] and r['probe']
        assert max(r['scores'])==r['scores'][0]
        if (name,k) in anchors:
            v=anchors[name,k]
            assert r['tokens']==v['tokens'][:v['spans'][0][0]] and r['top'][0]==v['positions'][0][3]
        bank[name][k]=r['top'][0]
    assert len(bank)==6 and all(len(v)==24 for v in bank.values())
    counts={}
    for name,obj in sorted(bank.items()):
        counts[name]=dict(needed=prompts[name]['positions'][0][2]==TOKEN,
            sorted_call=obj[defs['alphabetic']]==TOKEN,client_call=obj[defs['client']]==TOKEN,
            calls=sum(v==TOKEN for v in obj.values()),distinct=len(set(obj.values())))
    return dict(changed=changed,changes_in_validation=sum(k in bank for k in changed),patterns=counts,
                variable=sum(0<v['calls']<24 for v in counts.values()),
                required=sum(v['calls'] for v in counts.values()if v['needed']),
                unnecessary=sum(v['calls'] for v in counts.values()if not v['needed']))
