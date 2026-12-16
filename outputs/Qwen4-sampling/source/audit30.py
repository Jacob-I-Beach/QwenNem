"""Check the actual GGUF directories and the expected cost of changing only the fused recurrent inputs."""
from common30 import *
import struct
def power(n,d,e):
    # Exact paired sign test averaged over the number of discordant binary outcomes.
    p=(d+e)/(2*d)
    total=0
    for k in range(n+1):
        term=math.comb(n,k)*d**k*(1-d)**(n-k)
        cdf=0;lo=-1
        for i in range(k//2+1):
            cdf+=math.comb(k,i)/2**k
            if 2*cdf>.05:break
            lo=i
        total+=term*sum(math.comb(k,m)*p**m*(1-p)**(k-m)for m in range(k+1) if m<=lo or m>=k-lo)
    return total
def audit():
    sys.path.insert(0,str(P/'qwen4-backend'))
    from weight_audit import Header
    index=O/'Qwen4-divergence-study/tensor-atlas.json'
    catalog=read(index)['rows'];mib=2**20;observed={};sizes={};meta={}
    for f in sorted((APP/'models').glob('*abliterated-UD-IQ4_XS-0000*-of-00002.gguf')):
        with f.open('rb')as h:header=Header(h.read(24*mib))
        for cap,fmt in [('temp','f'),('top_k','i'),('top_p','f')]:
            name=('general.sampling.'+cap).encode()
            offset=header.raw.find(struct.pack('<Q',len(name))+name)
            if offset>=0:
                start=offset+8+len(name)
                kind,val=struct.unpack('<I'+fmt,header.raw[start:start+8])
                assert kind==(6 if fmt=='f'else 5)
                meta[cap]=round(val,6)
        seq=sorted(header.tensors,key=lambda k:header.tensors[k][0])
        for i,k in enumerate(seq):
            assert k not in observed
            off,kind,dims=header.tensors[k]
            bound=header.start+header.tensors[seq[i+1]][0]if i+1<len(seq)else f.stat().st_size
            sizes[k]=bound-header.start-off
            observed[k]=(kind,list(dims),header.start+off)
    assert meta==dict(temp=1.0,top_p=.95,top_k=20)
    assert len(catalog)==len(observed)==912
    groups=collections.defaultdict(list)
    for v in catalog:
        k=v['name']
        assert observed[k]==(v['ggml_type'],v['shape_gguf'],v['byte_offset_in_shard'])
        assert sizes[k]==v['byte_span_including_padding']
        if v['scope']=='trunk block'and v['layer']<40:groups[v['storage_family']].append(v)
    rows=groups['attn_qkv_gate.weight']
    assert len(rows)==30 and all(t['encoding']=='Q5_K' and not t['differs_from_stock']for t in rows)
    elements=sum(t['elements']for t in rows)
    old=sum(sizes[t['name']]for t in rows)
    assert old==elements//256*176
    result=dict(atlas=sha(index),headers=len(observed),metadata=meta,groups={k:dict(encoding=dict(collections.Counter(q['encoding']for q in lst)),
        elements=sum(q['elements']for q in lst),modified=sum(q['differs_from_stock']for q in lst))for k,lst in groups.items()},
        candidate=dict(scope='30 attn_qkv_gate.weight inputs, sizes in MiB, incremental encoded bytes only',current=old/mib,
         q6_extra=(elements//256*210-old)/mib,q8_extra=(elements//32*34-old)/mib),
        power=[dict(n=n,discordance=d,effect=e,power=power(n,d,e))for n in (32,64,256,512,800)for d in (.15,.25,.4)for e in (.05,.1)])
    print(result['candidate']);print([v for v in result['power']if v['discordance']==.25])
    save(OUT/'tensor-check.json',result)
if __name__=='__main__':audit()
