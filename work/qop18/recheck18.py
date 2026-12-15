"""Check code behavior before and after and count the student's actual test observations."""
from paths18 import *
import projects18 as jobs,agent18,check10
def examples():
    return [dict(args=[a],iterator=True,expected=n)for a,n in [([5,0],1),([0,5],1),([0,1,1,0,0,2],3),([0,0,0],0),([0,1,0],2)]]
def run():
    data={'original':check10.run(jobs.cases()['65']['files']['breaks.py'],'changes',examples())}
    assert [x['observed'] for x in data['original']['cases']]==['1','0','1','0','1']
    for p in sorted((H/'sessions').glob('65?.json')):
        rec=read(p);e=rec['events'][0]
        file=rec['files'].get('breaks.py','')
        try:out=check10.run(file,'changes',examples())
        except (ValueError,RuntimeError)as err:out=dict(status='unverified',error=str(err)[:100])
        tests=[]
        for x in e['trace']:
            if x['event']=='call' and x.get('name','').endswith('check_saved_function'):
                cases=x['args'].get('cases',[])
                res=next((q['value']['output']for q in e['trace'] if q['event']=='tool'and q.get('id')==x['id']),None)
                try:r=json.loads(res)
                except (ValueError,TypeError):r={}
                checks=r.get('cases')or[]
                tests.append(dict(count=len(cases),ran=len(checks),passed=sum(bool(v.get('passed'))for v in checks),sha=r.get('source_sha256'),values=cases))
        data[p.stem]=dict(final=out,checks=tests,runs=sum(t['ran']for t in tests),passed=sum(t['passed']for t in tests),
          unique_calls=len({digest(enc({k:v for k,v in c.items()if k!='expected'}))for t in tests for c in t['values']}),file_sha=digest(file.encode()))
    return dict(cases=examples(),observations=data)
if __name__=='__main__':
    d=run();save(OUT/'zero-check.json',d)
    for k,x in d['observations'].items():print(k,x.get('runs'),x.get('passed'),x.get('unique_calls'))
