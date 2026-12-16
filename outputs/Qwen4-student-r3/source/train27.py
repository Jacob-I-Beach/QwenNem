"""Train two comparable low-rank variants, teacher-forcing actual multi-turn interactions through the BF16 suffix."""
from suffix27 import *
from safetensors.torch import save_file,load_file
def prepare(split):
    data=Data(RUN/'trajectories'/split)
    p=read(OUT/(split+'-capture.json'))
    assert sha(data.path/'index.jsonl')==p['receipt']['index']
    assert sha(data.path/'x37.f32')==p['receipt']['captures']['37']
    ignored=[x['exclude_earliest']for x in read(OUT/'course-plan.json')['supervised']]if split=='train'else[0 if i<6 else 2 for i in range(12)]
    for i,r in enumerate(data.rows):
        r['spans']=r['spans'][ignored[i]:]
        assert [b-a for a,b in r['spans']]==p['lengths'][i]
    return data
def save_state(model,path):
    d={}
    for k,(l,r) in model.params.items():
        d[k+'.left']=l.detach().cpu().contiguous()
        d[k+'.right']=r.detach().cpu().contiguous()
    save_file(d,str(path),metadata={'format':'qnem-projection-factors-v1','source':PIN,'applies':'R3 increment only, left times right, add once to the matching edited base'})
    return sha(path)
def loss(model,data,index,variant,cache):
    x=data.get(index)
    points,labels,mass=data.objective(index,'last'if variant=='final'else'all')
    if index not in cache:cache[index]=tuple(z.cpu()for z in model.recurrent(x))
    saved=tuple(z.to(DEVICE)for z in cache[index])
    pred=model.forward(x,points,saved)
    value=(F.cross_entropy(pred,labels,reduction='none')*mass).sum()
    return value,(pred.detach().argmax(-1)==labels).sum().item(),len(labels)
@torch.no_grad()
def validate(model,dev,cache):
    r=[loss(model,dev,i,'final',cache) for i in range(len(dev.rows))]
    return dict(nll=statistics.mean(z[0].item()for z in r),correct=sum(z[1]for z in r),tokens=sum(z[2]for z in r))
def train():
    plan=read(OUT/'optimization.json')
    assert plan['fit']==sha(H/'train27.py')and plan['model']==sha(H/'suffix27.py')
    train=prepare('train');dev=prepare('dev')
    cache={};testcache={}
    model=Suffix(rank=plan['rank']);params=model.trainable()
    original=[p.detach().clone()for p in params]
    start=validate(model,dev,testcache)
    print('Original',start,flush=True)
    result=dict(original=start,parameters=sum(q.numel()for q in params),device=torch.cuda.get_device_name(),torch=str(torch.__version__),variants={})
    for label in ['complete','final']:
        out=H/'learned'/label
        out.mkdir(exist_ok=True,parents=True)
        with torch.no_grad():
            for p,q in zip(params,original):p.copy_(q)
        assert validate(model,dev,testcache)==start
        opt=torch.optim.AdamW([dict(params=params[0::2],lr=.00076),dict(params=params[1::2],lr=.0015)],betas=(.9,.97),weight_decay=.01,fused=True)
        base=[torch.linalg.vector_norm(model.base[k].float()).item()for k in model.params]
        logs=[];states=[];grads={k:[0.,0.]for k in model.params}
        steps=0;rng=random.Random(plan['seed']);begin=time.perf_counter()
        for epoch in range(2):
            order=list(range(len(train.rows)));rng.shuffle(order)
            opt.zero_grad(set_to_none=True);mail=[]
            for p,i in enumerate(order):
                error,hits,m=loss(model,train,i,label,cache)
                assert torch.isfinite(error)
                (error/8).backward()
                mail.append((error.detach().item(),hits,m));del error
                if (p+1)%8!=0:continue
                norm=torch.nn.utils.clip_grad_norm_(params,.6,error_if_nonfinite=True)
                if steps in (0,1,12,23):
                    for k,(a,b)in model.params.items():
                        for j,z in enumerate([a,b]):grads[k][j]=max(grads[k][j],z.grad.norm().item())
                opt.step();steps+=1;opt.zero_grad(set_to_none=True)
                with torch.no_grad():
                    for f,(l,r)in zip(base,model.params.values()):
                        mnorm=((l.T@l)*(r@r.T)).sum().clamp_min(1e-14).sqrt()
                        l.mul_((.018*f/mnorm).clamp_max(1))
                v=dict(step=steps,nll=statistics.mean(a[0]for a in mail),correct=sum(a[1]for a in mail),tokens=sum(a[2]for a in mail),grad=float(norm))
                logs.append(v);mail=[]
                if steps%5==0 or steps==1:print(label,steps,'loss',round(v['nll'],4),'peak MB',torch.cuda.max_memory_allocated()//2**20,'elapsed',round(time.perf_counter()-begin,1),flush=True)
                if steps in plan['checks']:
                    score=validate(model,dev,testcache)
                    path=out/(str(steps)+'.safetensors')
                    ck=dict(step=steps,dev=score,sha256=save_state(model,path))
                    states.append(ck)
                    print(label,'checkpoint',steps,score,flush=True)
                    save(out/'progress.json',dict(states=states,logs=logs))
            assert not mail
        assert all(min(v)>0 for v in grads.values())
        best=min(states,key=lambda c:(c['dev']['nll'],c['step']))
        result['variants'][label]=dict(states=states,choice=best,gradients=grads,logs=logs,elapsed=time.perf_counter()-begin,
            peak_allocated=torch.cuda.max_memory_allocated(),peak_reserved=torch.cuda.max_memory_reserved())
        save(OUT/'fit.json',result)
        print('Chosen',label,best['step'],now(),flush=True)
    print('Finished both models',now(),flush=True)
if __name__=='__main__':train()
