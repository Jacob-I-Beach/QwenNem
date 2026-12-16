"""Run the original student on the identical strict teacher tasks. Training material only."""
from audition27 import play,providers
from course27 import *
import runtime27 as runtime
def plan_student():
    return freeze(OUT/'student-plan.json',dict(prompt_bank=sha(OUT/'teaching-tasks.json'),teacher_program=sha(H/'audition27.py'),
        driver=sha(H/'student27.py'),weights=sha(OUT/'export-lock.json'),rule='Run the original student on all 64 teacher prompts with identical source schemas, deterministic lookup and strict grader, in direct mode at 144 tokens like local candidates. Match to accepted hosted and local task IDs. Repeat with complete R3 on those training prompts for an in-sample check only. Do not change training, checkpoint choice or exam scores. No paid model, change of weights or training decision after observing the exam.'))
def run():
    print(plan_student(),flush=True)
    pool=records()
    with runtime.st.reserve('teacher-control')as root:
        for tag in ['original','complete']:
            dest=OUT/'student'/(tag+'.json')
            if dest.exists():continue
            path=root/tag
            with runtime.use(path,tag)as z:
                def send(ident,q):
                    body=dict(model='qwen4-local',messages=q['messages'],tools=q['tools'],temperature=0,max_tokens=144,
                        reasoning_effort='none',seed=2739,chat_template_kwargs=dict(enable_thinking=False))
                    return z['call']('/v1/chat/completions',body,timeout=75)
                rows=[]
                for i,(key,card)in enumerate(pool.items()):
                    runtime.srv.boundary(z,True)
                    trial=play(card,tag,send)
                    trial['query_hash']=digest(trial.pop('query').encode())
                    trial['answer_hash']=digest(trial.pop('reply').encode())
                    rows.append(trial)
                    if (i+1)%8==0:
                        save(path/'partial.json',rows)
                        print(tag,i+1,sum(v['accepted']for v in rows),now(),flush=True)
            ledger=runtime.srv.inspect(path)
            reqs=[q for x in rows for q in x['requests']]
            assert len(reqs)==len(ledger['usage'])==len(ledger['records'])
            for q,u in zip(reqs,ledger['usage']):
                assert q['prompt']==u['prompt_tokens']and q['output']==u['completion_tokens']
            masks={v[k]['mask']for v in ledger['records']for k in ['before','prefilled','after']};assert len(masks)==1
            save(dest,dict(rows=rows,config=ledger['config'],engine_usage=ledger['usage'],mask_hash=digest(masks.pop().encode())))
def summary():
    teachers=read(OUT/'auditions.json')['stages'];review=read(OUT/'teacher-review.json')['teachers']
    def student(t):
        rows=read(OUT/'student'/(t+'.json'))['rows']
        return {r['id']for r in rows if r['accepted']}
    base=student('original');complete=student('complete')
    by={}
    for teacher,a in review.items():
        good=set(teachers[teacher+'-strict']['ids'])
        orig_miss=good-base;kept=set(a['selected_tasks'])
        by[teacher]=dict(correct=len(good),agreed_success=len(good&base),only_teacher=sorted(orig_miss),
         only_student=sorted(base-good),used=len(kept),used_on_original_miss=sorted(kept-base),used_on_recovered=sorted((kept-base)&complete))
    all_good={q for n in review for q in teachers[n+'-strict']['ids']}
    out=dict(original=len(base),complete=len(complete),both=len(base&complete),gains=sorted(complete-base),losses=sorted(base-complete),
         any_teacher_only=sorted(all_good-base),original_only=sorted(base-all_good),teachers=by,
         scope='Identical question and tool/acceptance contract, different model runtimes and response budgets. Passing this grader establishes a verified single-query path. Several legitimate calls may fail. The R3 check reuses its training tasks and is not an independent test of general intelligence, distillation gain, or teacher superiority.')
    save(OUT/'teacher-overlap.json',out)
    print(out['original'],out['complete'],len(out['gains']),len(out['losses']),len(out['any_teacher_only']),[(t,len(v['only_teacher']),len(v['only_student']))for t,v in by.items()])
if __name__=='__main__':
    if '--live'in sys.argv:run();summary()
    elif '--score'in sys.argv:summary()
    else:print(plan_student())
