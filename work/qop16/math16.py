"""CPU math for Qwen4 shared-expert proposals. Exact int8 blocks; smooth derivatives only."""
from paths16 import *
os.environ.update(OPENBLAS_NUM_THREADS='3',OMP_NUM_THREADS='3',MKL_NUM_THREADS='3')
import numpy as np, functools
from scipy.special import expit
INDEX={a['name']:a for a in read(O/'Qwen4-divergence-study/tensor-atlas.json')['rows']}
def name(i):return f'blk.{i}.ffn_down_shexp.weight'
@functools.lru_cache(None)
def raw(k):
    row=INDEX[k];assert row['shard']==1 and row['ggml_type'] in [0,8]
    m=next((APP/'models').glob('*00001-of-00002.gguf'))
    with m.open('rb')as f:f.seek(row['byte_offset_in_shard']);data=f.read(row['byte_span_including_padding'])
    assert len(data)==row['elements']*(4 if row['ggml_type']==0 else 34/32)
    return data
def decode(blob):
    d=np.frombuffer(blob,'u1').reshape(-1,34)
    return d[:,:2].copy().view('<f2').astype('f')*d[:,2:].view('i1').astype('f')
@functools.lru_cache(None)
def weight(k):
    x=INDEX[k]
    return (decode(raw(k))if x['ggml_type']==8 else np.frombuffer(raw(k),'<f4')).reshape(x['shape_gguf'][::-1])
class Data:
    def __init__(self,p):
        self.logs=[json.loads(s)for s in(p/'logits.jsonl').read_bytes().splitlines()]
        meta=read(p/'complete.json')
        self.head={int(r['id']):r['v']for r in np.fromfile(p/'head.bin',dtype=[('id','<u4'),('v','<f4',2048)])}
        z=np.memmap(p/'states.f32',mode='r',dtype='<f4').reshape(len(self.logs),-1)
        assert z.shape[1]==meta['width']==26880+8*4869
        self.block={i:z[:,j*4869:(j+1)*4869]for j,i in enumerate(BLOCKS)}
        self.x=z[:,-26880:-18688].reshape(-1,4,2048)
        self.xn=z[:,-18688:-10496].reshape(-1,4,2048)
        self.lo=z[:,-10496:-10240]
        self.hg=z[:,-10240:-2048].reshape(-1,4,2048)
        self.h=z[:,-2048:]
        self.weight=weight('output_hc_norm.weight').reshape(4,2048)
        self.down=weight('output_hc_down.weight')
        self.up=weight('output_hc_up.weight')
    def checks(self):
        rms=(np.mean(self.x**2,axis=2,keepdims=True)+1.e-6)**.5
        norm=self.x/rms*self.weight
        lo=self.xn.reshape(-1,8192)@self.down.T*.25
        error=lambda a,b:float(np.linalg.norm(a-b)/max(np.linalg.norm(b),1.e-8))
        return dict(rows=len(self.h),norm=error(norm,self.xn),lo=error(lo*expit(lo),self.lo),gate=error(self.lo@self.up.T,self.hg.reshape(-1,8192)),
          mixture=error((self.xn*expit(self.hg)).mean(1),self.h),
          projections={str(i):error(box[:,:512]@weight(name(i)).T,box[:,512:2560])for i,box in self.block.items()},
          shared_gates={str(i):float(np.mean(expit(box[:,2560])))for i,box in self.block.items()})
if __name__=='__main__':print(Data(H/'runs'/sys.argv[1]/'instrumented').checks())
