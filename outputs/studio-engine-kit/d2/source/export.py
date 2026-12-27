"""Quantize a relative update against the exact Q8_0 source. Write sidecars only."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='2',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2')
from local import *
import numpy as np,math
def decode(b):
    raw=np.frombuffer(b,'u1').reshape(-1,34)
    return raw[:,:2].copy().view('<f2').astype('f'),raw[:,2:].copy().view('i1').astype('f')
def value(b):
    scale,q=decode(b)
    return q*scale
def encode(source,change,adaptive):
    if not np.any(change):return source
    scale,code=decode(source);target=scale*code+change.reshape(-1,32)
    def quant(s):return np.rint(target/np.where(s==0,1,s)).clip(-128,127)
    def error(s,q):return ((s*q-target)**2).sum(1,keepdims=True)
    def ls(q):
        denom=(q*q).sum(1,keepdims=True)
        return ((q*target).sum(1,keepdims=True)/np.where(denom>0,denom,1)).astype('<f2').astype('f')
    best_s=scale;best_q=quant(best_s)
    if adaptive:
        loss=error(best_s,best_q)
        def try_pair(s,q):
            nonlocal loss,best_s,best_q
            err=error(s,q);wins=err<loss
            best_s=np.where(wins,s,best_s);best_q=np.where(wins,q,best_q)
            loss=np.minimum(loss,err)
        # Original scales, preserving the old codes with a refit, and two rounds of code/scale refinement.
        try_pair(scale,code)
        try_pair(ls(code),code)
        for _ in range(2):
            fitted=ls(best_q)
            try_pair(fitted,quant(fitted))
        s=(np.abs(target).max(1,keepdims=True)/127).astype('<f2').astype('f')
        q=quant(s);try_pair(s,q);try_pair(ls(q),q)
    assert np.isfinite(best_s).all()
    return np.concatenate([best_s.astype('<f2').view('u1'),best_q.astype('i1').view('u1')],axis=1).tobytes()
def summary(d,a,w,nchanges,nscale):
    dot=lambda p,q:float(np.einsum('ij,ij->',p,q,dtype='float64',optimize=False))
    a2=dot(a,a);d2=dot(d,d);w2=dot(w,w);ad=dot(a,d)
    return dict(actual2=a2,desired2=d2,base2=w2,dot=ad,error2=dot(a-d,a-d),
           retained=ad/d2,cos=ad/math.sqrt(max(1e-38,a2*d2)),relative=math.sqrt(a2/w2),
           changed=nchanges,scales=nscale)
def main(smaller=False):
    import sys
    sys.path.insert(0,str(RIG.parents[1]/'work/qop26/auxiliary'))
    from safetensors.numpy import load_file
    basics()
    step=read(ROOT/'step.json');require(ROOT/'step.safetensors',step['artifact'])
    factors=load_file(ROOT/'step.safetensors')
    assert len(factors)==60 and step['zero_restored']
    bind=read(zero/'binding.json');stats={}
    order=read(D1/'match.json')['order']
    for tag,mult in ([('small',1)]if smaller else [('fixed',1),('adaptive',1),('reverse',-1)]):
        halt();folder=EXPORTS/tag;folder.mkdir(parents=True,exist_ok=True)
        report={}
        with (folder/'side.q8').open('wb') as out,(zero/'side.q8').open('rb')as src:
            for name,item in step['shape'].items():
                k=item['key'];rec=bind['tensors'][k]
                src.seek(rec['offset']);source=src.read(rec['span'])
                assert rec['ty']==8 and len(source)==rec['span']
                left=factors[name+'.left'];right=factors[name+'.right']
                assert left.shape[1]==8==right.shape[0]
                if '.ssm_out.'in k:right=right.reshape(8,32,128)[:,order,:].reshape(8,-1)
                d=((left*(mult*(read(ROOT/'opening-plan.json')['relative']if smaller else step['chosen'])))@right).reshape(-1,32)
                w=value(source)
                assert w.shape==d.shape
                assert encode(source,d*0,True)==source
                nextdata=encode(source,d,tag!='fixed')
                assert len(nextdata)==len(source)
                a=value(nextdata)-w
                b0=np.frombuffer(source,'u1').reshape(-1,34);b1=np.frombuffer(nextdata,'u1').reshape(-1,34)
                report[k]=summary(d,a,w,int(np.sum(b0!=b1)),int((b0[:,:2]!=b1[:,:2]).any(1).sum()))
                out.seek(rec['offset']);out.write(nextdata)
        assert (folder/'side.q8').stat().st_size==(zero/'side.q8').stat().st_size
        write(folder/'binding.json',bind)
        total={k:sum(x[k]for x in report.values())for k in ('actual2','desired2','dot','base2','error2','changed','scales')}
        total.update(cos=total['dot']/math.sqrt(max(1e-38,total['actual2']*total['desired2'])),
            retained=total['dot']/total['desired2'],relative=math.sqrt(total['actual2']/total['base2']),
            saved_error=1-total['error2']/total['desired2'],sha=sha(folder/'side.q8'))
        stats[tag]=dict(total=total,matrices=report)
        assert total['relative']<.02
        if tag!='fixed':assert total['changed']>0 and total['dot']>0
        log(tag,total['changed'],total['scales'],total['relative'],total['cos'],total['retained'])
    if smaller:
        write(ROOT/'small.json',stats);return
    assert stats['adaptive']['total']['error2']<=stats['fixed']['total']['error2']+1.e-10
    assert all(v['error2']<=stats['fixed']['matrices'][k]['error2']+1.e-10 for k,v in stats['adaptive']['matrices'].items())
    write(ROOT/'export.json',stats)
if __name__=='__main__':
    if sys.argv[1]=='check':
        rng=np.random.default_rng(909)
        w=rng.normal(size=(1200,32)).astype('f')
        s=(np.abs(w).max(1,keepdims=True)/127).astype('<f2')
        raw=np.concatenate((s.view('u1'),np.rint(w/s).clip(-128,127).astype('i1').view('u1')),axis=1).tobytes()
        w=value(raw)
        for d in [w*0,w*.003,rng.normal(size=w.shape).astype('f')*.001]:
            f=encode(raw,d,False);a=encode(raw,d,True)
            assert len(a)==len(raw)==len(f)
            assert np.linalg.norm(value(a)-w-d)<=np.linalg.norm(value(f)-w-d)+1e-8
            if not np.any(d):assert a==raw==f
        print('code and scale tests passed')
    else:main(sys.argv[1]=='small')
