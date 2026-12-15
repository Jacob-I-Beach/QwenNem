"""A linearization of the local margin through frozen stream reads.
Native inference is the arbiter of the approximations, including Q8 rounding."""
from math16 import *
from scipy.optimize import minimize
from scipy.stats import spearmanr
LATE=[35,37,38,39]
def margin(r):
    a,b=r['labels'][:2];v={k:z for k,z in zip(r['ids'],r['scores'])}
    return v[a]-v[b]
def hvp(d):
    # Reverse derivative of the local differentiable reconstruction of the final stream read.
    # Matrices are dequantized. Native forward values are retained for the sigmoid gate.
    head=np.stack([d.head[v['labels'][0]]-d.head[v['labels'][1]]for v in d.logs])
    gate=expit(d.hg)
    direct=head[:,None,:]*gate*.25
    a=(head[:,None,:]*.25*d.xn*gate*(1-gate)).reshape(-1,8192)
    about=d.xn.reshape(-1,8192)@d.down.T*.25
    silu=expit(about)
    grad=((a@d.up)*(silu*(1+about*(1-silu)))*.25@d.down).reshape(-1,4,2048)+direct
    rms=(np.mean(d.x**2,axis=2,keepdims=True)+1.e-6)**.5
    t=d.x/rms;g=grad*d.weight
    return (g-t*np.mean(g*t,axis=2,keepdims=True))/rms
def back(d,layer):
    box=d.block[layer];sig=expit(box[:,2560:2561]);injection=2*expit(box[:,2561:2565]/4)
    a=(hvp(d)*injection[:,:,None]).sum(1)*sig
    b=box[:,:512]
    return a,b
def tangent(d,layer,a,b,idx):
    # Centered exact difference check on our smooth, value-anchored local surrogate, in float64.
    x=d.x[idx].astype('d');box=d.block[layer][idx].astype('d')
    r=d.logs[idx]
    head=(d.head[r['labels'][0]]-d.head[r['labels'][1]]).astype('d')
    z=a[idx].astype('d');z/=np.linalg.norm(z)
    offset=(z[None,:]*expit(box[2560])*2*expit(box[2561:2565,None]/4))
    base_xn=x/np.sqrt(np.mean(x*x,axis=1,keepdims=True)+1.e-6)*d.weight
    pre=d.down.astype('d')@d.xn[idx].ravel().astype('d')*.25
    def smooth(eps):
        u=x+offset*eps
        xn=u/np.sqrt(np.mean(u*u,axis=1,keepdims=True)+1.e-6)*d.weight
        lo=pre+d.down.astype('d')@(xn-base_xn).ravel()*.25
        y=d.hg[idx].astype('d')+(d.up.astype('d')@(lo*expit(lo)-pre*expit(pre))).reshape(4,-1)
        return ((xn*expit(y)).mean(axis=0)@head)
    eps=max(1e-5,np.linalg.norm(x)*1.e-6)
    actual=(smooth(eps)-smooth(-eps))/(2*eps);estimate=float(a[idx]@z)
    return dict(pos=idx,analytic=estimate,numerical=actual,relative=float(abs(actual-estimate)/max(abs(estimate),1e-9)))
def assess(logs,rows):
    assert [x['id']for x in rows]==[p['id']for p in logs]
    m=np.array([margin(v)for v in logs])
    # keep side-to-side differences and ties separately
    groups={}
    for item,s in zip(rows,m):groups.setdefault(item['pair'],[]).append(float(s))
    successes=np.array([r['best']==r['labels'][0]for r in logs])
    return dict(n=len(m),ranked=int((m>0).sum()),ties=int((m==0).sum()),top=int(successes.sum()),pairs=sum(all(q>0 for q in a)for a in groups.values()),
       loss=float(np.logaddexp(-m,0).mean()),mean_margin=float(m.mean()),median_margin=float(np.median(m)),
       by_type={t:dict(ranked=sum(int(z>0)for z,k in zip(m,rows)if k['kind']==t),
        top=sum(int(z)for z,k in zip(successes,rows)if k['kind']==t))for t in sorted({v['kind']for v in rows})})
if __name__=='__main__':
    ds=Data(H/'runs/learning/base')
    bank=read(OUT/'learning.json')
    for sl in [slice(80),slice(80,None)]:print(assess(ds.logs[sl],bank[sl]))
    for layer in LATE:
        a,b=back(ds,layer);norms=np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)
        print(layer,'g norms',np.percentile(norms,[5,50,95]),'w',np.linalg.norm(weight(name(layer))),'check',tangent(ds,layer,a,b,2))
    print(now())
