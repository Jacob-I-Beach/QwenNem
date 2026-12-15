"""Live interrupted prefix replay. A transport test, separate from agent behavior."""
from paths18 import *
import service18 as svc,lab18 as lab,subprocess,types,psutil
st=lab.st
def requests():
    sys0='You are maintaining this synthetic index. Use the current signed entries for the user response.\n'+'\n'.join(f'Unit {i+1:04d} received letter {chr(65+i%23)}. Routine reference only, no project assignment.' for i in range(395))
    index='\n'.join(f'Journal {i:04d}. Key J-{i+1000}. Listed in the prior quarterly cycle.'for i in range(102))
    goal='Current signed key is TEA-714. Reply only with the current key.'
    sysh='For the local help menu return the requested field only.\n'+'\n'.join(f'Template row {i+1}: Color slot {1+(i%7)}. No change to the default.'for i in range(293))
    def msg(role,content):return dict(role=role,content=content)
    front=[msg('system',sys0),msg('user',index+'\n'+goal)]
    helper=[msg('system',sysh),msg('user','What is the third lower-case letter of the English alphabet? Only the letter.')]
    next1=front+[msg('assistant','TEA-714'),msg('user','Now it is signed as OAR-218. Reply only with that new key.')]
    next2=next1+[msg('assistant','OAR-218'),msg('user','Use the latest signed key, and return just the three digits.')]
    return [dict(id=k,messages=q,want=w)for k,q,w in [('initial',front,'TEA-714'),('helper',helper,'c'),('return',next1,'OAR-218'),('helper2',helper[:-1]+[msg('user','Which lower-case letter follows c? Reply with the letter only.')],'d'),('second',next2,'218')]]
def plan():
    return freeze(OUT/'parking-plan.json',dict(trigger=sha(H/'sessions/66A.json'),driver=sha(H/'park18.py'),items=requests(),order=[0,4096],
     hypothesis='The two auxiliary requests in the previously timed-out personal preference case coincided with full rereads. Test a synthetic alternating chat at similar sizes with exactly matched history supplied at every call. Predict more source tokens reused and less total input time on the two returns with a 4096 MiB parked prompt budget (ordinary launcher limit) than zero (earlier isolated test setting).',
     separation='One stock binary per cache setting, no interventions, native preload numerical with expert swaps disabled, no setting changes on the daily assistant. No erasure within the five requests. The history after each return always contains the intended short scripted previous response regardless of actual output. Grade the latest value separately. This cannot establish the final outcome of a live agent case with a different tool budget.'))
def run():
    plan();lab.check()
    native=st.subprocess
    with st.reserve('park')as root:
        for mib in [0,4096]:
            key='park'+str(mib);folder=root/key
            st.EXE=lab.STOCK;st.CACHE=lab.kernels(folder.with_name(key+'-cache'),'numerical')
            st.OPTIONS=dict(STRATA_ADAPT_EVERY='0',STRATA_PREFILL_PROTECT='strict')
            def launch(cmd,*a,**kw):
                assert cmd[0]==str(lab.STOCK) and cmd[cmd.index('--cache-ram')+1]=='0'
                actual=list(cmd);actual[actual.index('--cache-ram')+1]=str(mib)
                return native.Popen(actual,*a,**kw)
            st.subprocess=types.SimpleNamespace(Popen=launch,DEVNULL=native.DEVNULL,CREATE_NO_WINDOW=native.CREATE_NO_WINDOW,TimeoutExpired=native.TimeoutExpired)
            try:
                with st.instance(folder,chunk=2048,fixed=False,capacity=None,mtp=1)as z:
                    proc=psutil.Process(z['pid']);cli=proc.cmdline()
                    assert int(cli[cli.index('--cache-ram')+1])==mib and z['config']['slots']==963
                    z['config'].update(cache_ram=mib,checked_process=True,profile='numerical',adapt_every=0)
                    save(folder/'config.json',z['config'])
                    rows=[]
                    for t in requests():
                        st.idle()
                        q=dict(messages=t['messages'],model='qwen4-local',seed=84751,temperature=0,max_tokens=32,reasoning_effort='none',chat_template_kwargs=dict(enable_thinking=False))
                        start=time.monotonic()
                        r=z['call']('/v1/chat/completions',q,timeout=130)
                        v=r['choices'][0];s=v['message'].get('content')or''
                        row=dict(id=t['id'],request=digest(enc(q)),text=s,stop=v['finish_reason'],ok=s.strip()==t['want']and v['finish_reason']=='stop',
                           ms=r['timings']['prompt_ms'],n=r['usage']['prompt_tokens'],cached=r['timings'].get('cache_n',0),wall=time.monotonic()-start,rss=proc.memory_info().rss)
                        rows.append(row);print(mib,t['id'],row['n'],row['cached'],row['ok'],round(row['wall'],2),flush=True)
            finally:st.subprocess=native;st.OPTIONS={}
            ll=svc.ledger(folder)
            assert all((v['n'],v['cached'])==(m['prompt_tokens'],m['cached_tokens'])for v,m in zip(rows,ll,strict=True))
            save(OUT/(key+'.json'),dict(config=z['config'],rows=rows,ledger=ll))
def analyze():
    out={};baseline=None
    for k in ('park0','park4096'):
        a=read(OUT/(k+'.json'));seq=a['rows'];ret=seq[2::2]
        ids=[(r['request'],r['n'])for r in seq]
        if baseline:assert ids==baseline
        baseline=ids
        out[k]=dict(n=sum(v['n']for v in ret),cached=sum(v['cached']for v in ret),time_return=sum(v['wall']for v in ret),
          prefill_s=sum(v['ms']for v in ret)/1000,total=sum(v['wall']for v in seq),hits=sum(v['ok']for v in seq),responses=[v['text']for v in seq])
    return out
if __name__=='__main__':
    print(plan())
    if '--live'in sys.argv:run();save(OUT/'parking-results.json',analyze());print(analyze())
