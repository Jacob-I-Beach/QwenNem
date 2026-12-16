"""Differentiable BF16 upper network on actual SC117 four-stream states. One independent sequence at a time.
For these short text contexts all previous tokens are within the attention budget.
See the Qwen4 model card, Transformers modeling_qwen4_moe.py and the pinned run metadata."""
from base27 import *
aux()
import torch
import torch.nn.functional as F
import numpy as np
torch.set_num_threads(3)
torch.manual_seed(270721)
BF=torch.bfloat16
DEVICE='cuda'
N='model.language_model.'
TARGETS={native(38,'ssm_out'):vertex(38)+'linear_attn.out_proj.weight'}
for l in (38,39):
    for key in ('gate','down'):TARGETS[native(l,'ffn_'+key+'_shexp')]=vertex(l)+'mlp.shared_expert.'+key+'_proj.weight'
for key in ('q','k','v','o'):
    TARGETS[native(39,'attn_'+('output'if key=='o'else key))]=vertex(39)+'self_attn.'+key+'_proj.weight'
def rms(x,w):
    z=x.float()
    return z*torch.rsqrt(z.square().mean(-1,keepdim=True)+1e-6)*(w.float()+1.)
class Data:
    def __init__(self,path):
        self.rows=base26.load(path/'index.jsonl');self.path=path
        self.off=np.cumsum([0]+[len(x['tokens'])for x in self.rows])
        self.maps={}
    def get(self,i,k=37):
        if k not in self.maps:
            self.maps[k]=np.memmap(self.path/f'x{k}.f32',mode='r',dtype='<f4',shape=(self.off[-1],4,2048))
        return torch.from_numpy(self.maps[k][self.off[i]:self.off[i+1]].copy()).to(DEVICE)
    def objective(self,i,style='all'):
        r=self.rows[i];spans=r['spans']
        if style=='last':spans=spans[-1:]
        src=[];y=[];mass=[]
        for a,b in spans:
            assert r['tokens'][a-1]==248069 and r['tokens'][b-1]==248046
            tag=r['tokens'][a]==248058
            weights=[1.]*int(b-a)
            # Preserve all action, argument and answer tokens. Upweight the first move and function selection.
            if tag:
                for j in range(1,min(9,len(weights))):weights[j]=2.5
            weights[0]=4.;weights[-1]=.7
            scale=(.85 if tag else 1.)/sum(weights)
            mass.extend(x*scale for x in weights)
            src.extend(range(a-1,b-1));y.extend(r['tokens'][a:b])
        assert len(y)>0
        w=torch.tensor(mass,device=DEVICE)
        return torch.tensor(src,device=DEVICE),torch.tensor(y,device=DEVICE),w/w.sum()
