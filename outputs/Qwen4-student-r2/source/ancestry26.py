"""Independent spot test on every matrix name changed from stock, including routed-expert samples."""
from base26 import *
import map26 as coords, lineage26 as lin
import numpy as np,struct
def q4k(buf):
    b=np.frombuffer(buf,dtype='u1').reshape(-1,144)
    d=b[:,:4].copy().view('<f2').astype('f');sc=b[:,4:16]
    a=np.hstack([sc[:,:4]&63,(sc[:,8:]&15)|((sc[:,:4]>>6)<<4)])
    m=np.hstack([sc[:,4:8]&63,(sc[:,8:]>>4)|((sc[:,4:8]>>6)<<4)])
    x=b[:,16:].reshape(len(b),4,32)
    codes=np.stack([x&15,x>>4],axis=2).reshape(-1,8,32).astype('f')
    return ((d[:,:1]*a)[:,:,None]*codes-(d[:,1:]*m)[:,:,None]).reshape(-1,512)
def read_header(f):
    tag=f['rfilename'][:11];h=lin.grab(lin.OFF,f,0,65536,tag+'.meta')
    n=struct.unpack('<Q',h[:8])[0];assert n<2**26
    if n+8>len(h):h=lin.grab(lin.OFF,f,0,n+8,tag+'.long')
    return n+8,json.loads(h[8:n+8])
def run():
    index,files=coords.get_index()
    changes=read(OUT/'lineage.json')
    raw=(H/'P3.gguf').read_bytes();assert digest(raw)==changes['adapter']['sha']
    meta,delta=lin.header(raw)
    layout=read(OUT/'layout.json')['projections']
    order=layout[mixer(24)]['gguf_from_hf']
    assert len(order)==32 and all(z['gguf_from_hf']==order for k,z in layout.items()if '.ssm_out.'in k)
    file=next((APP/'models').glob('*00001-of-00002.gguf'))
    def evaluate(k):
        i=int(k.split('.')[1]);routed='down_exps' in k
        hf=f'model.language_model.layers.{i}.mlp.experts.down_proj'if routed else coords.target(k)
        item=files[index[hf]];pos,table=read_header(item);m=table[hf]
        assert m['shape']==IDX[k]['shape_gguf'][::-1]and m['dtype']=='BF16',(hf,m)
        ex=(i*67+31)%256 if routed else 0
        row=944;rows=160;start=ex*2048+row;dim=m['shape'][-1]
        offset=pos+m['data_offsets'][0]+start*dim*2
        content=lin.grab(lin.OFF,item,offset,rows*dim*2,'hf-'+k+'.bin')
        x=(np.frombuffer(content,'<u2').astype('<u4')<<16).view('<f4').reshape(rows,dim)
        if '.ssm_out.'in k:x=x.reshape(rows,32,128)[:,order,:].reshape(rows,dim)
        if routed:
            with file.open('rb')as f:
                f.seek(IDX[k]['byte_offset_in_shard']+start*288);q=f.read(rows*288)
            ref=q4k(q)
        else:
            with file.open('rb')as f:
                width=34*dim//32;f.seek(IDX[k]['byte_offset_in_shard']+start*width);q=f.read(rows*width)
            ref=lin.m.decode(q).reshape(rows,dim)
        def factor(l):
            d=delta[k+'.lora_'+l]
            v=np.frombuffer(raw,dtype='<f2',offset=d['offset'],count=math.prod(d['shape'])).reshape(d['shape'])
            return (v[ex]if routed else v).astype('f')
        update=factor('b')[row:row+rows]@factor('a')
        resid=ref-x
        norm=float(np.linalg.norm(ref))
        coeff=float(np.sum(resid*update)/np.sum(update**2))
        return dict(layer=i,hf=hf,source=index[hf],range_offset=offset,expert=ex if routed else None,rows=[row,row+rows],
          shape=m['shape'],group='experts'if routed else k.split('.')[2],upstream=digest(content),native=digest(q),original=float(np.linalg.norm(resid))/norm,
          with_delta=float(np.linalg.norm(resid-update))/norm,reverse=float(np.linalg.norm(resid+update))/norm,coefficient=coeff)
    seen={}
    for i in range(8,34):
        for k in [mixer(i),shared(i),f'blk.{i}.ffn_down_exps.weight']:
            seen[k]=evaluate(k)
        print('Layer',i,[round(seen[k]['coefficient'],3)for k in list(seen)[-3:]],flush=True)
    assert len(seen)==78 and sorted(seen)==changes['changed']
    summary={}
    for g in sorted(set(x['group']for x in seen.values())):
        group=[x for x in seen.values()if x['group']==g]
        summary[g]=dict(n=len(group),closer=sum(x['with_delta']<x['original']for x in group),
            medians={f:statistics.median(x[f]for x in group)for f in ['original','with_delta','reverse','coefficient']})
    save(OUT/'ancestry.json',dict(source=lin.PINS[lin.OFF],rows=seen,summary=summary,
       scope='HF BF16 bytes versus the installed GGUF and P3 delta in GGUF coordinates, one contiguous 160-row band per tensor and one preselected expert per routed tensor. Sampled direction and residual tests do not prove full-precision or inference equivalence.'))
    print(summary)
if __name__=='__main__':run()
