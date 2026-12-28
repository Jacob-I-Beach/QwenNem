"""D3 off-mode supervision and gradient control. No changes to the installed weights."""
from local import *
sys.path.insert(0,str(D1))
from eight import Eight,parent,torch,F,DEVICE,BF,targets,save_file,load_file
import torch.utils.checkpoint
from sidecars import hf
import course, gc
import math,statistics

class Experiment(Eight):
    def __init__(self):
        super().__init__()
        self.mode='off'
        self.magnitude=0.
        self.paths={hf(k):k for k in read(zero/'binding.json')['tensors']}
        assert len(self.paths)==30 and all(name in self.params for name in self.paths)
        self.params={}
        self.dense={k:torch.nn.Parameter(torch.zeros(self.base[k].shape,dtype=torch.float32,device=DEVICE)) for k in self.paths}
        assert not any(x.requires_grad for x in self.base.values())
    def linear(self,k,x):
        y=F.linear(x.to(BF),self.base[k]).float()
        if k not in self.paths or self.mode=='off':return y
        if self.mode=='grad':return y+F.linear(x.float(),self.dense[k])
        assert self.mode=='factors'
        a,b=self.params[k]
        return y+F.linear(F.linear(x.float(),b),a*self.magnitude)
    def project(self):
        results={}
        torch.manual_seed(21271)
        for k in sorted(self.paths):
            v=self.dense[k];g=v.grad
            assert g is not None and torch.isfinite(g).all()
            # A single SGD step projected to an approximate rank-eight subspace.
            u,s,w=torch.svd_lowrank(g,q=12,niter=2)
            n=float(g.norm());p=float(s[:8].norm());scale=float(self.base[k].float().norm())
            assert p>0 and n>0 and scale>0
            a=(-u[:,:8]*(s[:8]*scale/p)).contiguous()
            b=w[:,:8].T.contiguous()
            assert .99998<float((a@b).norm())/scale<1.00002
            self.params[k]=(a,b)
            results[k]=dict(key=self.paths[k],weight_norm=scale,grad_norm=n,rank_eight_fraction=(p/n)**2,rank=8,parameters=a.numel()+b.numel(),predicted_slope=-scale*p)
            v.grad=None
        self.dense={}
        self.mode='factors'
        return results

def target(model,data,i,all_tokens):
    r=data.rows[i];a,b=r['spans'][0]
    x=data.get(i,31)
    if all_tokens:
        src,y,_=data.objective(i)
        h=model.advance(x,32,39,grad=True)
        logits=model.decode(h[src])
        return F.cross_entropy(logits,y)
    h=model.advance(x[:a],32,39,grad=True)
    s=model.pair(h).float()
    t=course.TOKEN
    return s[t]-torch.logsumexp(torch.cat([s[:t],s[t+1:]]),0)
def persist(tag,factors,meta,amount):
    file=ROOT/(tag+'.safetensors')
    flat={name+suffix:t.detach().contiguous().cpu()for name,pair in factors.items()for suffix,t in zip(('.left','.right'),pair)}
    assert len(flat)==60 and sum(v.numel()for v in flat.values())==966656
    assert all(torch.isfinite(v).all()for v in flat.values())
    save_file(flat,file,metadata=dict(dose=str(amount),scale='multiply left by dose',rank='8'))
    again=load_file(str(file))
    assert all(torch.equal(again[k],v)for k,v in flat.items())
    meta.update(sha=sha(file),dose=amount,scalars=sum(v.numel()for v in flat.values()),reload=True)
    write(ROOT/(tag+'-step.json'),meta)
def imitation(model,data,cfg):
    indices=list(range(0,32,2));losses=[]
    model.mode='grad'
    for i in indices:
        halt()
        loss=target(model,data,i,True)
        losses.append(float(loss.detach()))
        (loss/len(indices)).backward()
        log('imitate',i+1,round(losses[-1],4))
    fresh=model.dense
    shape=model.project()
    persist('imitate',model.params,dict(shape=shape,indices=indices,losses=losses),cfg['dose'])
    model.params={}
    model.dense=fresh
def gradients(model,data,cfg):
    model.mode='grad';bank={k:[] for k in model.dense};observed=[]
    for i,row in enumerate(cfg['rows']):
        halt()
        for w in model.dense.values():w.grad=None
        score=target(model,data,i,False)
        assert torch.isfinite(score)
        observed.append(float(score.detach()))
        score.backward()
        for k,v in model.dense.items():
            g=v.grad
            assert g is not None and torch.isfinite(g).all() and float(g.norm())>0
            bank[k].append(g.detach().to(dtype=torch.bfloat16,device='cpu'))
            v.grad=None
        log('direction',i+1,row['name'],round(observed[-1],3),row['required'])
    return bank,observed
