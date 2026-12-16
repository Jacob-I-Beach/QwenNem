"""Joint low-rank training on native trajectory states. No end-to-end derivative through frozen token history.
Update mixed recurrent/attention outputs and shared expert outputs together. Validate actual requantized inference."""
from base26 import *
import math16 as m
import numpy as np,torch,torch.nn.functional as F
torch.set_num_threads(6)
torch.set_num_interop_threads(1)
torch.manual_seed(2604)
T=torch.from_numpy
def score(logs,rows):
    scores=[];by={}
    for v,r in zip(logs,rows,strict=True):
        assert v['id']==r['id']
        a,b=v['labels'];p=dict(zip(v['ids'],v['scores']))
        if r['objective']=='call':
            assert 248058 in [a,b]
            top=float(p[248058]-max(z for i,z in p.items()if i!=248058))*(1 if r['positive']else -1)
            ok=(v['best']==248058)==r['positive']
        else:
            top=p[a]-max(z for i,z in p.items()if i!=a)
            ok=v['best']==a
        scores.append(dict(id=r['id'],pair=r['pair'],ok=bool(ok),positive=r['positive'],family=r['family'],margin=top))
    def stats(xs):
        pairs={}
        for v in xs:pairs.setdefault(v['pair'],[]).append(v['ok'])
        return dict(n=len(xs),right=sum(x['ok']for x in xs),both=sum(all(g)and len(g)==2 for g in pairs.values()),positive=sum(x['ok']and x['positive']for x in xs),negative=sum(x['ok']and not x['positive']for x in xs),loss=float(np.logaddexp(0,[-x['margin']for x in xs]).mean()))
    return dict(overall=stats(scores),by={k:stats([v for v in scores if v['family']==k])for k in sorted(set(v['family']for v in scores))},scores=scores)
def pack(w,d):
    if not np.any(d):return m.raw(w)
    z=np.frombuffer(m.raw(w),dtype='u1').reshape(-1,34).copy()
    sc=z[:,:2].copy().view('<f2').astype('f')
    x=m.decode(m.raw(w))+d.reshape(-1,32)
    alt=(np.max(abs(x),axis=1,keepdims=True)/127).astype('<f2').astype('f')
    quant=lambda s:np.clip(np.rint(x/np.where(s>0,s,1)),-127,127)
    a=quant(sc);b=quant(alt)
    use=((a*sc-x)**2).sum(1,keepdims=True)>((b*alt-x)**2).sum(1,keepdims=True)
    z[:,:2]=np.where(use,alt,sc).astype('<f2').view('u1').reshape(-1,2)
    z[:,2:]=np.where(use,b,a).astype('i1').view('u1')
    return z.tobytes()
def export(tag,factors,scale=1,reflect=False):
    p=H/'variants'/tag;p.mkdir(exist_ok=True,parents=True)
    path=p/'weights.q8'
    stats={};entries={};rs=np.random.default_rng(780034)
    with path.open('wb')as f:
        for name in targets():
            w=m.weight(name);a,b=factors[name]
            d=(a@b)*scale
            if reflect:d*=rs.choice([-1.,1.],(len(d),1)).astype('f')
            assert d.shape==w.shape and np.isfinite(d).all()
            raw=pack(name,d)
            data=m.decode(raw).reshape(w.shape)-w
            mag=float(np.linalg.norm(data));x=float(np.linalg.norm(d))
            assert mag/np.linalg.norm(w)<.041
            if scale==0:assert raw==m.raw(name)and mag==0
            else:assert mag>0
            assert f.tell()%32==0 and len(raw)==len(m.raw(name))
            entries[name]=dict(offset=f.tell(),span=len(raw),dims=list(w.shape)[::-1],ty=8)
            f.write(raw)
            stats[name]=dict(float_norm=x,native_norm=mag,ratio=mag/float(np.linalg.norm(w)),base=digest(m.raw(name)),export=digest(raw),
              alignment=float((d*data).sum()/max(1.e-14,x*mag)),different_bytes=int(np.count_nonzero(np.frombuffer(raw,'u1')!=np.frombuffer(m.raw(name),'u1'))))
    save(p/'binding.json',dict(format='same-layout-gguf-v1',source=path.name,tensors=entries))
    save(OUT/'exports'/(tag+'.json'),dict(tensors=stats,scale=scale,reflect=reflect,bytes=path.stat().st_size,binding=sha(p/'binding.json'),digest=sha(path)))
    print('Exported',tag,'bytes',path.stat().st_size,flush=True)
