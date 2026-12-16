"""R4 is an increment on actual R3 bytes. Restore untouched tensors literally on disabled groups."""
from base28 import *
aux()
import math16 as m,fit16 as old
import numpy as np
from safetensors.numpy import load_file
from export27 import hf
def order(k,a):
    if '.ssm_out.'not in k:return a
    # Native head interleave. Confirm on every full matrix against unmodified GGUF before accepting.
    perm=list(range(0,32,2))+list(range(1,32,2))
    return a.reshape(len(a),32,128)[:,perm,:].reshape(a.shape)
from build28 import NAMES
def parent(k):
    if k.startswith(('blk.36.','blk.37.')):return m.raw(k)
    folder=PRE/'variants/complete'
    base=read(OLD/'exports/complete.json')
    rec=read(folder/'binding.json')['tensors'][k]
    with (folder/'weights.q8').open('rb')as f:
        f.seek(rec['offset']);q=f.read(rec['span'])
    assert digest(q)==base['tensors'][k]['deployed']
    return q
def export(tag):
    d=H/'variants'/tag;d.mkdir(exist_ok=True,parents=True)
    chosen=None;factors={}
    if tag!='same':
        chosen=read(OUT/'fit.json')['variants'][tag]['choice']
        p=H/'learned'/tag/(str(chosen['step'])+'.safetensors')
        assert sha(p)==chosen['hash']
        factors=load_file(str(p))
    stats={};bindings={};dest=d/'weights.q8'
    for_write=dest.with_suffix('.intermediate')
    with for_write.open('wb')as fh:
        for k in NAMES:
            source=parent(k);name=hf(k)
            w=m.decode(source).reshape(IDX[k]['shape_gguf'][::-1])
            official=(np.fromfile(checkpoint(name),dtype='<u2').astype('<u4')<<16).view('<f4').reshape(w.shape)
            # Qualify the orientation using the original untouched checkpoint before either trained update.
            match=float(np.linalg.norm(order(k,official)-m.weight(k))/np.linalg.norm(official))
            assert match<.013,k
            trained=name+'.left'in factors
            if trained:delta=factors[name+'.left']@order(k,factors[name+'.right'])
            else:delta=np.zeros_like(w)
            assert trained==(tag=='r4'or tag=='upper'and k.startswith(('blk.38.','blk.39.')))
            b=old.pack(source,delta)
            assert len(b)==len(source)and fh.tell()%32==0
            actual=m.decode(b).reshape(w.shape)-w
            change=float(np.linalg.norm(actual)/np.linalg.norm(w))
            if trained:assert 0<change<.025
            else:assert source==b
            stats[k]=dict(source=name,base_error=match,prior=digest(source),deployed=digest(b),trained=trained,change=change,
                cosine=float((delta*actual).sum()/max(1e-12,np.linalg.norm(delta)*np.linalg.norm(actual))),
                changed_bytes=int(np.count_nonzero(np.frombuffer(source,'u1')!=np.frombuffer(b,'u1'))))
            bindings[k]=dict(offset=fh.tell(),span=len(b),ty=8,dims=IDX[k]['shape_gguf'])
            fh.write(b)
    if dest.exists():assert sha(for_write)==sha(dest)
    for_write.replace(dest)
    save(d/'binding.json',dict(format='same-layout-gguf-v1',source=dest.name,tensors=bindings))
    save(OUT/'exports'/(tag+'.json'),dict(weights=tag,choice=chosen,file=sha(dest),binding=sha(d/'binding.json'),bytes=dest.stat().st_size,tensors=stats,driver=sha(H/'export28.py')))
    print(tag,len(bindings),sum(v['trained']for v in stats.values()),dest.stat().st_size,'bytes',flush=True)
if __name__=='__main__':
    for tag in ['same','r4','upper']:export(tag)
