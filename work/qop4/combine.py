"""Exploratory score assembly. Routes were specified before the first format request."""
from tasks import *
from route import run_files
from proofs import checked
from checks import verify,clean
import grade,time,tempfile
from analyze import tab,differences
import datetime
folder=OUT/'format'
def valid(t,r):
    a=verify(t,r['answer'],r['finish'])
    if a['status']!='pass':return a['status']
    if t['key'] in ('studio','timelog'):
        if checked(t,r['answer'])['decision'] not in ('optimal','correct'):return 'reject'
    return 'pass'
def use(key,mode,basic,guide):
    t=JOBS[key]
    if (key,'first') not in guide:
        original=next(x for x in basic if x['key']==key and x['policy']=='B8')
        return dict(original,policy=mode,decision='ordinary independent reasoning')
    calls=[];dec='guided reasoning';controller=0.;judge='not applied'
    if mode=='C8' and t['check']:
        d=guide[key,'draft'];calls.append(d)
        start=time.perf_counter()
        judge=valid(t,d)
        controller+=time.perf_counter()-start
        if judge=='pass':
            dec='guided fast verified'
        else:
            d=guide[key,'first'];calls.append(d)
            start=time.perf_counter()
            judge=valid(t,d)
            controller+=time.perf_counter()-start
            dec='guided fallback' if judge=='pass' else 'withhold'
    else:
        calls.append(guide[key,'first'])
    end=calls[-1]
    answer=end['answer'] if dec!='withhold' else ''
    cost=sum(r['wall_s'] for r in calls)
    return dict(policy=mode,cohort='fresh',key=key,decision=dec,raw_answer=answer,delivered=clean(answer),
      finish='withhold' if dec=='withhold' else end['finish'],stages=[r['mode']for r in calls],
      tokens=sum(r['timings']['predicted_n']for r in calls),model_and_checks_s=round(cost+controller,7),controller_s=0.,review_s=round(controller,7),judge=judge)
def main():
    plan=read(folder/'recipe.json')
    assert plan['solver']==sha(HERE/'certify.py') and plan['format_protocol']==sha(folder/'protocol.json')
    info=read(folder/'receipts.json')
    assert datetime.datetime.fromisoformat(plan['time']).timestamp() < info['usage'][0]['at']
    guide={(r['key'],r['mode']):r for r in read(folder/'requests.json')if 'grammar'in r['request']}
    assert len(guide)==26
    basic=read(OUT/'deliveries.json')
    baseline=[x for x in basic if x['policy']=='B8' and x['cohort']=='fresh']
    other=[x for x in basic if x['policy']=='R8' and x['cohort']=='fresh']
    choices=[]
    for mode in ('G8','C8'):
        for key,t in JOBS.items():
            if t['cohort']!='fresh':continue
            selected=use(key,mode,basic,guide)
            if 'elapsed' not in selected:
                with tempfile.TemporaryDirectory() as scratch:
                    selected=run_files(selected,Path(scratch)/'effect')
                selected['success']=selected['timely'] and grade.score(t,selected['raw_answer'],selected['finish'],selected['artifact'])
            choices.append(selected)
    output={}
    for mode in ('G8','C8'):
        sel=[x for x in choices if x['policy']==mode]
        output[mode]=dict(summary=tab(sel),vs_B8=differences(baseline,sel),vs_R8=differences(other,sel))
    print(json.dumps(output,indent=2))
    save(folder/'policies.json',dict(limits='Exploratory same-task recombination with manually specified applicability, typed schema, and strengthened public checks. Excludes schema selection, launch and switching. The two solvers only inspect supplied contracts. No new deployed result.',results=output,routes=choices))
if __name__=='__main__':main()