class Suffix:
    def __init__(self,rank=12):
        assert torch.cuda.is_available() and torch.cuda.is_bf16_supported()
        self.rank=rank;info=read(OUT/'upstream.json')
        self.params={};self.base={};self.enabled=True;self.activations={}
        for key,v in info['tensors'].items():
            path=WEIGHTS/(key+'.bf16')
            assert path.stat().st_size==v['length'] and sha(path)==v['sha256']
            data=torch.from_file(str(path),shared=False,size=math.prod(v['shape']),dtype=BF).reshape(v['shape'])
            self.base[key]=data.to(DEVICE)
        for k in TARGETS.values():
            n,d=self.base[k].shape
            self.params[k]=(torch.nn.Parameter(torch.zeros(n,rank,device=DEVICE)),
                            torch.nn.Parameter(torch.randn(rank,d,device=DEVICE)/math.sqrt(d)))
        print('Loaded BF16 tensors',len(self.base),'bytes',info['bytes'],'trainable',sum(x.numel()for x in self.trainable()),flush=True)
    def trainable(self):return [q for pair in self.params.values()for q in pair]
    def linear(self,k,x):
        y=F.linear(x.to(BF),self.base[k]).float()
        if self.enabled and k in self.params:
            l,r=self.params[k]
            y=y+F.linear(F.linear(x.float(),r),l)
        return y
    def mix(self,x,tag,final=False):
        z=rms(x,self.base[tag+'hc_norm.weight'].reshape(4,2048)).flatten(1)
        u=F.silu(self.linear(tag+'input_mix_weight_down.weight',z)*.25)
        gate=self.linear(tag+'input_mix_weight_up.weight',u).sigmoid()
        m=(z*gate).view(-1,4,2048).mean(1)
        if final:return m
        return m,2*torch.sigmoid(self.linear(tag+'block_inject_weight.weight',z)*.25).unsqueeze(-1)
    def moe(self,x,l):
        tag=vertex(l)+'mlp.'
        h,coeff=self.mix(x,vertex(l)+'mlp_hyper_connection.')
        # Gradients pass through the routing probabilities on the selected experts. Indices are discrete.
        z=self.linear(tag+'gate.weight',h)
        values,selected=torch.topk(z,8,dim=-1)
        weight=values.softmax(-1)
        n=h.shape[0];ids=selected.reshape(-1)
        sorted_ids,perm=ids.sort(stable=True)
        starts=torch.arange(len(ids),device=DEVICE)
        local=starts-torch.where(sorted_ids!=torch.roll(sorted_ids,1),starts,0).cummax(dim=0).values
        width=int(local.max())+1
        where=sorted_ids*width+local
        # Rectangular bucket, linear work only. Every expert can receive different tokens.
        shape=(256*width,h.shape[-1])
        packed=h.new_zeros(shape,dtype=BF).index_copy_(0,where,h[perm//8].to(BF))
        p=packed.view(256,width,-1)
        v=torch.bmm(p,self.base[tag+'experts.gate_up_proj'].transpose(1,2))
        gate,up=v.chunk(2,dim=-1)
        outputs=torch.bmm(F.silu(gate)*up,self.base[tag+'experts.down_proj'].transpose(1,2))
        undo=torch.empty_like(perm).scatter_(0,perm,where)
        y=outputs.flatten(0,1)[undo].view(n,8,2048).float()
        routed=(y*weight.unsqueeze(-1)).sum(1)
        a=tag+'shared_expert.'
        sh=self.linear(a+'down_proj.weight',F.silu(self.linear(a+'gate_proj.weight',h))*self.linear(a+'up_proj.weight',h))
        branch=sh*torch.sigmoid(self.linear(tag+'shared_expert_gate.weight',h))+routed
        return x+coeff*branch[:,None,:]
    @torch.no_grad()
    def recurrent(self,x):
        h,inj=self.mix(x,vertex(38)+'attn_hyper_connection.')
        a=vertex(38)+'linear_attn.'
        raw=self.linear(a+'in_proj_qkv.weight',h)
        seq=F.silu(F.conv1d(F.pad(raw.T[None],(3,0)),self.base[a+'conv1d.weight'].float(),groups=8192))[0].T
        q,k,v=seq.split([2048,2048,4096],-1)
        def expand(s):
            flat=s.reshape(-1,16,128)
            return (flat*torch.rsqrt(flat.square().sum(-1,keepdim=True)+1e-6)).repeat_interleave(2,1)
        q=expand(q)/math.sqrt(128);k=expand(k);v=v.reshape(-1,32,128)
        z=self.linear(a+'in_proj_z.weight',h).view(-1,32,128)
        beta=self.linear(a+'in_proj_b.weight',h).sigmoid()
        alpha=self.linear(a+'in_proj_a.weight',h)
        decay=torch.exp(-self.base[a+'A_log'].float().exp()*F.softplus(alpha+self.base[a+'dt_bias'].float()))
        state=x.new_zeros((32,128,128));out=[]
        for i in range(len(x)):
            state.mul_(decay[i,:,None,None])
            estimate=torch.bmm(k[i,:,None,:],state).squeeze(1)
            innovation=(v[i]-estimate)*beta[i,:,None]
            state.baddbmm_(k[i,:,:,None],innovation[:,None,:])
            out.append(torch.bmm(q[i,:,None,:],state).squeeze(1))
        o=torch.stack(out)
        o=o*torch.rsqrt(o.square().mean(-1,keepdim=True)+1e-6)*self.base[a+'norm.weight'].float()
        return (o*z.sigmoid()).reshape(-1,4096),inj
    def attention(self,x):
        n=x.shape[0];assert n<=1024
        p=vertex(39)+'self_attn.'
        h,inj=self.mix(x,vertex(39)+'attn_hyper_connection.')
        q,g=self.linear(p+'q_proj.weight',h).view(n,16,512).chunk(2,-1)
        k=self.linear(p+'k_proj.weight',h).view(n,2,256)
        v=self.linear(p+'v_proj.weight',h).view(n,2,256)
        freq=1e7**(-torch.arange(0,64,2,device=DEVICE).float()/64)
        angle=torch.arange(n,device=DEVICE).view(-1,1,1)*freq[None,None,:]
        cos,sin=angle.cos(),angle.sin()
        def rotate(v):
            a,b,c=v.split((32,32,192),-1)
            return torch.cat([a*cos-b*sin,b*cos+a*sin,c],-1).transpose(0,1)
        q=rotate(rms(q,self.base[p+'q_norm.weight']))
        k=rotate(rms(k,self.base[p+'k_norm.weight'])).repeat_interleave(8,0)
        v=v.transpose(0,1).repeat_interleave(8,0)
        out=F.scaled_dot_product_attention(q[None].to(BF),k[None].to(BF),v[None].to(BF),is_causal=True)
        combined=(out[0].transpose(0,1).float()*torch.sigmoid(g)).reshape(n,4096)
        return x+inj*self.linear(p+'o_proj.weight',combined)[:,None,:]
    def forward(self,x,selected=None,cache=None,inspect=False):
        o,inj=self.recurrent(x)if cache is None else cache
        y=x+inj*self.linear(vertex(38)+'linear_attn.out_proj.weight',o)[:,None,:]
        y=self.moe(y,38)
        h=self.attention(y)
        # The final FFN and head are positionwise. Retain every supervised position after full causal attention.
        z=self.moe(h if selected is None else h[selected],39)
        if inspect:return y,z
        return self.decode(z)
    def decode(self,z):
        m=self.mix(z,N+'hyper_connection_mixer.',True)
        return self.linear('lm_head.weight',m)
def diagnostic():
    t=Suffix()
    data=Data(RUN/'calibration/on')
    summary=[]
    for i,v in enumerate(data.rows):
        x=data.get(i)
        with torch.no_grad():
            h,y=t.forward(x,inspect=True)
            scores=t.decode(y[-1:])[0]
            actual=t.decode(data.get(i,39)[-1:])[0]
            def compare(u,v):
                return dict(cosine=float(F.cosine_similarity(u.flatten(1),v.flatten(1)).mean()),relative=float((u-v).norm()/v.norm()))
            def logits(a):
                ids=torch.tensor(v['top'],device=DEVICE)
                b=torch.tensor(v['scores'],device=DEVICE)
                return dict(top=int(a.argmax()),rank=int((a>a[ids[0]]).sum())+1,overlap=len(set(v['top'])&set(a.topk(16).indices.tolist())),mae=float((a[ids]-b).abs().mean()))
            row=dict(id=v['id'],tokens=len(v['tokens']),block38=compare(h,data.get(i,38)),block39=compare(y,data.get(i,39)),native=v['top'][0],full=logits(scores),head=logits(actual))
            print(row,flush=True);summary.append(row)
    i=1;pos,target,mass=data.objective(i);x=data.get(i)
    y=t.forward(x,pos);loss=(F.cross_entropy(y,target,reduction='none')*mass).sum()
    loss.backward()
    grads={k:float(v[0].grad.norm())for k,v in t.params.items()}
    assert all(math.isfinite(v)and v>0 for v in grads.values())
    q=dict(rows=summary,gradients=grads,loss=float(loss.detach()),peak=torch.cuda.max_memory_allocated(),torch=str(torch.__version__),device=torch.cuda.get_device_name())
    save(OUT/'diagnostic.json',q);print('Backprop',q['loss'],min(grads.values()),'peak',q['peak'],flush=True)
if __name__=='__main__':diagnostic()
