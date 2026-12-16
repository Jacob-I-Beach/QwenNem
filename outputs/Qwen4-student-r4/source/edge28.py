"""Post-exam diagnostics. Same observed call prefix, forced valid continuation. No lesson or answer changes."""
from base28 import *
import benchmark28 as test
rt=test.rt
def rows():
    jobs=[];bank=read(OUT/'test-inputs.json')['subjects']
    # A transcript ending with the target on one order and rival on the other lets us read their
    # token IDs in context. We only inspect states through the last position BEFORE they diverge.
    for k,t in bank.items():
        j=t['target']
        for u in (0,1):
            m=test.history_for(t,j if u==0 else 1-j)
            m+=[test.answer(t['values'][j if u==0 else 1-j])]
            jobs.append(dict(id='e'+k+str(u),tools=t['tools'],messages=m))
        if int(k)%8 in (4,5):
            for u in (0,1):
                query=t['subject']+(' '+t['field'] if u else '')
                m=test.history_for(t,None)+[test.action(test.NAMES[j],query)]
                jobs.append(dict(id='a'+k+str(u),tools=t['tools'],messages=m))
    return jobs
def plan():
    jobs=rows();assert len(jobs)==160
    return freeze(OUT/'edge-plan.json',dict(source=sha(H/'edge28.py'),locked=sha(OUT/'transfer-lock.json'),inputs=digest(enc(jobs)),
       aim='Exploratory follow-up after the two-block candidate produced incomplete visible tool syntax in 04. Measure the next-token preference at the newline and closing tag of a legal synthetic call. Short and field-qualified arguments in 16 subjects chosen by within-domain offsets 4 and 5 so that the observed 04 is included. Score native continuations for both 04 variants, and reconstruct suffixes on all 32. Score evidence preference at the first different answer token on 64 paired subjects. The shared answer prefix is supplied. Neither a forced query nor a positive margin is a completed job. No changes to the primary grade or the weights.'))
def import_states():
    dest=OUT/'edge-capture.json'
    if dest.exists():return
    plan()
    with rt.st.reserve('edge-input')as root:
        rep=rt.capture(root,'segments',rows())
    assert rep['data']==read(OUT/'edge-plan.json')['inputs']
    save(dest,rep)
def series():
    root=RUN/'edge-input/segments'
    assert sha(root/'index.jsonl')==read(OUT/'edge-capture.json')['index']
    index={r['id']:r for r in base26.load(root/'index.jsonl')}
    parent={v['id']+'_'+v['mode']:v for i in range(3)for v in read(OUT/f'transfer/{i}r3.json')['rows']}
    points={}
    for k,r in index.items():
        a,b=r['spans'][-1];tokens=r['tokens'][a:b]
        mode='lookup'if k[0]=='a'else 'target-last'if k[-1]=='1'else 'target-first'
        assert a==parent[k[1:3]+'_'+mode]['calls'][0]['prompt'],(k,a)
        if k[0]=='a':
            assert tokens[-6:]==[510,1628,29,198,248059,248046]and tokens[0]==248058
            points[k]=[(b-4,198,248046,'newline'),(b-3,248059,248046,'close')]
        else:
            alt=index[k[:3]+str(1-int(k[-1]))]
            lo,hi=alt['spans'][-1]
            seq=alt['tokens'][lo:hi]
            n=next(j for j,(x,y)in enumerate(zip(tokens,seq))if x!=y)
            assert tokens[:n]==seq[:n]
            goal,foil=(tokens[n],seq[n])if k[-1]=='0'else(seq[n],tokens[n])
            points[k]=[(a+n-1,goal,foil,'source')]
    return index,points
