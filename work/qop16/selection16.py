"""Selection is frozen before any test request is sent to the model."""
from fit16 import *
import curriculum16 as curriculum
ORDER=['noop','contrast','inside','late','together']
def plan():
    return freeze(OUT/'validation-plan.json',dict(base=sha(OUT/'plan.json'),fits=sha(OUT/'fits.json'),source=sha(H/'selection16.py'),order=ORDER,
        input='All 32 development positions plus 16 calibration positions drawn from training. The latter never break a tie. Use the frozen ranking. Top candidate is a research object even if worse than unchanged. Include the full decision and quantity test sets in native generation after precommitting. Compute a sign-randomized control by independently reflecting output rows of the learned matrix. Match actual Q8 delta norms per layer within 0.5%.',
        scoring='Chain predictions through native layers at both train calibration and development prompts. Measure observed change in margin, correlation and sign. Native quantized models determine scores. No gradients are fitted to development prompts.'))
def randomize(pick):
    rng=np.random.default_rng(930317)
    target=actual(pick);out={};diff={}
    for i,z in target.items():
        signs=rng.choice([-1.,1.],size=(2048,1)).astype('f')
        w=weight(name(i));rhs=np.linalg.norm(z)
        def match(s):
            delta=z*signs*np.float32(s)
            q=decode(pack(raw(name(i)),delta)).reshape(2048,512)-w
            return float(np.linalg.norm(q)/rhs-1),delta
        lo,hi=.75,1.25;best=2.
        for _ in range(14):
            s=(lo+hi)*.5
            err,d=match(s)
            if abs(err)<best:out[i]=d;best=abs(err)
            if err>0:hi=s
            else:lo=s
        assert best<.005
    export('direction',out)
    for i,v in actual('direction').items():
        z=target[i]
        diff[str(i)]=dict(ratio=float(np.linalg.norm(v)/np.linalg.norm(z)),cos=float(np.sum(v*z)/(np.linalg.norm(v)*np.linalg.norm(z))))
    return diff
def diag(z,y):
    z=np.array(z);y=np.array(y);return dict(n=len(y),pearson=float(np.corrcoef(z,y)[0,1]),signs=int((z*y>0).sum()),
        rmse=float(np.sqrt(np.mean((z-y)**2))),predicted_rms=float(np.sqrt(np.mean(z*z))),actual_rms=float(np.sqrt(np.mean(y*y))))
def detail(root):
    rows=read(OUT/'learning.json');q=lab.load(H/'runs/learning/base')
    ix=list(range(0,80,5))+list(range(80,112));bank=[rows[i]for i in ix];baseline=[q[i]for i in ix]
    fits=read(OUT/'fits.json')
    allscores={}
    for tag in ORDER:
        logs=lab.load(root/tag)
        assert [v['id']for v in logs]==[v['id']for v in bank]
        out=dict(dev=assess(logs[16:],bank[16:]),calibration=assess(logs[:16],bank[:16]))
        shift=np.array([margin(v)-margin(o)for v,o in zip(logs,baseline)])
        if tag=='noop':
            out.update(exact_logits=sum(v==o for v,o in zip(logs,baseline)),native_delta=float(abs(shift).max()))
            assert out['exact_logits']==len(ix)
        else:
            yhat=np.array(fits[tag]['predicted_effect'])[ix]
            out.update(development_agreement=diag(yhat[16:],shift[16:]),train_agreement=diag(yhat[:16],shift[:16]))
        allscores[tag]=out
    return allscores
def rank(scores):
    return sorted(SPEC,key=lambda k:(-scores[k]['dev']['pairs'],-scores[k]['dev']['top'],scores[k]['dev']['loss']))[0]
def run():
    print(plan(),flush=True)
    bank=read(OUT/'learning.json');items=bank[:80:5]+bank[80:]
    baseline=lab.load(H/'runs/learning/base')
    with lab.st.reserve('development')as root:
        for k in ORDER:
            d=lab.invoke(root,k,items,binding=binding(k))
            logs=lab.load(d)
            if k=='noop':assert logs==baseline[:80:5]+baseline[80:]
            print(k,'dev',assess(logs[16:],bank[80:]),flush=True)
    info=detail(root);chosen=rank(info)
    save(OUT/'validation.json',info)
    control=randomize(chosen)
    freeze(OUT/'pick.json',dict(model=chosen,control=control,scores=sha(OUT/'validation.json'),protocol=sha(OUT/'validation-plan.json'),
      chosen_digest=sha(binding(chosen).parent/'expert.q8'),control_digest=sha(binding('direction').parent/'expert.q8')))
    print('Selection:',chosen,control,now())
if __name__=='__main__':run()
