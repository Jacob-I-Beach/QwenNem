"""Evaluate proposed operations with isolated effects. Routing only consumes public checks. Grade after selection."""
from tasks import *
from checks import rescue,clean,effect
import time
ROUTES=['F8','B8','B12','T8','R8','R12']
def name(r):return f'{r["block"]}-{r["index"]:02d}'
def dispatch(policy,key,by,preview=False):
    t=JOBS[key]
    draft=by['draft',8,key]
    stages=[]
    def add(r,validate=False):
        stages.append(dict(id=name(r),model_s=r['wall_s'],check_s=r['check_s'] if validate else 0,
            completion=r['timings']['predicted_n'],near_cap=r['near_cap'],action=r['mode']))
        return r
    reason='single'
    if policy=='F8':
        r=add(draft)
    elif policy in ('B8','B12'):
        r=add(by['first',int(policy[1:]),key])
    elif policy in ('T8','R8','R12'):
        if t['check'] is None:
            r=add(by['first',8,key]);reason='no check, reason directly'
        else:
            r=add(draft,True)
            reason='accept fast' if r['check']['status']=='pass' else 'verify again'
            if r['check']['status']=='reject':
                r=add(by['fix' if policy=='T8' else 'redo',int(policy[1:]),key],True)
                if r['check']['status']=='reject':reason='second rejection'
    else:raise ValueError(policy)
    terminal=r['answer'];finish=r['finish'];guard=None
    start=time.perf_counter()
    if reason=='second rejection':
        guard=rescue(t,terminal)
        if guard and guard['state'] in ('certified','derived'):
            terminal=guard['text'].splitlines()[0];finish='stop';reason='verified ticket recovery'
        else:
            terminal='';finish='withhold';reason='withhold'
    shown=clean(terminal)
    elapsed=sum(s['model_s']+s['check_s'] for s in stages)
    cpu=time.perf_counter()-start
    return dict(policy=policy,key=key,stages=stages,raw_answer=terminal,delivered=shown,decision=reason,
                finish=finish,model_and_checks_s=round(elapsed,7),controller_s=round(cpu,7),
                tokens=sum(s['completion']for s in stages),guard=guard)
def run_files(route,directory):
    t=JOBS[route['key']]
    required=t['mode']=='file'
    ok=route['finish']=='stop' and route['model_and_checks_s']+route['controller_s']<=90
    start=time.perf_counter()
    f=effect(t,route['raw_answer'] if ok else '',directory) if required else None
    effect_s=time.perf_counter()-start if required else 0.
    route['artifact']=f
    route['file_s']=round(effect_s,7)
    route['elapsed']=round(route['model_and_checks_s']+route['controller_s']+route['file_s'],7)
    route['timely']=route['elapsed']<=90
    return route
def single(r,directory):
    route=dict(key=r['key'],stages=[],raw_answer=r['answer'],finish=r['finish'],model_and_checks_s=r['wall_s'],controller_s=0)
    return run_files(route,directory)
