"""R4 trains a residual on the frozen R3 parent, through blocks 36-39 with BF16 base weights."""
from base28 import *
aux()
import suffix27 as previous
from suffix27 import torch,F,BF,DEVICE,np
from safetensors.torch import load_file
TARGETS=dict(previous.TARGETS)
for i in [36,37]:
    TARGETS[native(i,'ssm_out')]=vertex(i)+'linear_attn.out_proj.weight'
    for k in ['down','gate']:TARGETS[native(i,'ffn_'+k+'_shexp')]=vertex(i)+'mlp.shared_expert.'+k+'_proj.weight'
class Paged(torch.autograd.Function):
    # Fixed expert weights live on the host. Only 32 experts are staged at a time in forward and reverse.
    @staticmethod
    def apply_linear(x,w,back):
        width=w.shape[2]if back else w.shape[1]
        y=x.new_empty(x.shape[0],x.shape[1],width)
        for i in range(0,x.shape[0],32):
            b=w[i:i+32].to(x.device,non_blocking=True)
            torch.bmm(x[i:i+32],b if back else b.transpose(1,2),out=y[i:i+32])
        return y
    @staticmethod
    def forward(ctx,x,w):
        assert not w.requires_grad and w.device.type=='cpu'
        ctx.save_for_backward(w)
        return Paged.apply_linear(x,w,False)
    @staticmethod
    def backward(ctx,g):
        w,=ctx.saved_tensors
        return Paged.apply_linear(g.contiguous(),w,True),None
def project(x,w):
    if w.device.type=='cpu':return Paged.apply(x,w)
    return torch.bmm(x,w.transpose(1,2))
def recurrence(q,k,v,beta,lg):
    # Each row is the exact causal recurrence expanded into a unit lower triangular system.
    # q, k, v: N x heads x dim. s(t) = exp(lg(t)) s(t-1) + k(t) innovation(t)^T.
    q,k,v=[m.transpose(0,1)for m in (q,k,v)]
    n=k.shape[1]
    b=beta.T.unsqueeze(-1)
    t=lg.T.cumsum(-1)
    d=(t[:,:,None]-t[:,None,:]).clamp_max(0).exp().tril()
    kT=k.transpose(1,2)
    lower=(d*torch.bmm(k,kT)*b).tril(-1)
    innovations=torch.linalg.solve_triangular(lower,b*v,upper=False,unitriangular=True)
    return torch.bmm(d*torch.bmm(q,kT),innovations).transpose(0,1)
class States(previous.Data):
    def get(self,i,k=35):return super().get(i,k)
