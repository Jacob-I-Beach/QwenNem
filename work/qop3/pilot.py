"""Greedy, single-GPU, eight-expert-anchored width pilot. Stock files and runtime stay unchanged."""
from cases import *
from scoring import tests,grade,EXPECTED
import run as lab
import numpy as np,os,time,shutil,json
from inspect_probe import ITEM,RAW,LOGIT
def lock():
    tests()
    p=DEST/'protocol.json'
    rec=dict(date='2026-12-12',purpose='Controlled active-width and reference-mass feasibility test on ordinary hardware after the eight-expert observation gate.',
      source='Pinned RustingStrata 1.8.0 research branch using SC117 abliterated UD-IQ4_XS on the original desktop. Text only. No change to model files or the live app.',
      settings='CUDA, Q8 KV at 135168 capacity, fixed 630 expert slots, 2048-token chunks, eight CPU workers, greedy, no MTP, effort none, 64 output tokens, new isolated slot per job. Instrumentation on for every scored request. All choices computed on all 40 main layers. Native denominator uses the top eight, ordinary uses the selected set. Shared expert unchanged.',
      design='20 synthetic tasks across 10 related pairs. No training or teacher access. Fixed fixture order in every process. One attempt per variant. Baseline repeated at the end. Results are a screen, not independent evidence for broad intelligence. Testing order is fixed. A separate short unscored anchor precedes the battery, in addition to startup warm-up.',
      gates='Require both prior matched observation cohorts to agree. The modified k8 anchor must reproduce prior stock text, numeric fingerprints, placement and every chosen router byte. Stop at mismatch. For every arm check all observed chosen IDs and gate coefficients back against the raw distribution, maximum absolute error under 1e-5. Quote repeat disagreement and censored responses. No deployment changes.',
      scoring='Primary response is the entire exact parsed JSON array with the right types and a normal stop. Secondary credit is a single matching array embedded in other text. Two top-level arrays are ambiguous. Also report both members of a pair correct and elapsed time to the whole suite. Count all measured attempts.',
      analysis='Record matched wins/losses within fixtures, check raw openings against completed answers, and label changes when several policies only differ in formatting. Timing measures instrumented runs. No application-level speed claim.',
      models=ARMS,order=ORDER,inputs=Q,system=SYSTEM,reference=EXPECTED,seed=189730,
      frozen_hashes={str(k):sha(HOME/k)for k in ['cases.py','pilot.py','scoring.py','width.exe','build_width.py','compile_width.py']},
      checkpoint_recipe=read(DEST/'build.json'),observer_control=sha(DEST.parent/'verification.json'),prior_runner=sha(PREV/'run.py'))
    if p.exists():assert read(p)==rec
    else:save(p,rec)
    assert rec['checkpoint_recipe']['binary_sha256']==sha(EXE)
    assert all(read(DEST.parent/f'measurements-mtp{i}.json')['valid']for i in (0,1))
    return rec
def check(dir,k,cal):
    h=read(dir/'header.json');o=read(dir/'commit.json')
    assert h['k']==k and h['native_reference']==cal and h['shadow'] and not h['sigmoid'] and not h['mtp'] and h['scale']==0
    assert sum(map(len,h['placement']))==630
    rt=np.dtype([('i','<u4'),('layer','<u2'),('k','<u2'),('items',ITEM,(k,))])
    l=np.fromfile(dir/'logits.bin',LOGIT);s=np.fromfile(dir/'scores.bin',RAW);N=len(l)
    assert N==len(s) and N>=o['count']-1 and np.all(l['width']==1) and np.all(l['i']==s['i']) and np.array_equal(l['i'],np.arange(1,N+1))
    r=np.fromfile(dir/'routes.bin',rt).reshape(N,40)
    assert np.all(r['layer']==np.arange(40)[None,:]) and np.all(r['i']==s['i'][:,None]) and np.all(r['k']==k)
    a=s['logit'].astype('float64')
    assert np.isfinite(a).all()
    p=np.exp(a-a.max(-1,keepdims=True));p/=p.sum(-1,keepdims=True)
    rank=np.argsort(-p,axis=-1,kind='stable')[:,:,:k]
    selected=r['items']['id']
    wrong=np.sum(np.any(np.sort(rank,axis=-1)!=np.sort(selected,axis=-1),axis=-1))
    ordered=np.take_along_axis(p,rank,-1)
    proposed=np.take_along_axis(p,selected,-1)/np.maximum(ordered[:,:,:8 if cal else k].sum(-1,keepdims=True),6.103515625e-5)
    actual=r['items']['w'].astype('float64')
    err=float(np.abs(proposed-actual).max())
    assert wrong==0 and err<1e-5 and np.isfinite(actual).all(),(k,cal,wrong,err)
    resident=np.zeros((40,256),bool)
    for i,row in enumerate(h['placement'][:40]):resident[i,row]=True
    assert np.array_equal(resident[np.arange(40)[None,:,None],selected],r['items']['gpu'])
    return dict(count=o['count'],validated_rows=N*40,maximum_error=err,set_errors=int(wrong),
       order_mismatches=int(np.any(rank!=selected,axis=-1).sum()),weight_sum_avg=float(actual.sum(-1).mean()),
       residence_sha=digest(compact(h['placement']).encode()),seq=o['sequence_fp'],scores=sha(dir/'scores.bin'),
       pre=sha(dir/'prefill.f32'),logits=sha(dir/'logits.bin'),routes=sha(dir/'routes.bin'))