class Replay:
    def __init__(self,section):
        root=WORK/'features'/section
        self.logs=load(root/'logits.jsonl')
        self.tasks=read(OUT/'learning.json')[section]
        self.n=n=len(self.logs);assert n==len(self.tasks)
        z=T(np.fromfile(root/'states.f32','<f4').reshape(n,159084))
        heads={int(r['id']):r['v']for r in np.fromfile(root/'head.bin',dtype=[('id','<u4'),('v','<f4',2048)])}
        self.x=z[:,-26880:-18688].reshape(n,4,2048);self.xn=z[:,-18688:-10496].reshape(n,-1)
        self.hg=z[:,-10240:-2048];self.h=z[:,-2048:]
        self.norm=T(m.weight('output_hc_norm.weight').copy()).reshape(4,2048)
        self.down=T(m.weight('output_hc_down.weight'));self.up=T(m.weight('output_hc_up.weight'))
        self.base_down=.25*(self.xn@self.down.T)
        self.features=[];gates=[]
        for j,i in enumerate(BLOCKS):
            row=z[:,11017*j:11017*(j+1)]
            self.features.extend([row[:,4869:8965],row[:,:512]])
            gates.extend([2*torch.sigmoid(row[:,11013:]/4),2*torch.sigmoid(row[:,2561:2565]/4)*row[:,2560:2561].sigmoid()])
        self.gates=torch.stack(gates,2)
        maxlen=max(len(q['ids'])for q in self.logs)
        head=np.zeros((n,maxlen,2048),'f');scores=np.full((n,maxlen),-1.e4,'f')
        signs=[]
        for j,(task,r)in enumerate(zip(self.tasks,self.logs)):
            assert r['id']==task['id']
            labels=r['labels']
            chosen=248058 if task['objective']=='call'else labels[0]
            p=dict(zip(r['ids'],r['scores']))
            ids=[chosen]+[k for k in r['ids']if k!=chosen]
            for i,idx in enumerate(ids):head[j,i]=heads[idx];scores[j,i]=p[idx]
            signs.append(-1. if task['objective']=='call'and not task['positive']else 1.)
        self.proj=T(head);self.orig=T(scores);self.sign=torch.tensor(signs)
        self.reference=self.hidden(self.x)
        diff=(self.reference-self.h).norm()/self.h.norm()
        assert diff<2e-5,diff
        self.zero=float(diff)
    def hidden(self,x):
        z=(x*torch.rsqrt((x*x).mean(dim=2,keepdim=True)+1e-6)*self.norm).flatten(1)
        u=self.base_down+.25*((z-self.xn)@self.down.T)
        gate=self.hg+((F.silu(u)-F.silu(self.base_down))@self.up.T)
        return (gate.sigmoid()*z).view(self.n,4,2048).mean(dim=1)
    def objective(self,delta):
        # The original engine provides every base activation. Only direct residual contributions and the
        # nonlinear output read are differentiable. Native validation recomputes routing and all states.
        dx=torch.bmm(self.gates,delta)
        y=self.hidden(self.x+dx)-self.reference
        shift=torch.bmm(self.proj,y.unsqueeze(-1)).squeeze(-1)
        score=self.orig+shift
        # Call / stop is categorical on tool tag vs strongest alternative. No prescribed first word.
        margin=self.sign*(score[:,0]-torch.logsumexp(4*score[:,1:],1)/4)
        kl=F.kl_div(F.log_softmax(score[:,1:],1),F.softmax(self.orig[:,1:],1),reduction='batchmean')
        objective=F.softplus(.9-margin).mean()+.075*kl+.0015*shift.square().mean()+.004*dx.square().sum(2).mean()
        return objective,margin,dx