def matrix(g,idx):
    return torch.stack([g[j]for j in idx]).to('cuda',dtype=torch.float32).flatten(1)
def dual(model,bank,logits,cfg,name):
    # Adaptive metric: a unit change at each matrix is scaled by its Frobenius norm.
    # Correct only missing signed margin. A correct, high-margin case anchors its existing score.
    indices=list(range(0,32,2)if name=='single'else range(32))
    n=len(indices);keys=sorted(bank)
    weights={k:float(model.base[k].float().norm())for k in keys}
    gram=torch.zeros(n,n,dtype=torch.float64);coeff={}
    for k in keys:
        x=matrix(bank[k],indices)
        part=(x@x.T).double().cpu()
        coeff[k]=weights[k]**2/(len(keys)*float(part.diag().mean()))
        gram+=coeff[k]*part;del x
    current=torch.tensor([logits[i]for i in indices],dtype=torch.float64)
    signs=torch.tensor([1 if cfg['rows'][i]['required']else -1 for i in indices],dtype=torch.float64)
    rhs=signs*(cfg['margin']-signs*current).relu()
    regularizer=cfg['ridge']*float(gram.diag().mean())
    alpha=torch.linalg.solve(gram+regularizer*torch.eye(n,dtype=torch.float64),rhs)
    assert torch.isfinite(alpha).all()and float(alpha.norm())>0
    torch.manual_seed(cfg['seed'])
    factors={};meta={};approx=torch.zeros_like(current)
    for k in keys:
        halt()
        x=matrix(bank[k],indices)
        y=((alpha.float().to('cuda')@x)*coeff[k]).reshape(model.base[k].shape)
        assert torch.isfinite(y).all() and y.norm()>0
        u,s,v=torch.svd_lowrank(y,q=12,niter=2)
        a=(u[:,:8]*s[:8]).contiguous()
        b=v[:,:8].T.contiguous()
        factors[k]=(a,b)
        project=a@b
        approx+=(x@project.flatten()).double().cpu()
        mag=float(project.norm())/weights[k]
        meta[k]=dict(key=model.paths[k],weight_norm=weights[k],metric=coeff[k],before_norm=float(y.norm()),rank_eight_norm=float(project.norm()),relative=mag)
        del x,y,project
    # A single scalar preserves cross-layer cancellations after rank truncation.
    # Refit on the ORIGINAL linearized training residual, subject to the D2 per-matrix limit.
    uncapped=float((approx@rhs)/(approx@approx))
    assert uncapped>0
    scale=min(uncapped,cfg['dose']/max(m['relative']for m in meta.values()))
    est=current+scale*approx
    details=dict(shape=meta,indices=indices,initial=current.tolist(),signs=signs.tolist(),target_change=rhs.tolist(),
        gram=gram.tolist(),alpha=alpha.tolist(),ridge=regularizer,predicted_delta=approx.tolist(),ideal_scale=uncapped,
        estimated=est.tolist())
    persist(name,factors,details,scale)
    log('linearized',name,'relative max',scale*max(m['relative']for m in meta.values()),'right',int((current*signs>0).sum()),int((est*signs>0).sum()))
def main():
    basics()
    cfg=read(ROOT/'course.json')
    assert course.sig(cfg)=='d635d38aebda0e7d961f1b6f9eed42dcda9d9a107f0d548f73725afbd107c7e4'
    require(RUN/'train/index.jsonl',read(RUN/'train/receipt.json')['index'])
    assert sha(RUN/'original/index.jsonl')==sha(RUN/'zero/index.jsonl')
    data=parent.States(RUN/'train')
    assert [v['id']for v in data.rows]==[c['id']for c in cfg['rows']]
    model=Experiment()
    # Test equivalence on the same complete assistant prefix.
    model.mode='off'
    with torch.no_grad():
        check=target(model,data,0,False)
        model.mode='grad'
        assert torch.equal(check,target(model,data,0,False))
    imitation(model,data,cfg)
    gc.collect();torch.cuda.empty_cache()
    bank,score=gradients(model,data,cfg)
    assert all(t.grad is None and not t.requires_grad for t in model.base.values())
    model.dense={};gc.collect();torch.cuda.empty_cache()
    for name in ['single','varied']:
        dual(model,bank,score,cfg,name)
        gc.collect();torch.cuda.empty_cache()
    write(ROOT/'fit.json',dict(allocated_mib=torch.cuda.max_memory_allocated()/2**20,reserved_mib=torch.cuda.max_memory_reserved()/2**20,score=score,
        bank_bytes=sum(t.element_size()*t.numel()for group in bank.values()for t in group),off_equal=True))
    log('fit complete')
if __name__=='__main__':main()
