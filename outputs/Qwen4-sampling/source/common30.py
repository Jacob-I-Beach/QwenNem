"""Restore the published sampler in isolated local trials, never edit the daily settings."""
from pathlib import Path
import sys,os,json,time,hashlib,collections,re,copy,math,contextlib,statistics,subprocess,random,tempfile,shutil,datetime
H=Path(__file__).resolve().parent;P=H.parent;ROOT=P.parent;O=ROOT/'outputs'
OLD=P/'qop29';PRE=P/'qop28';RUN=H/'runs';F=H/'sessions'
OUT=O/'Qwen4-sampling';APP=O/'Qwen4-local'
for a in [PRE,OLD]:sys.path.insert(0,str(a))
from base29 import read,enc,digest,now,save
import agent29 as agent
d=agent.d;r=agent.r;st=r.st;st.ROOT_BENCH=RUN
ENGINE=APP/'runtime/rustingstrata.exe'
SEEDS=[47117,86431,159337]
ACTIVE=dict(temperature=1.0,top_p=.95,top_k=20,min_p=0.,presence_penalty=0.,repeat_penalty=1.)
DIRECT=dict(ACTIVE,temperature=.7,top_p=.80,presence_penalty=1.5)
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def freeze(p,x):
    value=json.loads(enc(x))
    if p.exists():assert read(p)==value,p
    else:save(p,value)
    return sha(p)
def sampler(mode):
    if mode=='greedy':return {}
    if mode=='thinking':return ACTIVE.copy()
    if mode=='direct':return DIRECT.copy()
    raise ValueError(mode)
def expect(q):
    defaults=dict(temp=0.,top_k=0,top_p=1.,min_p=0.,presence=0.,frequency=0.,repeat=1.)
    for k,x in zip(defaults,['temperature','top_k','top_p','min_p','presence_penalty','frequency_penalty','repeat_penalty']):
        if q.get(x)is not None:defaults[k]=q[x]
    return defaults
def samples(path):
    lines=(path/'stderr.log').read_text('utf8',errors='replace').splitlines()
    return [{k:float(x) for k,x in re.findall(r'\b(temp|top_k|top_p|min_p|presence|frequency|repeat)=([-0-9.e+]+)',s)}
           for s in lines if 'sampling: temp='in s]
def check_samples(rows,log):
    assert len(rows)==len(log),(len(rows),len(log))
    for a,s in zip(rows,log,strict=True):
        assert s==a['sampler'],(s,a['sampler'])
@contextlib.contextmanager
def use(path):
    st.idle()
    assert sha(ENGINE)==read(O/'Qwen4-evidence-policy/postflight.json')['ordinary']['runtime']
    st.EXE=ENGINE
    st.CACHE=r.srv.lab.kernels(path.with_name(path.name+'-cache'),'numerical')
    st.OPTIONS=dict(STRATA_ADAPT_EVERY='0',STRATA_PREFILL_PROTECT='strict')
    try:
        with st.instance(path,chunk=2048,fixed=True,capacity=None,mtp=1)as z:
            z['config'].update(policy=dict(reset=False,profile='numerical',fixed_flag=True),sampler_source='explicit request or 1.8.0 defaults')
            z['marker']=path/'project.start'
            assert z['config']['engine']==sha(ENGINE)
            save(path/'config.json',z['config'])
            d.ACTIVE.clear();d.ACTIVE.update(z)
            yield z
    finally:st.OPTIONS={}
def request(z,prompt,mode,effort,seed,limit=128):
    st.idle()
    r.srv.boundary(z,True)
    q=dict(model='qwen4-local',messages=[dict(role='user',content=prompt)],stream=False,max_tokens=limit,
        reasoning_effort=effort,seed=seed,**sampler(mode))
    start=time.perf_counter();v=z['call']('/v1/chat/completions',q,timeout=160)
    wall=time.perf_counter()-start
    ans=v['choices'][0]['message'];u=v['usage'];stop=v['choices'][0]['finish_reason']
    text=ans.get('content')or''
    assert '<think>'not in text and '</think>'not in text
    return dict(mode=mode,effort=effort,seed=seed,request=digest(enc(q)),sampler=expect(q),answer=text,stop=stop,
       input=u['prompt_tokens'],generated=u['completion_tokens'],wall=wall,reasoning_chars=len(ans.get('reasoning_content')or''))
def reconcile(path,rows):
    log=samples(path);ledger=r.srv.ledger(path)
    check_samples(rows,log)
    for v,u in zip(rows,ledger,strict=True):assert (v['input'],v['generated'])==(u['prompt_tokens'],u['completion_tokens'])
    return dict(rows=rows,applied=log,ledger=ledger,config=read(path/'config.json'))
def smoke():
    plan=[('greedy','none',SEEDS[0]),('thinking','xhigh',SEEDS[0]),('direct','none',SEEDS[0]),('direct','none',SEEDS[1]),('direct','none',SEEDS[0]),('thinking','high',SEEDS[2]),('greedy','none',SEEDS[0])]
    prompt='Invent a name for a tiny bookstore near the sea. Give only its three-word name.'
    with st.reserve('precheck')as root:
        path=root/'smoke';rows=[]
        with use(path)as z:
            for m,e,s in plan:
                v=request(z,prompt,m,e,s,152)
                rows.append(v);save(path/'partial.json',rows);print(m,e,s,v['stop'],v['answer'][:75],v['generated'],round(v['wall'],2),flush=True)
        t=reconcile(path,rows)
        t.update(prompt=prompt,repeat_direct=rows[2]['answer']==rows[4]['answer'],repeat_greedy=rows[0]['answer']==rows[6]['answer'])
        save(OUT/'smoke.json',t);print('Runtime confirmed',t['repeat_direct'],t['repeat_greedy'],now(),flush=True)
if __name__=='__main__':smoke()
