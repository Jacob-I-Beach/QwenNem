"""Optional CPU verification of the observations, all four fits and all Q8 exports.
Run with numpy and scipy installed, from the complete numerical package."""
from paths16 import *
import math16 as m,gradient16 as grad,fit16 as fit,probe16 as p,counter16 as counter
import negatives16 as neg,layer16 as layer
import tempfile
np=m.np
def override():
    # All references below are extracted, original tensor blocks. No access to installed GGUFs is needed.
    data=H/'math-inputs'
    def readout(key):
        raw=(data/(key+'.bin')).read_bytes()
        assert digest(raw)==read(data/'blocks.json')[key]
        return raw
    m.raw=grad.raw=fit.raw=layer.raw=readout
    m.weight.cache_clear()
def main():
    assert __debug__
    if (H/'math-inputs').exists():override()
    d=m.Data(H/'runs/learning/base');assert len(d.logs)==112
    c=d.checks()
    assert max(c['projections'].values())<1.e-5 and c['mixture']<1.e-6
    active=read(OUT/'learning.json')
    fits=read(OUT/'fits.json')
    original=fit.export
    with tempfile.TemporaryDirectory()as td:
        def redirect(tag,deltas):return original(tag,deltas,Path(td))
        fit.export=redirect
        out=[]
        for key,s in fit.SPEC.items():
            res=fit.fit(d,active[:80],32,key,s)
            near=[]; identical=0
            for i in s['layers']:
                tag=m.name(i)
                classic=fit.actual(key)[i]
                actual=read(Path(td)/key/'binding.json')['tensors'][tag]
                b=(Path(td)/key/'expert.q8').read_bytes()
                current=m.decode(b[actual['offset']:actual['offset']+actual['span']]).reshape(2048,512)-m.weight(tag)
                x,y=classic.astype('d').ravel(),current.astype('d').ravel()
                sim=float((x@y)/(np.linalg.norm(x)*np.linalg.norm(y)))
                assert .985<sim<1.000000001
                identical+=int(digest(b[actual['offset']:actual['offset']+actual['span']])==fits[key]['export']['tensors'][str(i)]['export_sha'])
                near.append(sim)
            out.append((key,round(min(near),9),identical,len(near)))
        print('Re-fitted projection cosine, exact and total matrices',out)
    for i in [35,37,38,39]:
        a,b=grad.back(d,i)
        assert grad.tangent(d,i,a,b,25)['relative']<.001
    assert neg.run()==read(OUT/'axis-checks.json')
    # Inspect each redistributed rank-one ablation against its source and measured probe axis.
    ab=read(OUT/'ablation-plan.json')['conditions']
    for task,(feature,key)in layer.TRACKS.items():
        w,z,v,r,yd=layer.vectors(d,task)
        for role,axis in [('trained',v),('orthogonal',r)]:
            for suffix,s in [('subtract',-1),('add',1)]:
                tag=task+'-'+role+'-'+suffix
                b=(OUT/'ablation'/tag/'weights.q8').read_bytes()
                assert digest(b)==ab[tag]['digest']
                x=m.decode(b).reshape(w.shape)-w
                proposed=s*np.outer(yd,axis)
                assert np.vdot(x,proposed)/(np.linalg.norm(x)*np.linalg.norm(proposed))>.85
    scores=read(OUT/'ablation-results.json')
    a=layer.evaluate(scores['logits'])
    for t,results in a.items():
        for split,val in results.items():
            assert abs(val['mean']-scores['scores'][t][split]['mean'])<1e-10
    print('Numerical checks passed. All live model effects refer to the recorded GPU trials.')
if __name__=='__main__':main()
