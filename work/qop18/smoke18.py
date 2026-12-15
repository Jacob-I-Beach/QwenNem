"""Probe the actual server path against the daily release and a movement check after two different histories."""
from paths18 import *
import service18 as s
st=s.st
def ask(z,item,first=True):
    s.boundary(z,first)
    q=dict(model='qwen4-local',temperature=0,seed=84751,max_tokens=item.get('limit',96),messages=item['messages'],stream=False,
           reasoning_effort='none',chat_template_kwargs={'enable_thinking':False})
    start=time.perf_counter()
    a=z['call']('/v1/chat/completions',q,timeout=125)
    wall=time.perf_counter()-start
    result=a['choices'][0]
    tok=a['usage']
    tm=a['timings']
    assert not tm.get('cache_n',0) and not result['message'].get('reasoning_content')
    txt=result['message'].get('content')or''
    return dict(id=item['id'],request=digest(enc(q)),text=txt,sha=digest(txt.encode()),out=tok['completion_tokens'],n=tok['prompt_tokens'],stop=result['finish_reason'],
        wall=wall,read=tm['prompt_ms']/1000,decode=tm['predicted_ms']/1000)
def check(ds):
    rr=ds['rows']
    assert all((r['n'],r['out'],0)==(v['prompt_tokens'],v['completion_tokens'],v['cached_tokens']) for r,v in zip(rr,ds['usage'],strict=True))
def run():
    items=read(PRIOR/'mixed-plan.json')['items']
    hist=read(PRIOR/'stability-plan.json')['primers']
    cases=[hist['N'][0],hist['N'][1],items[3],items[7],hist['T'][2],items[3],items[7]]
    arms=['stock','adaptive','reset']
    freeze(OUT/'smoke-plan.json',dict(script=sha(H/'smoke18.py'),lab=sha(H/'lab18.py'),service=sha(H/'service18.py'),items=cases,arms=arms,
      test='Use fresh empty profiles in the unmodified binary and research adaptive. Repeat selected prompts with the preloaded project reset using complete slot byte readback. Exclude from service timing.'))
    allruns={}
    with st.reserve('smoke')as folder:
        for arm in arms:
            p=folder/arm
            with s.serve(p,arm,audit=arm=='reset')as z:
                rr=[ask(z,v) for v in cases]
            ds=s.inspect(p);ds['rows']=rr;check(ds);save(OUT/('control-'+arm+'.json'),ds)
            allruns[arm]=ds
            print(arm,[x['out']for x in rr],flush=True)
    s1,s2,d=[allruns[a]for a in arms]
    assert all((a['sha'],a['stop'],a['request'])==(b['sha'],b['stop'],b['request']) for a,b in zip(s1['rows'],s2['rows'],strict=True))
    assert all(d['rows'][i]['sha']==d['rows'][i+3]['sha']for i in [2,3])
    assert all(r['reset']['reset']and r['audit']['size']>0 for r in d['records'])
    print('Control passed, restoration sizes', [r['reset']['count']for r in d['records']])
if __name__=='__main__':run()
