"""Serving comparison at natural delivery and equal output caps. Only synthetic work."""
from paths18 import *
import lab18 as lab,service18 as s,smoke18 as sm,jobs18 as jobs,scale18,contextlib
st=lab.st
TAG={'wide':'warm','both':'reset'}
@contextlib.contextmanager
def backend(p,key):
    kernel=4 if key in TAG else 0
    native=st.instance
    def inst(*a,**kw):
        if kernel:st.OPTIONS['Q18_ROUND']=str(kernel)
        return native(*a,**kw)
    if kernel:scale18.install()
    st.instance=inst
    try:
        with s.serve(p,TAG.get(key,key))as z:
            z['config'].update(test=key,scale=kernel)
            save(p/'config.json',z['config'])
            yield z
    finally:
        st.instance=native;lab.BIN=scale18.ORIGINAL;lab.kernels=scale18.CACHE;lab.check=scale18.CHECK
def lock():
    return freeze(OUT/'work-plan.json',dict(scripts={f:sha(H/f)for f in ('run18.py','jobs18.py','service18.py','smoke18.py','scale18.py','lab18.py')},
      engines=dict(study=sha(H/'study.exe'),scale=sha(H/'scale.exe')),items=jobs.script(),arms=jobs.test_order(),placement=read(OUT/'layers.json'),
      plan='Fresh process per policy, 963 slots, synthetic numerical preload unless stated. No pre-existing profiles in adaptive. No changes to checkpoint or top k. First very short warm-up then 240-token numerical history, identical 112-token timed decoding task and 12 new natural prompts. Switch to 240-token narrative history then same timed task and reversed projects. In an arm we keep one server across the halves. Histories and order varied jointly. All slots explicitly erased between projects. Temperature zero. Every new task is its own project. No reasoning or tools. Cost includes reset at next project. A repeated prompt is not an independent test.',
      arms_key='adaptive uses empty profile, warm uses numerical preload, reset additionally restores at project boundary. high and low protect alternate halves of the layers in each main pool. protected combines high and reset. numbers and story are frozen membership preloads. wide adds 256 grouping to warm. both adds 256 grouping to reset. Judge the last four-way comparison under shared start. Compare the two static sets with the earlier test.',
      primary='Whole text equality (including truncated text) and grade stability across both orders. Also report first-logit equality, pass in each direction, long reads, generated lengths, request times, swaps and reset bytes. A fixed-length match requires exact output count. Never score a cutoff as complete. Each arm has two deliberately capped throughput probes.',
      decision='Test ordinary adaptation and project reset with the native Desktop agent. Add another candidate if it strictly improves stable completions on the 12 over reset and is within 110% of its total wall time, or if its stability at inference calls for a diagnostic. No default or weight training decision here.'))
def one(p,key):
    started=now();t=time.monotonic()
    with backend(p,key)as z:
        rr=[]
        for x in jobs.script():
            a=z['call']('/api/stats')
            y=sm.ask(z,x)
            b=z['call']('/api/stats')
            for k in ('drafts','experts'):
                y[k]=[j-i for i,j in zip(a.get(k)or[0,0],b.get(k)or[0,0])]
            assert b['requests']==a['requests']+1
            rr.append(y);save(p/'visible.json',rr)
    ds=s.inspect(p);ds.update(rows=rr,started=started,at=now(),process_wall=time.monotonic()-t)
    sm.check(ds)
    assert all(x['reset']['reset']==ds['config']['policy']['reset']for x in ds['records'])
    save(OUT/('work-'+key+'.json'),ds)
    return ds
def run():
    print('Plan',lock(),flush=True)
    with st.reserve('work')as root:
        for k in jobs.test_order():
            if (OUT/('work-'+k+'.json')).exists():continue
            r=one(root/k,k)
            print('Complete',k,len(r['rows']),round(r['process_wall'],2),flush=True)
if __name__=='__main__':
    if '--live' in sys.argv:run()
    else:print(lock())