class Depth(previous.Suffix):
    def __init__(self,rank=8):
        assert torch.cuda.is_bf16_supported()
        self.rank=rank;self.params={};self.base={};self.enabled=True;self.activations={};self.parent={}
        self.offload=0
        meta=read(OUT/'upstream.json')
        for k,x in meta['tensors'].items():
            f=checkpoint(k)
            assert f.stat().st_size==x['length']and sha(f)==x['sha256'],k
            raw=torch.from_file(str(f),shared=False,size=math.prod(x['shape']),dtype=BF).reshape(x['shape'])
            if '.mlp.experts.'in k and k.startswith((vertex(36),vertex(37))):
                self.base[k]=raw.pin_memory();self.offload+=x['length']
            else:self.base[k]=raw.to(DEVICE)
        selected=read(OLD/'fit.json')['variants']['complete']['choice']
        f=PRE/'learned/complete'/(str(selected['step'])+'.safetensors')
        assert sha(f)==selected['sha256']
        state=load_file(str(f))
        for k in previous.TARGETS.values():
            self.parent[k]=(state[k+'.left'].to(DEVICE),state[k+'.right'].to(DEVICE))
        torch.manual_seed(280736)
        for k in TARGETS.values():
            n,d=self.base[k].shape
            self.params[k]=(torch.nn.Parameter(torch.zeros(n,rank,device=DEVICE)),
                      torch.nn.Parameter(torch.randn(rank,d,device=DEVICE)/math.sqrt(d)))
        print('Loaded',len(self.base),'BF16 arrays, staged on CPU',self.offload,'bytes, trainable',sum(p.numel()for p in self.trainable()),flush=True)
    def linear(self,k,x):
        y=F.linear(x.to(BF),self.base[k]).float()
        if k in self.parent:
            a,b=self.parent[k];y=y+F.linear(F.linear(x.float(),b),a)
        if self.enabled and k in self.params:
            a,b=self.params[k];y=y+F.linear(F.linear(x.float(),b),a)
        return y
    def moe(self,x,l):
        tag=vertex(l)+'mlp.'
        h,coeff=self.mix(x,vertex(l)+'mlp_hyper_connection.')
        z=self.linear(tag+'gate.weight',h)
        values,selected=torch.topk(z,8,dim=-1)
        prob=values.softmax(-1)
        n=len(h);ids,perm=selected.flatten().sort(stable=True)
        start=torch.arange(len(ids),device=DEVICE)
        pos=start-torch.where(ids!=torch.roll(ids,1),start,0).cummax(dim=0).values
        width=int(pos.max())+1;dst=ids*width+pos
        padded=h.new_zeros((256*width,2048),dtype=BF).index_copy_(0,dst,h[perm//8].to(BF)).view(256,width,-1)
        g,u=project(padded,self.base[tag+'experts.gate_up_proj']).chunk(2,-1)
        out=project(F.silu(g)*u,self.base[tag+'experts.down_proj'])
        restore=torch.empty_like(perm).scatter_(0,perm,dst)
        y=out.flatten(0,1)[restore].view(n,8,2048).float()
        route=(y*prob.unsqueeze(-1)).sum(1)
        a=tag+'shared_expert.'
        sh=self.linear(a+'down_proj.weight',F.silu(self.linear(a+'gate_proj.weight',h))*self.linear(a+'up_proj.weight',h))
        return x+coeff*(sh*torch.sigmoid(self.linear(tag+'shared_expert_gate.weight',h))+route)[:,None,:]
    def recurrent(self,x,l=36):
        h,inj=self.mix(x,vertex(l)+'attn_hyper_connection.')
        a=vertex(l)+'linear_attn.'
        raw=self.linear(a+'in_proj_qkv.weight',h)
        w=self.base[a+'conv1d.weight'][:,0,:].float()
        padded=F.pad(raw,(0,0,3,0))
        series=F.silu(sum(padded[j:j+len(x)]*w[:,j]for j in range(4)))
        q,k,v=series.split((2048,2048,4096),-1)
        def expand(y):
            z=y.reshape(-1,16,128)
            return (z*torch.rsqrt(z.square().sum(-1,keepdim=True)+1.e-6)).repeat_interleave(2,1)
        z=self.linear(a+'in_proj_z.weight',h).view(-1,32,128)
        beta=self.linear(a+'in_proj_b.weight',h).sigmoid()
        alpha=self.linear(a+'in_proj_a.weight',h)
        decay=-self.base[a+'A_log'].float().exp()*F.softplus(alpha+self.base[a+'dt_bias'].float())
        o=recurrence(expand(q)/math.sqrt(128),expand(k),v.reshape(-1,32,128),beta,decay)
        o=o*torch.rsqrt(o.square().mean(-1,keepdim=True)+1e-6)*self.base[a+'norm.weight'].float()
        return (o*z.sigmoid()).reshape(-1,4096),inj
    def forward(self,x,selected=None,cache=None,inspect=False):
        states=[]
        for i in (36,37,38):
            o,inj=self.recurrent(x,i)if i!=36 or cache is None else cache
            x=self.moe(x+inj*self.linear(vertex(i)+'linear_attn.out_proj.weight',o)[:,None,:],i)
            if inspect:states.append(x)
        h=self.attention(x)
        z=self.moe(h if selected is None else h[selected],39)
        if inspect:return states+[z]
        return self.decode(z)
def independent():
    torch.manual_seed(119)
    shape=(17,3,8)
    q,k,v=[F.normalize(torch.randn(shape,dtype=torch.double,device=DEVICE),dim=-1).requires_grad_()for _ in range(3)]
    b=torch.rand(shape[:2],device=DEVICE,dtype=torch.double,requires_grad=True)
    decay=(-torch.rand_like(b)).requires_grad_()
    s=q.new_zeros(3,8,8);out=[]
    for i in range(17):
        s=s*decay[i,:,None,None].exp()
        r=b[i,:,None]*(v[i]-torch.bmm(k[i,:,None],s).squeeze(1))
        s=s+k[i,:,:,None]*r[:,None,:]
        out.append(torch.bmm(q[i,:,None],s).squeeze(1))
    args=[q,k,v,b,decay];a=torch.stack(out);z=recurrence(*args)
    w=torch.randn_like(z)
    aa=torch.autograd.grad((w*a).sum(),args);zz=torch.autograd.grad((w*z).sum(),args)
    err=max(float((u-v).abs().max())for u,v in zip(aa,zz))
    f=float((a-z).abs().max().detach())
    assert max(err,f)<1e-9
    x=torch.randn(64,7,64,device=DEVICE,dtype=BF,requires_grad=True)
    buf=torch.randn(64,48,64,dtype=BF).pin_memory()
    y=project(x,buf);ref=project(x,buf.cuda());p=torch.randn_like(y)
    g1=torch.autograd.grad((p*y).sum(),x)[0];g2=torch.autograd.grad((p*ref).sum(),x)[0]
    pe=max(float((g1-g2).abs().max()),float((ref-y).abs().max().detach()))
    assert pe==0
    return dict(forward=f,grad=err,paged=pe)
def diagnostic(model):
    data=States(RUN/'mechanism/on');rows=[]
    prior=model.parent;model.parent={}
    with torch.no_grad():
        for i,r in enumerate(data.rows):
            states=model.forward(data.get(i),inspect=True);logits=model.decode(states[-1][-1:])[0]
            cos=[float(F.cosine_similarity(state.flatten(1),data.get(i,layer).flatten(1)).mean())for layer,state in enumerate(states,36)]
            rows.append(dict(id=r['id'],native=r['top'][0],reconstructed=int(logits.argmax()),cosine=cos,overlap=len(set(r['top'])&set(logits.topk(16).indices.tolist()))))
            print(rows[-1],flush=True)
    model.parent=prior
    assert all(min(x['cosine'])>.965 for x in rows)
    data.rows[1]['spans']=data.rows[1]['spans']
    idx,labels,weights=data.objective(1)
    loss=(F.cross_entropy(model.forward(data.get(1),idx),labels,reduction='none')*weights).sum()
    loss.backward()
    grads={k:float(a.grad.norm())for k,(a,b)in model.params.items()}
    assert all(math.isfinite(v)and v>0 for v in grads.values())
    for p in model.trainable():p.grad=None
    d=dict(numeric=independent(),observations=rows,gradients=grads,peak=torch.cuda.max_memory_allocated(),page_bytes=model.offload,
           trainable=sum(x.numel()for x in model.trainable()),torch=str(torch.__version__))
    save(OUT/'diagnostic.json',d);print('Check',d['numeric'],d['peak'],flush=True)
if __name__=='__main__':diagnostic(Depth())