def native_score():
    index,points=series()
    with rt.st.reserve('edge-native')as root:
        for key in ['a040','a041']:
            row=index[key];a,b=row['spans'][-1]
            prompt=row['tokens'][:a];target=row['tokens'][a:b]
            for tag in ['r3','upper','r4']:
                dest=OUT/'edge'/(key+'-'+tag+'.json')
                if dest.exists():continue
                rt.st.idle();rt.check()
                loc=root/(key+tag);loc.mkdir(parents=True,exist_ok=True)
                save(loc/'input.json',dict(prompt=prompt,continuation=target))
                env={k:v for k,v in os.environ.items()if not k.startswith(('STRATA_','LOCAL_ROUTER_','RS16_','RS27_','RS28_','CUDA_INJECTION','RS_PHASE','Q18_','DEEPSEEK','OPENAI_API_KEY','HF_TOKEN'))}
                cache=loc/'local-cache'
                if not cache.exists():cache=rt.native26.lab16.kernel_dir(loc)
                env.update(STRATA_NVRTC=str(APP/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(cache),STRATA_NO_UPDATE_CHECK='1',STRATA_EXPERT_MB='1600',RS16_OVERLAY=str(rt.bind(tag)))
                env['PATH']=str(APP/'runtime')+os.pathsep+env['PATH']
                args=[str(rt.BIN),'score','--backend','cuda','--gpu','--model',str(rt.st.MODEL),'--ctx','135168','--kv','q8','--threads','8','--chunk','2048','--mtp','0','--fixed-experts','--vram-margin','512','--input',str(loc/'input.json')]
                with (loc/'stderr.log').open('wb')as f,(loc/'out.log').open('wb')as w:
                    proc=subprocess.Popen(args,cwd=loc,env=env,stderr=f,stdout=w,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
                    try:
                        t=time.perf_counter()
                        while proc.poll()is None:
                            try:proc.wait(2)
                            except subprocess.TimeoutExpired:
                                rt.st.idle()
                                if time.perf_counter()-t>125:raise TimeoutError(tag)
                    finally:
                        if proc.poll()is None:proc.terminate();proc.wait(15)
                log=(loc/'stderr.log').read_text('utf8',errors='replace')
                if proc.returncode:raise RuntimeError(log[-550:])
                assert str(rt.bind(tag).parent/'weights.q8')in log
                native=read(loc/'out.log')
                assert len(native['argmax'])==len(target)==len(native['top5'])
                differs=[i for i,(x,y)in enumerate(zip(native['argmax'],target))if x!=y]
                print(key,tag,'target length',len(target),'offsets',differs,'last',native['argmax'][-4:],now(),flush=True)
                save(dest,dict(id=key,tag=tag,expected=target,native=native,differences=differs,prompt=digest(enc(prompt)),
                      weights=sha(rt.bind(tag).parent/'weights.q8')))
def replay():
    from depth28 import Depth,States,torch,DEVICE,F,load_file,np
    from export28 import m as quant, order
    meta,points=series()
    d=States(RUN/'edge-input/segments')
    assert sha(d.path/'x35.f32')==read(OUT/'edge-capture.json')['captures']['35']
    net=Depth()
    original=net.linear
    per={}
    with torch.inference_mode():
        for lab in ['r3','upper','r4','upper-rounded','r4-rounded']:
            variant=lab.split('-')[0];rounded='-'in lab;residual={}
            net.enabled=False;net.linear=original
            if rounded:
                info=read(OUT/f'exports/{variant}.json')
                def matrix(tag,k):
                    rec=read(H/'variants'/tag/'binding.json')['tensors'][k]
                    with (H/'variants'/tag/'weights.q8').open('rb')as f:
                        f.seek(rec['offset']);blob=f.read(rec['span'])
                    assert digest(blob)==info['tensors'][k]['deployed'if tag==variant else'prior']
                    return quant.decode(blob).reshape(IDX[k]['shape_gguf'][::-1])
                for k,v in info['tensors'].items():
                    if not v['trained']:continue
                    inc=matrix(variant,k)-matrix('same',k)
                    src=inc
                    if '.ssm_out.'in k:
                        perm=list(range(0,32,2))+list(range(1,32,2))
                        src=inc.reshape(len(inc),32,128)[:,np.argsort(perm),:].reshape(inc.shape)
                    assert np.array_equal(order(k,src),inc)
                    residual[v['source']]=torch.from_numpy(src.copy()).to(DEVICE)
                def delta(k,x):
                    y=original(k,x)
                    if k in residual:y+=F.linear(x.float(),residual[k])
                    return y
                net.linear=delta
            elif variant!='r3':
                best=read(OUT/'fit.json')['variants'][variant]['choice']
                f=H/'learned'/variant/(str(best['step'])+'.safetensors');assert sha(f)==best['hash']
                q=load_file(str(f))
                for k,(u,v)in net.params.items():
                    if k+'.left'in q:u.copy_(q[k+'.left']);v.copy_(q[k+'.right'])
                    else:u.zero_();v.zero_()
                net.enabled=True
            part={}
            for i,row in enumerate(d.rows):
                k=row['id'];seq=points[k]
                a=net.forward(d.get(i),torch.tensor([z[0]for z in seq],device=DEVICE))
                part[k]={}
                for t,(_,yes,no,key)in zip(a,seq,strict=True):
                    part[k][key]=dict(gap=float(t[yes]-t[no]),top=int(t.argmax()),right=yes,foil=no)
            per[lab]=part
            print(lab,'positive source preferences',sum(z['source']['gap']>0 for z in part.values()if 'source'in z),'of 128',now(),flush=True)
            save(OUT/'edge-suffix.json',per)
def run():
    plan();import_states()
    native_score()
    from device28 import invoke
    invoke('edge-replay','edge28.py',['--gpu'])
if __name__=='__main__':
    if '--gpu'in sys.argv:replay()
    elif '--live'in sys.argv:run()
    else:print(plan())
