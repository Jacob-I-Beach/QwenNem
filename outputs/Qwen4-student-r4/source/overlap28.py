"""Local student on exactly the same 80 development cases as the hosted candidates. In-sample only."""
from tasks28 import *
from audition28 import solve
import runtime28 as rt
def design():
    return freeze(OUT/'overlap-plan.json',dict(code=sha(H/'overlap28.py'),bank=sha(OUT/'lesson-bank.json'),previous=sha(OUT/'teacher-results.json'),
       design='R3 reference and R4 in-sample, both direct, temperature zero, 144 tokens per response, two rounds, same validation. Hosted high/max are different conditions. Identify complementarity and teacher-only examples. No new training labels or selection.'))
def run():
    design();pool=cases()
    with rt.st.reserve('overlap')as host:
        for tag in ['r3','r4']:
            f=OUT/'overlap'/(tag+'.json')
            if f.exists():continue
            rows=[];loc=host/tag
            with rt.use(loc,tag)as z:
                def send(msg,t,turn):
                    return z['call']('/v1/chat/completions',dict(model='qwen4-local',messages=msg,tools=t,temperature=0,seed=45027,max_tokens=144,reasoning_effort='none',chat_template_kwargs=dict(enable_thinking=False)),timeout=75)
                for j,v in enumerate(pool.values()):
                    rt.srv.boundary(z,True)
                    q=solve(v,send)
                    rows.append(dict(id=q['id'],kind=q['kind'],first_ok=q['first_ok'],clean=q['clean'],success=q['success'],ops=[u['op']for u in q['actions']],end=q['end'],hash=digest(enc(q)),requests=q['requests']))
                    if (j+1)%10==0:
                        save(loc/'partial.json',rows)
                        print(tag,j+1,sum(x['success']for x in rows),now(),flush=True)
            d=rt.srv.inspect(loc);assert len(d['usage'])==sum(len(v['requests'])for v in rows)
            for a,b in zip([q for row in rows for q in row['requests']],d['usage'],strict=True):
                assert a['prompt']==b['prompt_tokens']and a['output']==b['completion_tokens']
            save(f,dict(rows=rows,config=d['config'],ledger=d['usage']))
def score(path):
    all_rows={k:v['rows']for k,v in read(path/'teacher-results.json')['trials'].items()}
    for tag in ['r3','r4']:all_rows[tag]=read(path/'overlap'/(tag+'.json'))['rows']
    good={k:{x['id']for x in rows if x['success']}for k,rows in all_rows.items()}
    union=set.union(*(v for k,v in good.items()if k.startswith('deepseek')))
    return dict(results={k:dict(correct=len(v),clean=sum(x['clean']for x in all_rows[k]),candidate_only=sorted(v-good['r3']),parent_only=sorted(good['r3']-v))for k,v in good.items()},
     all_teachers_only=sorted(union-good['r3']),parent_only=sorted(good['r3']-union),
     details='R3 is the parent. R4 was trained on these examples or their related views. This comparison cannot measure transfer or global teacher quality.')
if __name__=='__main__':
    if '--live'in sys.argv:
        run();res=score(OUT);save(OUT/'overlap-results.json',res)
        print([(k,v['correct'],len(v['candidate_only']),len(v['parent_only']))for k,v in res['results'].items()])
    else:print(design())
