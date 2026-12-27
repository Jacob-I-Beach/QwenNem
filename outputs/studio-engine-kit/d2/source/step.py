"""One offline projected gradient update. No changes to the installed weights."""
from local import *
sys.path.insert(0,str(D1))
from eight import Eight,parent,torch,F,DEVICE,BF,targets,save_file,load_file
import torch.utils.checkpoint
from sidecars import hf
from design import DOSES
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
def forward(model,data,i,back=False):
    row=data.rows[i]
    src,y,_=data.objective(i)
    assert len(src)==sum(b-a for a,b in row['spans'])
    x=data.get(i,31)
    h=model.advance(x,32,39,grad=back)
    logits=model.decode(h[src])
    losses=F.cross_entropy(logits,y,reduction='none')
    ce=losses.mean()
    top=logits.detach().argmax(1)
    if back:(ce/12).backward()
    scores=dict(id=row['id'],count=len(src),loss=float(ce.detach()),right=int((y==top).sum()),nll=losses.detach().cpu().tolist(),top=top.cpu().tolist())
    assert math.isfinite(scores['loss'])
    return scores
def mean(v):return statistics.mean(q['loss']for q in v)
def evaluate(model,data,indices,mode,mag):
    model.mode=mode;model.magnitude=mag
    with torch.no_grad():
        result=[]
        for i in indices:
            halt()
            result.append(forward(model,data,i))
    return result
def main():
    basics();assert digest(read(ROOT/'plan.json'))=='b4b1380a44ed1253bc697dbcf19aa6224675483ec446d4021fc1a7ec75c2172e'
    require(RUN/'boundary/index.jsonl',read(RUN/'boundary/receipt.json')['index'])
    assert sha(RUN/'original/index.jsonl')==sha(RUN/'zero/index.jsonl')
    data=parent.States(RUN/'boundary')
    assert len(data.rows)==24
    assert data.rows[:12]==rows(D1/'mech/examples/index.jsonl')
    db=read(ROOT/'plan.json')
    assert [t['id'] for t in data.rows]==[t['id']for t in db['fit']+db['validation']]
    model=Experiment()
    before=evaluate(model,data,range(12),'off',0.)
    log('reconstructed training loss',mean(before))
    model.mode='grad'
    compare=[]
    for i in range(12):
        halt();report=forward(model,data,i,True)
        assert report['top']==before[i]['top'] and report['nll']==before[i]['nll']
        compare.append(report['id'])
        log('accumulated',i+1,report['id'],round(report['loss'],5))
    grad=model.project()
    log('projected',len(grad),'matrices')
    results=dict(shape=grad,checked_zeros=compare,rank=8,steps=1,seed=21271,parameters=sum(x['parameters']for x in grad.values()),
        base_train=before,levels=[],train_targets=sum(x['count']for x in before))
    for level in DOSES:
        scores=evaluate(model,data,range(12),'factors',level)
        entry=dict(dose=level,mean=mean(scores),gain=mean(before)-mean(scores),losses=[r['loss']for r in scores])
        results['levels'].append(entry)
        log('dose',level,'loss',round(entry['mean'],5),'gain',round(entry['gain'],5))
        write(ROOT/'in-progress.json',results)
    peak=max(r['gain'] for r in results['levels'])
    pick=next(v['dose']for v in results['levels']if peak<=0 or v['gain']>=.90*peak)
    unchanged=evaluate(model,data,range(12),'factors',0.)
    assert before==unchanged
    log('selected from fit only',pick)
    path=ROOT/'step.safetensors'
    params={k+suffix:t.detach().cpu().contiguous()for k,p in model.params.items()for suffix,t in zip(('.left','.right'),p)}
    save_file(params,path,metadata=dict(dose=str(pick),scale='multiply left by dose',rank='8'))
    clone=load_file(str(path),device='cuda')
    assert set(params)==set(clone)
    for k,(a,b)in model.params.items():
        assert torch.equal(a,clone[k+'.left']) and torch.equal(b,clone[k+'.right'])
        model.params[k]=(clone[k+'.left'],clone[k+'.right'])
    selected=evaluate(model,data,range(12),'factors',pick)
    assert [r['loss']for r in selected]==next(v for v in results['levels']if v['dose']==pick)['losses']
    log('training score reproduced after loading factors')
    results.update(chosen=pick,artifact=sha(path),preflight_step_positive=peak>0,loaded_train=selected,zero_restored=True,
       max_alloc_mib=round(torch.cuda.max_memory_allocated()/2**20,2),max_reserved_mib=round(torch.cuda.max_memory_reserved()/2**20,2))
    write(ROOT/'step.json',results)
    for label,mag in [('base',0.),('updated',pick),('reverse',-pick)]:
        validation=evaluate(model,data,range(12,24),'factors',mag)
        results[label+'_validation']=validation
        log('separate',label,'validation loss',round(mean(validation),5))
        write(ROOT/'step.json',results)
    assert all(v.grad is None and not v.requires_grad for v in model.base.values())
    log('done',results['parameters'],results['max_alloc_mib'])
if __name__=='__main__':main()
