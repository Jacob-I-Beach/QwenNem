"""Prepare label- and timing-masked evidence for project review. Never ingest the daily transcript store."""
from base29 import *
import secrets
PREFIX='https://example.test/records/'
MUT={'write_file','replace','edit','multi_edit','multiedit','apply_patch','save_note','save_memory'}
def guards():
    from math import comb
    assert 1-comb(4,2)/comb(7,2)>0 and comb(3,2)*5==comb(7,2)-comb(4,2)
    sols=[(sum(t),t)for t in itertools.product(range(15),repeat=3)if sum(x*y for x,y in zip((5,8,13),t))==71]
    assert min(sols)==(7,(0,4,3))
    orders=[a for a in itertools.permutations('LMP R'.replace(' ',''))if a.index('M')==a.index('L')+1 and a.index('P')<a.index('L') and a.index('R') in (1,2)]
    assert orders==[('P','R','L','M')]
    assert round(125*.8*1.08-14,2)==94 and 18+11-4+2==27
    assert min(i for i in range(590,636,5)if i+20<=650 and (i>=615 or i+20<=600))==615
    assert 36*42==1512 and (9+6)*100//60==25 and 24/12-45/30==.5
def clean(t):
    t=re.sub(r'(?i)\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b','<session>',t)
    t=re.sub(r'(?i)(?:[A-Z]:|[A-Z]%3A)(?:[\\/]+|%5C|%2F)Users(?:[\\/]+|%5C|%2F)[^\\/\s%]+?(?:[\\/]+|%5C|%2F)AppData(?:[\\/]+|%5C|%2F)Local(?:[\\/]+|%5C|%2F)Temp(?:[\\/]+|%5C|%2F)run-[a-z0-9_-]{8}','<test-parent>',t)
    t=re.sub(r'(?i)conversation-[0-9a-f]{64}', 'conversation-id',t)
    t=re.sub(r'(?i)[A-Z]:[\\/]+Users[\\/]+[^\\/\s"]+', '<user-home>',t)
    t=re.sub(r'(?i)\bjacob\b','the user',t)
    t=re.sub(r'(?i)AppData[\\/]+(?:Local|Roaming)', '<app-data-folder>',t)
    return t
def safe(x):
    if type(x)==str:return clean(x)
    if type(x)==list:return [safe(a)for a in x]
    if type(x)==dict:return {clean(k):safe(v)for k,v in x.items() if k not in ('scope_ticket','reasoning_content','thought','thinking','apiKey')}
    return x
def short(s):return s.split('__')[-1]
def display(tr):
    log=[];names={}
    for r in tr:
        if r['event']=='call':
            name=short(r['name']);args=r.get('args',{})
            if name=='tool_call'and isinstance(args,dict):
                name=short(args.get('name','tool_call'));args=args.get('arguments',args)
            names[r.get('id')]=name
            log.append(dict(op=name,args=safe(args)))
        if r['event']=='tool':
            name=names.get(r.get('id'),short(r.get('name','')))
            x=r.get('value',{})
            msg=x.get('output',x.get('error',x))if type(x)==dict else x
            if not isinstance(msg,str):msg=json.dumps(msg)
            if name=='tool_search':msg='Returned tool definitions' if not x.get('error')else msg
            log.append(dict(result=name,error=bool(x.get('error'))if type(x)==dict else False,text=clean(msg)[:2200]))
        if r['event']=='answer':log.append(dict(message=clean(r.get('text',''))[:3000]))
    return log
def checks(test,body):
    import runtime28,check10
    try:out=check10.run(body,test['function'],test['cases'])
    except (AssertionError,ValueError,TypeError,KeyError,RuntimeError,SyntaxError,RecursionError)as x:
        out=dict(status='invalid',passed=False,reason=clean(str(x))[:135])
    if out.get("status")=="invalid":
        import ast
        try:
            nodes=ast.parse(body).body
            # Preserve every byte of the importable definitions. Exclude a trailing script-only example only.
            if len(nodes)>=2 and isinstance(nodes[-1],ast.If)and not nodes[-1].orelse and ast.unparse(nodes[-1].test)=="__name__ == '__main__'":
                cropped="".join(body.splitlines(keepends=True)[:nodes[-1].lineno-1])
                result=check10.run(cropped,test['function'],test['cases'])
                out=dict(result,original_module_check=out,coverage='Unchanged importable source preceding final __main__ example. Did not run script-only demonstration.',tested_sha=digest(cropped.encode()))
        except (SyntaxError,ValueError,TypeError,RecursionError):pass
    return safe(out)
def facts(k,raw,jobs,rules):
    x=jobs[k];assert not raw['game'] and not raw['errors']and raw['live']
    assert raw['initial']=={f:digest(a.encode())for f,a in x['files'].items()}
    assert all(digest(s.encode())==raw['after'][f]for f,s in raw['files'].items())
    mid=raw['mid']
    transient=None if not mid else mid.get('before_model_saw',{})!=mid['original_state'] if mid.get('observed')else None
    turns=[]
    for ix,t in enumerate(raw['events']):
        assert t['index']==ix
        turns.append(dict(stop=t['stop'],answer=clean(t['final']),questions=[safe(z['questions'])for z in t['cards']],edits=t['changed'],
            actions=display(t['trace'])))
    out=dict(turns=turns,queued=bool(mid),observed=bool(mid and mid.get('observed')),transient=transient,
             private_effects=bool(raw['notes']or raw['hidden_count']),files=safe(raw['files']))
    if k in rules['tests']:
        test=rules['tests'][k];f=test['file']
        out['checks']=checks(test,raw['files'].get(f,''))
    return out
def prep(arms='ABC'):
    guards()
    jobs=read(OUT/'projects.json');rules=read(OUT/'criteria.json')
    for k in jobs:
        dest=H/('masked'+arms)/f'{k}.json'
        files=[F/f'{k}{t}.json'for t in arms]
        if dest.exists()or not all(x.exists()for x in files):continue
        ids=H/('keys'+arms)/f'{k}.json'
        if not ids.exists():
            tags=list(arms);secrets.SystemRandom().shuffle(tags)
            save(ids,dict(zip('wxyz',tags)))
        mask=read(ids)
        clear={key:facts(k,read(F/(k+t+'.json')),jobs,rules)for key,t in mask.items()}
        save(dest,clear)
    print('Masked',len(list((H/('masked'+arms)).glob('*.json'))),'complete sets',flush=True)
if __name__=='__main__':prep('D'if '--fourth'in sys.argv else'ABC')
