"""The previous training-only directions. No outcome from this study enters estimation."""
from paths17 import *
os.environ.update(OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2',OMP_NUM_THREADS='2')
import numpy as np
def unit(x):return x/np.linalg.norm(x)
def fit():
    from math16 import Data,weight
    d=Data(LAST/'runs/learning/base')
    bank=read(PRIOR/'learning.json')
    assert digest(enc(bank[:80]))==read(PRIOR/'plan.json')['splits']['train']['sha']
    params={};checks={}
    for task in ('quantity','decision'):
        subset=[i for i,t in enumerate(bank[:80])if t['kind']==task]
        assert all(bank[x]['pair']==bank[y]['pair']and bank[x]['side']==0 and bank[y]['side']==1 for x,y in zip(subset[::2],subset[1::2]))
        for feature,s in [('h',slice(2565,4613)),('b',slice(0,512))]:
            x=np.asarray(d.block[24][subset,s],dtype='d')
            x/=np.linalg.norm(x,axis=1,keepdims=True)
            z=x[1::2]-x[::2];km=z@z.T
            v=unit(z.T@np.linalg.solve(km+np.eye(len(km))*np.diag(km).mean(),np.ones(len(km))))
            key=task+'_'+feature
            checks[key]=dict(ranked=int(np.count_nonzero(z@v>0)),train=len(z))
            params[key]=v
            if feature=='b':params[task+'_y']=weight('blk.24.ffn_down_shexp.weight').astype('d')@v
    np.savez(OUT/'directions.npz',**params)
    save(OUT/'directions.json',dict(source=sha(PRIOR/'plan.json'),training=sha(PRIOR/'learning.json'),capture=sha(LAST/'runs/learning/base/states.f32'),fit=sha(H/'axes17.py'),directions=sha(OUT/'directions.npz'),checks=checks))
    print(checks)
if __name__=='__main__':fit()
