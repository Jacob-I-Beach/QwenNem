"""Save the R2-only learned factors in the original HF projection coordinates. Research exchange format."""
from base26 import *
sys.path.insert(0,str(H/'auxiliary'))
import numpy as np,safetensors
from safetensors.numpy import save_file,load_file
def reorder(b,layout,inv):
    ids=layout['gguf_from_hf']
    order=np.argsort(ids)if inv else ids
    return np.ascontiguousarray(b.reshape(b.shape[0],len(ids),layout['block_width'])[:,order,:].reshape(b.shape))
def main():
    layout=read(OUT/'layout.json')
    factors=H/'factors.npz';assert sha(factors)==read(OUT/'fit.json')['factor_hash']
    raw=np.load(factors,allow_pickle=False);params={};rng=np.random.default_rng(274)
    for k,v in layout['projections'].items():
        path=v['official'].removesuffix('.weight')
        params[path+'.left']=np.ascontiguousarray(raw[k+'_0'])
        params[path+'.right']=reorder(raw[k+'_1'],v,True)
    dest=H/'r2-factors-hf.safetensors'
    save_file(params,dest,metadata={'format':'qnem-projection-factors-v1','target':'SC117 P3 on Qwen4-35B-A3B','applies':'R2 increment only','note':'W plus left times right. Never add the SC117 edits twice.'})
    p=load_file(dest);assert len(p)==48
    checks={}
    for k,v in layout['projections'].items():
        path=v['official'].removesuffix('.weight')
        left,right=p[path+'.left'],p[path+'.right']
        assert np.array_equal(reorder(right,v,False),raw[k+'_1'])
        assert np.array_equal(left,raw[k+'_0'])
        x=rng.standard_normal((9,right.shape[1])).astype('f')
        a=(reorder(x,v,False)@raw[k+'_1'].T)@raw[k+'_0'].T
        b=(x@right.T)@left.T
        err=float(np.linalg.norm(a-b)/np.linalg.norm(a))
        assert err<1e-5,err
        checks[k]=dict(relative=err,shape=[len(left),right.shape[1]],rank=len(right))
    save(OUT/'portable.json',dict(sha=sha(dest),bytes=dest.stat().st_size,native=sha(factors),source=sha(OUT/'layout.json'),count=sum(z.size for z in p.values()),checks=checks,
        software=safetensors.__version__,notes='FP32 R2 increments in HF column order. W plus left times right on a matching edited base, custom factor format, not a PEFT checkpoint. Round trip and matrix application tests only. Full BF16 training or evaluation has not been performed.'))
    print(len(checks),max(x['relative']for x in checks.values()),dest.stat().st_size)
if __name__=='__main__':main()
