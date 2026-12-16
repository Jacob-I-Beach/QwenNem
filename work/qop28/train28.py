"""Learn through a 2- or 4-block path. Never write the base or R3 overlay."""
from depth28 import *
from safetensors.torch import save_file
def dataset(split):
    d=States(RUN/'training-states'/split)
    meta=read(OUT/'training.json');mask=read(OUT/(split+'-states.json'))
    assert sha(d.path/'x35.f32')==mask['receipt']['captures']['35']and sha(d.path/'index.jsonl')==mask['receipt']['index']
    for i,r in enumerate(d.rows):
        start=meta['rows'][i]['omitted']if split=='train'else meta['omit_dev'][i]
        r['spans']=r['spans'][start:]
        assert [b-a for a,b in r['spans']]==mask['lengths'][i]
    return d
def supervision(row):
    idx=[];labels=[];scale=[]
    for a,b in row['spans']:
        seq=row['tokens'][a:b];m=int(seq[0]==248069)
        assert row['tokens'][a+m-1]==248069 and seq[-1]==248046
        op=seq[m]==248058
        w=[1.]*len(seq);w[m]=3.;w[-1]=.6
        if op:
            for i in range(m+1,min(m+9,len(seq))):w[i]=1.8
        if m:w[0]=1.5
        scale.extend(q*(.8 if op else 1.)/sum(w)for q in w)
        idx.extend(range(a-1,b-1));labels+=seq
    return idx,labels,scale
def measure(model,d,i,cache,contrast):
    r=d.rows[i];idx,y,w=supervision(r)
    p=torch.tensor(idx,device=DEVICE);label=torch.tensor(y,device=DEVICE);weight=torch.tensor(w,device=DEVICE)
    x=d.get(i)
    if i not in cache:
        with torch.no_grad():cache[i]=tuple(z.cpu()for z in model.recurrent(x))
    pre=tuple(z.to(DEVICE) for z in cache[i])
    scores=model.forward(x,p,pre)
    score_loss=F.cross_entropy(scores,label,reduction='none')
    loss=(score_loss*weight).sum()/weight.sum()
    if r['id']in contrast:
        q=contrast[r['id']];j=idx.index(q['position'])
        assert y[j]==q['label']
        gap=scores[j,q['label']]-scores[j,q['foil']]
        loss=loss+.20*F.softplus(1.5-gap)
    return loss,float(score_loss.detach().mean()),int((scores.detach().argmax(-1)==label).sum()),len(y)
@torch.no_grad()
def check(model,d,cache):
    vals=[measure(model,d,i,cache,{})for i in range(len(d.rows))]
    return dict(loss=statistics.mean(x[0].item()for x in vals),tokens=sum(x[3]for x in vals),correct=sum(x[2]for x in vals),value_loss=statistics.mean(x[1]for x in vals))
def main():
    settings=read(OUT/'optimization.json');assert settings['fit']==sha(H/'train28.py')and settings['model']==sha(H/'depth28.py')
    model=Depth()
    train=dataset('train');dev=dataset('dev');cache={};devcache={}
    contrast=read(OUT/'training-contrasts.json')['contrasts']
    initial=[x.detach().clone() for x in model.trainable()]
    base=check(model,dev,devcache)
    print('Start',base,now(),flush=True)
    result=dict(device=torch.cuda.get_device_name(),torch=str(torch.__version__),parent=base,variants={})
    for tag in ['r4','upper']:
        folder=H/'learned'/tag;folder.mkdir(exist_ok=True,parents=True)
        for p,v in zip(model.trainable(),initial,strict=True):
            with torch.no_grad():p.copy_(v);p.grad=None
        keys=[k for k in model.params if tag=='r4'or k.startswith((vertex(38),vertex(39)))]
        for k,b in model.params.items():
            for p in b:p.requires_grad_(k in keys)
        active=[p for p in model.trainable()if p.requires_grad]
        assert check(model,dev,devcache)==base
        torch.cuda.reset_peak_memory_stats()
        opt=torch.optim.AdamW([dict(params=active[0::2],lr=.00038),dict(params=active[1::2],lr=.00095)],betas=(.9,.97),weight_decay=.01,fused=True)
        norms={k:float(model.base[k].float().norm())for k in keys}
        clock=time.perf_counter();rng=random.Random(settings['seed']);steps=0
        grads={k:[0.,0.]for k in keys};logs=[];states=[]
        for epoch in range(2):
            order=list(range(len(train.rows)));rng.shuffle(order)
            bucket=[];opt.zero_grad(set_to_none=True)
            for j,i in enumerate(order):
                loss,ce,hits,m=measure(model,train,i,cache,contrast)
                assert torch.isfinite(loss)
                (loss/8).backward()
                bucket.append((float(loss.detach()),hits,m));del loss
                if (j+1)%8:continue
                norm=torch.nn.utils.clip_grad_norm_(active,.5,error_if_nonfinite=True)
                if steps in (0,1,8,17):
                    for k in keys:
                        for ii,y in enumerate(model.params[k]):grads[k][ii]=max(grads[k][ii],float(y.grad.norm()))
                opt.step();steps+=1;opt.zero_grad(set_to_none=True)
                with torch.no_grad():
                    for k in keys:
                        a,b=model.params[k]
                        size=((a.T@a)*(b@b.T)).sum().clamp_min(1e-15).sqrt()
                        a.mul_((norms[k]*.013/size).clamp_max(1))
                logs.append(dict(step=steps,nll=statistics.mean(x[0]for x in bucket),correct=sum(x[1]for x in bucket),tokens=sum(x[2]for x in bucket),gradient=float(norm)))
                bucket=[]
                if steps==16:
                    for g in opt.param_groups:g['lr']*=.55
                if steps%2==0 or steps==1:print(tag,steps,'s',round(time.perf_counter()-clock,2),'allocated MiB',torch.cuda.max_memory_allocated()//2**20,now(),flush=True)
                if steps in settings['points']:
                    quality=check(model,dev,devcache)
                    tensors={}
                    for k in keys:
                        for name,p in zip(['left','right'],model.params[k]):tensors[k+'.'+name]=p.detach().cpu().contiguous()
                    f=folder/(str(steps)+'.safetensors')
                    save_file(tensors,str(f),metadata={'format':'qnem-projection-factors-v1','source':PIN,'parent':'R3 step 33','increment':'R4 delta only, left times right'})
                    rec=dict(step=steps,dev=quality,hash=sha(f));states.append(rec)
                    save(folder/'progress.json',dict(log=logs,checks=states))
                    print(tag,'check',rec,flush=True)
        assert len(logs)==32 and all(min(x)>0 for x in grads.values())
        best=min(states,key=lambda q:(q['dev']['loss'],q['step']))
        result['variants'][tag]=dict(choice=best,trainable=sum(x.numel()for x in active),gradients=grads,logs=logs,states=states,wall=time.perf_counter()-clock,peak=torch.cuda.max_memory_allocated())
        save(OUT/'fit.json',result)
        print('Finished',tag,best,now(),flush=True)
if __name__=='__main__':main()
