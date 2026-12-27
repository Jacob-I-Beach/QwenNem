"""Test request equality at the exact prompt boundary, preserving JSON order."""
import copy,hashlib,json,collections
import roll,projects
def fingerprint(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def wire(x):
    return json.dumps(x).encode()
def sha(x):
    return hashlib.sha256(x).hexdigest()
def arranged(req,kind):
    if kind=='sorted':
        return json.loads(json.dumps(req,sort_keys=True))
    item=copy.deepcopy(req)
    if kind=='parameters':
        for t in item['tools']:
            f=t['function']
            f['parameters']=json.loads(json.dumps(f['parameters'],sort_keys=True))
    return item
def requests(plan):
    for c in plan['fit']+plan['validation']:
        j=0
        for i,m in enumerate(c['messages']):
            if m['role']!='assistant':continue
            for k in ('ordered','parameters','sorted','high'):
                item=roll.request(c,'high' if k=='high' else 'none',c['messages'][:i])
                yield (c['id'],j,k),arranged(item,k)
            j+=1
def fresh(records,project):
    index={c['id']:c for c in project['cases']}
    for r in records:
        task=index[r['id']]
        idx=(r['id'],r['arm'],r['mode'])
        if r['mode']=='brief':
            yield idx+('brief',),projects.request(task,'card'),r['usage'][0]['prompt_tokens']
        n=int(r['mode']=='brief')
        req=projects.request(task,'answer',card=r['brief']if r['applied']else'',limit=4096-(r['usage'][0]['completion_tokens']if n else 0))
        yield idx+('solve',),req,r['usage'][n]['prompt_tokens']
def summarize(p,plan,boundary,rollouts,records,project):
    templates=list(requests(plan))
    assert len(templates)==len(p['variants'])
    base={c['id']:c for c in boundary['captures']}
    for k,v in p['scored'].items():
        assert fingerprint(v)==base[k]['tokens_digest']
    counts=collections.Counter(); seen={}
    diagnostic=[]
    for (key,q),value in zip(templates,p['variants'],strict=True):
        name,j,kind=key
        assert list(key)==value['key'] and sha(wire(q))==value['request']
        tokens=value['ids']
        rec=base[name]
        before=p['scored'][name][:rec['spans'][j][0]]
        if kind=='ordered':
            changed=tokens!=before
            counts['mismatched']+=changed;counts['boundaries']+=1
            counts['with_tools']+=bool(q['tools'])
            counts['tool_mismatch']+=changed and bool(q['tools'])
            counts['training_mismatch']+=changed and name in {c['id']for c in plan['fit']}
            if changed:
                at=next(i for i,(x,y) in enumerate(zip(before,tokens)) if x!=y)
                tail=0
                while tail<min(len(before),len(tokens))-at and before[-1-tail]==tokens[-1-tail]:tail+=1
                diagnostic.append(dict(id=name,span=j,scored=len(before),client=len(tokens),first_diff=at,common_suffix=tail))
        if kind in ('parameters','sorted'):
            counts[kind+'_equal']+=tokens==before
        if kind in ('ordered','high')and j==0:
            seen[name,'none'if kind=='ordered'else'high']=tokens
    for row in rollouts['rows']:
        ids=seen[row['id'],row['effort']]
        assert len(ids)==row['usage'][0]['prompt_tokens']
        counts['live_validation_lengths']+=1
    for (idx,q,count),value in zip(fresh(records,project),p['fresh'],strict=True):
        assert list(idx)==value['key'] and value['request']==sha(wire(q))
        assert value['length']==count
        counts['fresh_lengths']+=1
    assert p['renders']['reader']==p['renders']['release']
    return dict(counts=dict(counts),differences=diagnostic)
if __name__=='__main__':
    from local import KIT,ROOT,RIG,RUN,read,rows,write,model_files
    import subprocess
    plan=read(KIT/'plan.json')
    scored={c['id']:c['tokens'] for c in rows(RUN/'original/index.jsonl')}
    data=read(KIT/'observations.json')
    project=read(KIT/'projects.json')
    pairs=list(requests(plan))
    fr=list(fresh(data,project))
    requests_bytes=b''.join(wire(q)+b'\n' for _,q in pairs+[(idx,q)for idx,q,_ in fr])
    tests={};programs={};schema={}
    for k in ('reader','release'):
        tool=ROOT/('cpu-'+k+'.exe')
        src=ROOT/('cpu-'+k)
        args=[str(tool),str(RIG/'models'/model_files[0])]
        results=subprocess.run(args,input=requests_bytes,stdout=subprocess.PIPE,check=True).stdout
        rendered=[json.loads(l) for l in results.splitlines()]
        tests[k]=fingerprint(rendered)
        programs[k]=dict(binary=hashlib.sha256(tool.read_bytes()).hexdigest(),
                         units={n:hashlib.sha256((src/'src'/n).read_bytes()).hexdigest() for n in ['chat.rs','tokenizer.rs','gguf.rs','serve.rs']})
    assert len(set(tests.values()))==1
    for (idx,q),r in zip(pairs,rendered):
        if idx[:2]==('ferry0',0):schema[idx[2]]=r['tools'][0]
    p=dict(programs=programs,renders=tests,scored=scored,example=schema,
       variants=[dict(key=list(idx),request=hashlib.sha256(wire(q)).hexdigest(),ids=r['tokens']) for (idx,q),r in zip(pairs,rendered)],
       fresh=[dict(key=list(idx),request=hashlib.sha256(wire(q)).hexdigest(),length=len(r['tokens']),sha=fingerprint(r['tokens']))for (idx,q,_),r in zip(fr,rendered[len(pairs):],strict=True)])
    p['report']=summarize(p,plan,read(KIT/'boundary.json'),read(KIT/'rollouts.json'),data,project)
    print(p['report']);print(schema)
    write(KIT/'prefixes.json',p)
