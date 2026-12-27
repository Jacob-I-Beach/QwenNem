"""Training-path preflight. Use synthetic activations on a separate research graph.
No loss step or optimizer. All inherited adapters are off."""
from inventory import *
import statistics
from match import lookup,save
sys.path.insert(0,str(W/'qop28'))
import depth28 as parent
from suffix27 import torch,F,rms,BF,DEVICE
from base28 import vertex
from safetensors.torch import save_file,load_file
def load_weight(k,path,item):
    assert path.stat().st_size==item['length'] and file_hash(path)==item['sha256'],k
    matrix=torch.from_file(str(path),shared=False,size=math.prod(item['shape']),dtype=BF).reshape(item['shape'])
    return matrix if '.mlp.experts.' in k else matrix.to(DEVICE)
def targets():
    names={}
    for b in range(32,40):
        keys=['mlp.shared_expert.down_proj','mlp.shared_expert.gate_proj']
        if b%4==3:
            keys.extend('self_attn.'+v+'_proj'for v in ['q','k','v','o'])
        else:
            keys.extend(['linear_attn.out_proj','linear_attn.in_proj_qkv','linear_attn.in_proj_z'])
        for tag in keys:names[vertex(b)+tag+'.weight']=b
    return names
class Eight(parent.Depth):
    def __init__(self):
        torch.manual_seed(4131)
        assert torch.cuda.is_bf16_supported()
        self.base={};self.params={};self.activations={};self.parent={};self.enabled=False
        self.rank=8;self.orig={};self.corrected={}
        patch=lookup(ROOT/'match.json')
        assert patch['verified'],'Stop before loading an unreconciled edited range'
        new=lookup(ROOT/'stock32.json')['extra']
        self.manifest={**upper['tensors'],**new}
        assert len(self.manifest)==196
        for k,t in self.manifest.items():
            f=(ROOT/'bf16'/(k+'.bf16'))if k in new else bf(k)
            self.base[k]=load_weight(k,f,t)
        for tag,m in patch['checked'].items():
            k=m['name']
            self.orig[k]=self.base[k]
            self.corrected[k]=load_weight(k,ROOT/'rebased'/(k+'.bf16'),dict(length=m['bytes'],sha256=m['sha256'],shape=new[k]['shape']))
        self.base.update(self.corrected)
        for k in targets():
            rows,cols=self.base[k].shape
            self.params[k]=(torch.nn.Parameter(torch.zeros(rows,self.rank,device=DEVICE)),
                torch.nn.Parameter(torch.randn(self.rank,cols,device=DEVICE)/math.sqrt(cols)))
        assert len(self.params)==42 and not any(k.endswith('mlp.gate.weight')for k in self.params)
        print('loaded',len(self.base),'tensors, full routed expert sets on host. GPU MiB',torch.cuda.memory_allocated()//2**20,flush=True)
    def attention_at(self,x,layer):
        n=x.shape[0];assert n<=1024
        p=vertex(layer)+'self_attn.'
        h,inj=self.mix(x,vertex(layer)+'attn_hyper_connection.')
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
    def advance(self,x,begin,end,grad=False):
        for l in range(begin,end+1):
            def block(x,l=l):
                if l%4==3:h=self.attention_at(x,l)
                else:
                    o,inj=self.recurrent(x,l)
                    h=x+inj*self.linear(vertex(l)+'linear_attn.out_proj.weight',o)[:,None,:]
                return self.moe(h,l)
            if grad:x=torch.utils.checkpoint.checkpoint(block,x,use_reentrant=False,preserve_rng_state=False)
            else:x=block(x)
        return x
    def pair(self,y):
        return self.decode(y[-1:])[0]
def rel(x,y):return float((x-y).norm()/y.norm())
def reading(model,states,i,variant):
    native=states.rows[i]
    x=states.get(i,31)
    model.base.update(model.orig if variant=='stock' else model.corrected)
    zb=states.get(i,35)
    y=zb if variant=='four'else model.advance(x,32,35)
    end=states.get(i,39)
    out=model.advance(y,36,39)
    logits=model.pair(out)
    a,b=native['pair']
    u=logits[16:18].tolist()
    return dict(id=native['id'],variant=variant,r35=rel(y,zb),r39=rel(out,end),native_gap=a-b,
                gap=u[0]-u[1],native_top=native['top'][0],top=int(logits.argmax()),
                h35=float((y[-1]-zb[-1]).norm()/zb[-1].norm()),h39=float((out[-1]-end[-1]).norm()/end[-1].norm()))
def alignment(states):
    report=[]
    for i,r in enumerate(states.rows):
        if not r['spans']:continue
        assert len(r['spans'])==1
        a,b=r['spans'][0]
        assert a>0 and b<=len(r['tokens']) and r['tokens'][a-1]==248069 and r['tokens'][b-1]==248046
        report.append(dict(id=r['id'],tokens=len(r['tokens']),first_label=a,count=b-a))
    assert len(report)==4
    return report
def fixture(m,data,i):
    import torch.utils.checkpoint
    row=data.rows[i];src,label,_=data.objective(i)
    x=data.get(i,31)
    m.base.update(m.corrected)
    m.enabled=False
    with torch.no_grad():
        frozen=m.advance(x,32,39)
        plain=m.decode(frozen[src])
        start_loss=float(F.cross_entropy(plain,label))
    for p in m.trainable():p.grad=None
    m.enabled=True
    state=m.advance(x,32,39,grad=True)
    output=m.decode(state[src])
    delta=float((plain-output.detach()).abs().max())
    diff=float((frozen-state.detach()).abs().max())
    ce=F.cross_entropy(output,label)
    ce.backward()
    detail={}
    for name,(left,right) in m.params.items():
        assert left.grad is not None and right.grad is not None
        assert torch.isfinite(left.grad).all()and torch.isfinite(right.grad).all()
        detail[name]=dict(layer=targets()[name],parameters=left.numel()+right.numel(),left_norm=float(left.grad.norm()),right_norm=float(right.grad.norm()))
    m.enabled=False
    y=dict(id=row['id'],labels=len(label),loss=float(ce.detach()),base_loss=start_loss,
           max_logit_error=delta,max_state_error=diff,gradient=detail,
           live_left=sum(z['left_norm']>0 for z in detail.values()),live_right=sum(z['right_norm']>0 for z in detail.values()),
           allocated_mib=torch.cuda.max_memory_allocated()/2**20,reserved_mib=torch.cuda.max_memory_reserved()/2**20)
    print('fixture',y['id'],y['loss'],y['max_logit_error'],y['live_left'],y['live_right'],y['allocated_mib'],flush=True)
    return y
def run(main,tag):
    import torch.utils.checkpoint
    destination=ROOT/(tag+'.json');folder=ROOT/main/'tapped'
    data=parent.States(folder)
    assert len(data.rows)==100
    masks=alignment(data)
    model=Eight()
    dest=ROOT/(tag+'-zero.safetensors')
    adapter={k+side:t.detach().cpu().contiguous() for k,p in model.params.items() for side,t in zip(('.left','.right'),p)}
    save_file(adapter,dest)
    test=load_file(dest)
    assert set(test)==set(adapter) and all(torch.equal(test[k],adapter[k])for k in test)
    with torch.no_grad():
        for k,(a,b)in model.params.items():
            a.copy_(test[k+'.left']);b.copy_(test[k+'.right'])
            assert not bool(a.count_nonzero()) and bool(b.count_nonzero())
    result=dict(placements='frozen native lower 32, matched reconstruction of blocks 32 through 39. BF16 upper stock original or stock plus matching P3 slices, no R3 or R4. Frozen router.',identity=file_hash(dest),
              masks=masks,rank=model.rank,params=sum(p.numel()for p in model.trainable()),n_blocks=8,inputs=len(model.base),capture=lookup(folder/'receipt.json')['index'],tests=[],precision=[])
    for i in range(96,100):
        result['tests'].append(fixture(model,data,i));save(destination,result)
    assert all(a['max_state_error']==0 and a['max_logit_error']==0 and a['live_left']==42 and a['live_right']==0 for a in result['tests']), 'gradient or no-op mismatch'
    assert all(torch.equal(p.detach().cpu(),test[k+side])for k,pair in model.params.items()for side,p in zip(('.left','.right'),pair))
    selected=[i for i in range(96)if i//4%4==0]
    with torch.inference_mode():
        for i in selected:
            for variant in ('stock','matched','four'):
                result['precision'].append(reading(model,data,i,variant))
            print('replay',i,time.strftime('%X'),flush=True)
            save(destination,result)
    result['unchanged']=True
    save(destination,result)
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