def fit():
    r=Replay('train');d=Replay('dev');names=targets();rank=8
    weights=[float(np.linalg.norm(m.weight(k)))for k in names]
    a=[torch.nn.Parameter(torch.zeros(2048,rank))for _ in names]
    b=[torch.nn.Parameter(torch.randn(rank,x.shape[1])/math.sqrt(x.shape[1]))for x in r.features]
    optim=torch.optim.AdamW([dict(params=a,lr=.0020),dict(params=b,lr=.006)],weight_decay=.01)
    def deltas(ds):
        return torch.stack([((x@v.T)@u.T)for x,u,v in zip(ds.features,a,b)],dim=1)
    hist=[];valid={};grads={};caps=[x*.019 if i%2==0 else x*.025 for i,x in enumerate(weights)]
    for step in range(56):
        optim.zero_grad(set_to_none=True)
        delta=deltas(r)
        loss,mar,dx=r.objective(delta)
        assert torch.isfinite(loss)
        loss.backward()
        if step==0:
            for k,u in zip(names,a):grads[k]=[float(u.grad.norm())]
            # Directional derivative of the activation surrogate, distinct from end-to-end training.
            grad=torch.cat([u.grad.view(-1)for u in a]);norm=float(grad.norm())
            with torch.no_grad():
                def move(t):
                    for u in a:u.add_(u.grad,alpha=t/norm)
                move(.001);hi=r.objective(deltas(r))[0].item()
                move(-.002);lo=r.objective(deltas(r))[0].item()
                for u in a:u.zero_()
                numeric=(hi-lo)/.002
                assert abs(norm-numeric)/norm<.025,(norm,numeric)
                valid=dict(derivative=norm,centered=numeric,relative=abs(norm-numeric)/norm)
        if step==1:
            for k,v in zip(names,b):grads[k].append(float(v.grad.norm()))
        if step in [24,41,49]:
            for group in optim.param_groups:group['lr']*=.48
        torch.nn.utils.clip_grad_norm_(a+b,1.0)
        optim.step()
        with torch.no_grad():
            for cap,u,v in zip(caps,a,b):
                norm=float(((u.T@u)*(v@v.T)).sum().clamp_min(0).sqrt())
                if norm>cap:u.mul_(cap/norm)
            if step%5==0 or step==55:
                dl,dm,_=d.objective(deltas(d))
                hist.append(dict(step=step+1,train=float(loss),dev=float(dl),training_positive=int((mar>0).sum()),development_positive=int((dm>0).sum())))
                print('step',hist[-1],flush=True)
    assert all(min(g)>0 for g in grads.values())
    factors={k:(u.detach().numpy(),v.detach().numpy())for k,u,v in zip(names,a,b)}
    packfile=H/'factors.npz'
    np.savez(packfile,**{k+'_'+str(n):w for k,pair in factors.items()for n,w in enumerate(pair)})
    info=dict(train=score(r.logs,r.tasks),dev=score(d.logs,d.tasks),head_errors=[r.zero,d.zero],snapshots=hist,derivative_check=valid,gradient_norms=grads,
        coefficient_count=sum(x.numel()for x in a+b),rank_per_update=rank,projections=len(names),blocks=BLOCKS,seed=2604,factor_hash=sha(packfile),torch=str(torch.__version__),training='CPU joint rank-8 residual replay. Attention, recurrence, router, position history and expert activations frozen at captured values. Gradients pass through all low-rank changes, the joint residual and final nonlinear normalization and hyper-connection read. Scoring uses top 32 plus labels. Not full-stack backpropagation.')
    save(OUT/'fit.json',info)
    for tag,scale,random in [('noop',0,False),('light',.45,False),('r2',1,False),('reflect',1,True)]:export(tag,factors,scale,random)
    print('Candidate parameters',info['coefficient_count'],valid,flush=True)
if __name__=='__main__':fit()