def condition(base,arm):
    k,cal=parameters(arm)
    os.environ['LOCAL_RESEARCH_WIDTH']=str(k)
    if cal:os.environ['LOCAL_RESEARCH_NATIVE_NORM']='1'
    else:os.environ.pop('LOCAL_RESEARCH_NATIVE_NORM',None)
    folder=base/arm;folder.mkdir()
    lab.PROBE=EXE
    anchor=next(v for v in read(DEST.parent/'requests-mtp0.json') if v['mode']=='shadow' and v['rep']==1 and v['key']=='table')
    observations=[]
    lab.log('Start',arm,'active',k,'reference',8 if cal else k)
    with lab.server(folder,'shadow',0) as (call,loc):
        st,moves=lab.set_target(call,630);save(folder/'slots.json',moves)
        call('/v1/chat/completions',dict(request('anchor'),max_tokens=9),timeout=110)
        for name in ['anchor',*ORDER]:
            lab.check_offline()
            call('/slots/0?action=erase',{},timeout=30)
            (loc/'active.txt').write_text(name,encoding='ascii')
            payload=request(name);start=time.monotonic();r=call('/v1/chat/completions',payload,timeout=120)
            t=time.monotonic()-start
            (loc/'active.txt').write_text('off',encoding='ascii')
            v=check(loc/name,k,cal)
            assert v['count']==r['usage']['completion_tokens'] and v['residence_sha']==anchor['placement_sha256']
            m=r['choices'][0];ans=m['message'].get('content') or ''
            assert r['timings']['cache_n']==0
            rec=dict(arm=arm,k=k,reference=8 if cal else k,key=name,answer=ans,wall_s=round(t,5),timings=r['timings'],
                     finish=m['finish_reason'],trace=v,request_sha256=digest(compact(payload).encode()))
            if name=='anchor':
                if k==8:
                    tests0=[ans==anchor['answer'],v['pre']==anchor['prefill_bytes_sha256'],v['seq']==anchor['sequence_fingerprint'],
                        v['routes']==anchor['native_top8_sha256'],v['logits']==anchor['logit_sequence_sha256'],v['scores']==anchor['score_dump_sha256']]
                    rec['matched_prior_control']=tests0
                    assert all(tests0),tests0
                lab.log(arm,'anchor',v['validated_rows'],'rows, mean sum',round(v['weight_sum_avg'],5))
            else:rec['grade']=grade(name,ans,rec['finish'])
            observations.append(rec);save(folder/'observations.json',observations)
            if len(observations)%5==1 and len(observations)>1:
                lab.log(arm,len(observations)-1,'strict successes',sum(z['grade']['exact']for z in observations[1:]))
    return observations
def run(tag):
    import re
    assert re.fullmatch('[a-z0-9-]{1,28}',tag)
    plan=lock()
    dest=HOME/'runs'/tag
    dest.mkdir(parents=True,exist_ok=False)
    lab.available()
    start=lab.daily();assert not start['busy'] and not start['loading'] and not start['unloaded'] and not lab.api(lab.PUBLIC,'/health').get('waiting')
    assert start['model']=='qwen4-local' and start['ctx']==135168
    try:
        assert lab.api(lab.PUBLIC,'/api/unload',{},timeout=180)['success']
        for arm in ARMS:condition(dest,arm)
    finally:
        now=lab.warm()
        save(dest/'restoration.json',dict(before=start,after=now,utc=lab.utc()))
        lab.log('Study GPU work ended, daily status',now)
if __name__=='__main__':
    if sys.argv[1]=='lock':print(lock()['purpose'])
    else:run(sys.argv[1])
