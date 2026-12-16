"""Bind only a learned difference to the exact deployed Q8 weights, preserving all original rounding at zero."""
from base27 import *
aux()
from safetensors.numpy import load_file
import math16 as m,fit16 as n
import numpy as np
from build27 import NAMES
def hf(k):
    x=k.split('.');return vertex(x[1])+{'attn_k':'self_attn.k_proj','attn_q':'self_attn.q_proj','attn_v':'self_attn.v_proj',
     'attn_output':'self_attn.o_proj','ssm_out':'linear_attn.out_proj','ffn_gate_shexp':'mlp.shared_expert.gate_proj',
     'ffn_down_shexp':'mlp.shared_expert.down_proj'}[x[2]]+'.weight'
def order(k,a):
    if '.ssm_out.'not in k:return a
    perm=read(OLD/'layout.json')['projections'][k]['gguf_from_hf']
    return a.reshape(len(a),32,128)[:,perm,:].reshape(len(a),-1)
def export(tag):
    d=H/'variants'/tag;d.mkdir(exist_ok=True,parents=True)
    sel=None
    if tag!='original':
        sel=read(OUT/'fit.json')['variants'][tag]['choice']
        p=H/'learned'/tag/(str(sel['step'])+'.safetensors');assert sha(p)==sel['sha256']
        factors=load_file(str(p))
        assert set(factors)=={hf(k)+'.'+v for k in NAMES for v in ['left','right']}
    stats={};refs={};path=d/'weights.q8'
    with path.open('wb')as f:
        for k in NAMES:
            w=m.weight(k);before=m.raw(k);key=hf(k)
            ref=(np.fromfile(WEIGHTS/(key+'.bf16'),'<u2').astype('<u4')<<16).view('<f4').reshape(w.shape)
            rel=float(np.linalg.norm(order(k,ref)-w)/np.linalg.norm(ref))
            assert rel<.012 and not IDX[k]['differs_from_stock']
            delta=np.zeros_like(w)if not sel else factors[key+'.left']@order(k,factors[key+'.right'])
            raw=n.pack(before,delta)
            assert len(raw)==len(before) and len(raw)%32==0
            edit=m.decode(raw).reshape(w.shape)-w;norm=float(np.linalg.norm(edit))
            if not sel:assert norm==0 and raw==before
            else:assert 0<norm<np.linalg.norm(w)*.035
            refs[k]=dict(offset=f.tell(),span=len(raw),dims=IDX[k]['shape_gguf'],ty=8)
            f.write(raw)
            stats[k]=dict(source=key,base_error=rel,original=digest(before),deployed=digest(raw),norm=norm,
                 change=norm/float(np.linalg.norm(w)),unrounded=float(np.linalg.norm(delta)),
                 cosine=float((delta*edit).sum()/max(1.e-15,float(np.linalg.norm(delta))*norm)),changed_bytes=int(np.sum(np.frombuffer(raw,'u1')!=np.frombuffer(before,'u1'))))
    save(d/'binding.json',dict(format='same-layout-gguf-v1',source='weights.q8',tensors=refs))
    save(OUT/'exports'/(tag+'.json'),dict(binding=sha(d/'binding.json'),file=sha(path),bytes=path.stat().st_size,
      choice=sel,tensors=stats,driver=sha(H/'export27.py')))
    print(tag,path.stat().st_size,sum(x['changed_bytes']for x in stats.values()),statistics.mean(x['cosine']for x in stats.values()),flush=True)
if __name__=='__main__':
    for tag in ['original','complete','final']:export(tag)
