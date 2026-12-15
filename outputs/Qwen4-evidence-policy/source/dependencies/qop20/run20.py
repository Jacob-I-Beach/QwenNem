"""Reusable single-device runner for the Qwen'Nem v1 anchor. Uses RustingStrata by Vasyl Trefilov."""
from paths20 import *
import contextlib,collections,random,subprocess,tempfile
import service19 as svc,length20,lock20
st=svc.st
PRIMER='Print only QN-TEST.'
def require():
    assert lock20.build()==read(RESULTS/'integrity.json')['protocol']
    assert not read(RESULTS/'prior-audit.json')['exact_matches']
    assert not (H/'pause').exists()
    svc.lab.check()
def request(z,key,msg,high,limit=1536,reset=True,timeout=160):
    st.idle()
    if (H/'pause').exists():raise RuntimeError('Paused')
    if reset:svc.boundary(z,True)
    q=dict(model='qwen4-local',messages=msg,temperature=0,seed=84751,max_tokens=limit,stream=False,reasoning_effort='xhigh'if high else'none',
          chat_template_kwargs={'enable_thinking':high})
    if high:q.update(thinking_budget=896)
    before=time.perf_counter();rc=z['call']('/v1/chat/completions',q,timeout=timeout)
    elapsed=time.perf_counter()-before
    a=rc['choices'][0];usage=rc['usage'];tm=rc['timings']
    text=a['message'].get('content')or''
    assert '<think>'not in text and '</think>'not in text
    assert not a['message'].get('tool_calls')
    return dict(id=key,request=digest(enc(q)),input_hash=digest(enc(msg)),mode='high'if high else'direct',wall=elapsed,stop=a['finish_reason'],text=text,
        input=usage['prompt_tokens'],output=usage['completion_tokens'],cached=tm.get('cache_n',0),
        read=tm['prompt_ms']/1000,decode=tm['predicted_ms']/1000,reasoning_chars=len(a['message'].get('reasoning_content')or''))
def record(p,rows):
    d=svc.inspect(p);d.update(replies=rows,finished=now())
    assert all((r['input'],r['output'],r['cached'])==(m['prompt_tokens'],m['completion_tokens'],m['cached_tokens'])for r,m in zip(rows,d['usage'],strict=True))
    return d
@contextlib.contextmanager
def worker(p,placement,overlay=None):
    if overlay is None:
        with svc.serve(p,placement)as z:yield z
    else:
        # Exactly the qop19 format. Check file/manifest, aligned shape, tensor, type and digest before loading.
        assert overlay.parent.resolve().is_relative_to(O.resolve())and not overlay.is_symlink()
        d=read(overlay);blob=overlay.parent/'expert.q8'
        assert d==dict(format='same-layout-gguf-v1',source='expert.q8',tensors={'blk.39.ffn_down_shexp.weight':dict(offset=0,span=1114112,dims=[512,2048],ty=8)})
        assert blob.stat().st_size==1114112 and not blob.is_symlink()and read(overlay.parent/'measurements.json')['digest']==sha(blob)
        assert sha(LAST/'paired.exe')==read(PRIOR/'paired-build.json')['digest']
        old=st.instance
        def new(*a,**kw):
            st.EXE=LAST/'paired.exe'
            st.OPTIONS['RS16_OVERLAY']=str(overlay)
            return old(*a,**kw)
        st.instance=new
        try:
            with svc.serve(p,placement)as z:
                assert 'research tensor overlay: 1 validated bindings'in (p/'stderr.log').read_text('utf8',errors='replace')
                z['config'].update(overlay_digest=sha(blob))
                save(p/'config.json',z['config']);yield z
        finally:st.instance=old
def smoke(root):
    readings=[]
    for cond in ('stock','adaptive'):
        p=root/cond
        with worker(p,cond)as z:
            rr=[request(z,'control'+str(i),[dict(role='user',content=t)],False,24)for i,t in enumerate([PRIMER,'Give the word stone in uppercase and nothing else.'])]
        readings.append(record(p,rr))
    equal=all((q['text'],q['stop'],q['request'],q['input'],q['output'])==(v['text'],v['stop'],v['request'],v['input'],v['output'])for q,v in zip(*[m['replies']for m in readings]))
    save(RESULTS/'release-check.json',dict(cases=readings,equal=equal))
    assert equal
def direct(root,result,policy='numbers',overlay=None):
    plan=read(SUITE/'protocol.json');inputs=read(SUITE/'inputs.json')['capability']
    p=root/'capability'
    with worker(p,policy,overlay)as z:
        rr=[request(z,'primer',[dict(role='user',content=PRIMER)],False,24)]
        for i,t in enumerate(plan['series']):
            v=request(z,t['id'],inputs[t['id']],t['mode']=='high')
            rr.append(v);save(p/'answers.json',rr)
            if (i+1)%8==0:print('Capability',i+1,'of 64',round(sum(x['wall']for x in rr[1:])),now(),flush=True)
    d=record(p,rr);save(result/'capability.json',d)
def archive(root,result,policy='numbers',overlay=None):
    p=root/'archive';rr=[];tmp=[]
    with worker(p,policy,overlay)as z:
        first=length20.prepare(z,SUITE)
        msgs=[dict(role='system',content=length20.SYSTEM)]
        for n,(k,t,_)in enumerate(length20.TASKS):
            msgs.append(dict(role='user',content=first if n==0 else t))
            out=request(z,k,msgs,False,160,reset=n==0,timeout=680)
            rr.append(out);save(p/'answers.json',rr)
            print('Archive',k,out['input'],out['cached'],round(out['wall'],3),now(),flush=True)
            msgs.append(dict(role='assistant',content=out['text']))
    d=record(p,rr);save(result/'archive.json',d)
    assert rr[0]['input']==131072 and not rr[0]['cached'] and all(x['cached']>=131000 for x in rr[1:])
def run():
    require();st.ROOT_BENCH=W
    stage='start'
    with st.reserve(stage)as root:
        smoke(root)
        direct(root,RESULTS)
        archive(root,RESULTS)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:require();print('Baseline ready',st.status(),shutil.disk_usage(H).free//2**20)
