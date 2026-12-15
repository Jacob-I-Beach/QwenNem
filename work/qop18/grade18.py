"""Reconcile Desktop calls and measurements. Grade one complete project including follow-ups."""
from paths18 import *
import audit18,projects18 as jobs
def scrub(x):
    if isinstance(x,str):
        return re.sub(r'(?i)[a-z]:[\\/]Users[\\/][^\\/]+[\\/]AppData[\\/]Local[\\/]Temp[\\/]run-[a-z0-9_-]{8}(?![a-z0-9_-])','<research-root>',x)
    if isinstance(x,list):return [scrub(v)for v in x]
    if isinstance(x,dict):return {k:scrub(v)for k,v in x.items()}
    return x
def run_test(v):
    if 'breaks.py' not in v['files']:return dict(passed=False,status='missing')
    import agent18,check10
    try:return check10.run(v['files']['breaks.py'],'changes',jobs.hidden())
    except (ValueError,RuntimeError)as e:return dict(passed=False,status='unavailable',detail=str(e)[:180])
def collect():
    cases={};tests={}
    for tag in sorted((H/'sessions').glob('*.json')):
        if tag.stem.endswith('D'):continue
        d=scrub(read(tag))
        assert d['ticket']==tag.stem and not d['errors']
        cases[d['ticket']]=d
        if tag.stem.startswith('65'):tests[tag.stem]=run_test(d)
    save(OUT/'agent-attempts.json',cases)
    save(OUT/'saved-code.json',tests)
def grade(data,tests):
    plan=read(OUT/'desktop-plan.json');g={};evidence={};matches={}
    for arm,keys,k in plan['order']:
        raw=read(OUT/('desktop-'+k+'.json'))
        assert [key+k for key in keys]==raw['tags']
        assert raw['config']['test']==arm
        j=0
        for key in keys:
            tag=key+k
            case=data[tag]
            v=g[tag]=audit18.grade(case,tests.get(tag))
            calls=audit18.stable_call(case)
            assert len(calls)==v['calls']
            rows=raw['records'][j:j+len(calls)]
            ledger=raw['usage'][j:j+len(calls)]
            for n,(c,l,r) in enumerate(zip(calls,ledger,rows,strict=True)):
                assert c['engine']==l,(c['engine'],l)
                assert r['reset']['reset']==(n==0 and raw['config']['policy']['reset'])
            match=matches.setdefault(key,dict(files=case['initial'],schema=v['schema'],request=v['first_hash'],hashes=[]))
            assert match['files']==case['initial']and match['schema']==v['schema']
            match['hashes'].append(v['first_hash'])
            evidence[tag]=dict(first_record=j,mgmt_ms=sum(r['reset']['micros']for r in rows)*.001,swaps=sum(r['after']['swaps']-r['before']['swaps']for r in rows),
               restored=sum(r['reset']['count']for r in rows),first_hash=rows[0]['before']['hash'],first_logits=rows[0]['logits']['digest'],
               first_n=calls[0]['engine']['prompt_tokens'],first_cache=calls[0]['engine']['cached_tokens'])
            j+=len(calls)
        assert j==len(raw['records'])==len(raw['usage'])
    assert set(g)==set(data)
    for v in matches.values():v['same_input']=len(set(v['hashes']))==1
    return dict(grades=g,measurements=evidence,matches=matches)
def show():
    for tag in sorted((H/'sessions').glob('*.json')):
        x=read(tag)
        print(tag.stem,' '.join(e['stop']for e in x['events']),round(sum(e['wall_s']for e in x['events']),2),[a['name']for e in x['events']for a in e['trace']if a['event']=='call'],str([e['final'][:190] for e in x['events']])[:260])
if __name__=='__main__':
    if '--collect'in sys.argv:
        collect()
        d=grade(read(OUT/'agent-attempts.json'),read(OUT/'saved-code.json'));save(OUT/'observed.json',d)
        print('Starting requests identical',sum(x['same_input']for x in d['matches'].values()))
        for t,x in d['grades'].items():print(t,[k for k in ('core','contract','support','timely','scope') if not x[k]])
    show()
