"""Local low-rank updates against the installed shared-expert tensor. No general gradient through the model."""
from paths19 import *
import lessons19 as curriculum
sys.path.insert(0,str(H.parent/'qop16'))
import math16 as data,gradient16 as grad,fit16 as base,lab16 as tap
import copy,numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from scipy.linalg import svd
A=H/'capture'
N=64
TAGS=['original','noop','truth','opening','both','random']
def binding(tag):
    return None if tag=='original'else OUT/'variants'/tag/'binding.json'
def native(tag):
    p=binding(tag);w=data.weight(data.name(39));z=read(p);b=(p.parent/z['source']).read_bytes()
    assert len(z['tensors'])==1 and z['tensors'][data.name(39)]['offset']==0
    return data.decode(b).reshape(w.shape)-w
def loss(m):return float(np.logaddexp(0,-m).mean())
def score(rows):
    y=np.array([grad.margin(x)for x in rows])
    assert len(rows)%2==0
    answered=[x['best']in x['labels']for x in rows]
    exact=[x['best']==x['labels'][0]for x in rows]
    return dict(n=len(rows),ranked=int(sum(y>0)),pairs=int(np.sum((y>0).reshape(-1,2).all(axis=1))),opening=sum(answered),top=sum(exact),
        gap=float(y.mean()),loss=loss(y),margins=y.tolist())
def components(ds):
    # The non-answer logit is selected once using the unmodified checkpoint.
    p=copy.copy(ds);q=copy.copy(ds);p.logs=[];q.logs=[]
    for x in ds.logs:
        scores=dict(zip(x['ids'],x['scores']))
        y,n=x['labels'];third=max([a for a in x['ids'] if a not in (y,n)],key=lambda i:scores[i])
        p.logs.append(dict(x,labels=[y,third]));q.logs.append(dict(x,labels=[n,third]))
    a,b=grad.back(ds,39)
    m=np.array([grad.margin(x)for x in ds.logs],dtype='d')
    o=(grad.back(p,39)[0]+grad.back(q,39)[0])/2
    v=np.array([.5*(grad.margin(u)+grad.margin(t))for u,t in zip(p.logs,q.logs)])
    return b.astype('d'),dict(truth=(a.astype('d'),m),opening=(o.astype('d'),v))
def fit(a,x,m,paired,cap):
    assert a.shape==(64,2048)and x.shape==(64,512)
    # Dual ridge-logistic fit. The only free image of an update on the calibration states
    # is a linear combination of measured rank-one feature gradients.
    km=(a@a.T)*(x@x.T)
    scale=64/max(float(np.median(np.diag(km))),1e-8)
    km*=scale
    eig,basis=np.linalg.eigh(km);root=np.sqrt(eig.clip(min=1.e-10))
    P=basis*root[None,:]
    def fun(u):
        shift=P@u;z=m+shift
        df=shift[::2]-shift[1::2]
        energy=np.logaddexp(0,-z).sum()+.5*(u@u)+.03*(shift@shift)+.5*paired*(df@df)
        der=-expit(-z)+.06*shift
        der[::2]+=paired*df;der[1::2]-=paired*df
        return energy,P.T@der+u
    res=minimize(fun,np.zeros(N),jac=True,method='L-BFGS-B',options={'maxiter':700,'ftol':1e-10})
    assert res.success and np.isfinite(res.x).all(),res.message
    coef=(basis@(res.x/root))*scale
    left,r=np.linalg.qr(a.T,mode='reduced');right,c=np.linalg.qr(x.T,mode='reduced')
    u,d,t=svd((r*coef[None,:])@c.T,full_matrices=False)
    B=left@(u[:,:8]*d[None,:8]);C=t[:8,:]@right.T
    B*=min(1,cap/max(float(np.linalg.norm(B@C)),1.e-10))
    return B.astype('f'),C.astype('f'),int(res.nit)
def train():
    ds=data.Data(A/'train'/'base');bank=read(OUT/'development.json')['train']
    assert len(bank)==N and [x['id']for x in bank]==[x['id']for x in ds.logs]
    chk=ds.checks()
    assert max(chk['projections'].values())<1.e-5 and chk['mixture']<1.e-5 and chk['norm']<1.e-5
    validate=[grad.tangent(ds,39,*grad.back(ds,39),i)for i in (2,31,56)]
    assert max(t['relative']for t in validate)<.001
    x,parts=components(ds)
    orig=data.weight(data.name(39));norm=float(np.linalg.norm(orig))
    learned={};iters={}
    for k,(a,m) in parts.items():
        left,right,it=fit(a,x,m,.10 if k=='truth'else 0,.025*norm)
        learned[k]=(left,right);iters[k]=it
    learned['both']=(np.hstack([learned[k][0]for k in parts]),np.vstack([learned[k][1]for k in parts]))
    side,core=learned['both']
    sign=np.random.default_rng(9299).choice([-1.,1.],size=(2048,1)).astype('f')
    learned['random']=(side*sign,core)
    learned['noop']=(np.zeros((2048,1),dtype='f'),np.zeros((1,512),dtype='f'))
    table={}
    for k in ('noop','truth','opening','both','random'):
        l,r=learned[k];delta=l@r
        man=base.export(k,{39:delta},root=OUT/'variants')
        if k!='noop':np.savez(man.parent/'factors.npz',left=l,right=r)
        z=native(k).astype('d')
        if k=='noop':assert not np.any(z)
        row=dict(rank_ceiling=0 if k=='noop'else len(r),export=read(man.parent/'measurements.json'),predicted={})
        for kind,(a,m) in parts.items():
            shift=np.sum(a*(x@z.T),axis=1)
            row['predicted'][kind]=dict(before=loss(m),after=loss(m+shift),wins_before=int(sum(m>0)),wins_after=int(sum(m+shift>0)))
        table[k]=row
    aa,bb=native('both'),native('random')
    s,t=native('truth'),native('opening')
    cos=lambda p,q:float((p*q).sum()/(np.linalg.norm(p)*np.linalg.norm(q)))
    info=dict(fits=table,iterations=iters,training=score(ds.logs),checks=chk,derivatives=validate,cos_objectives=cos(s,t),cos_control=cos(aa,bb),
         norm_ratio_control=float(np.linalg.norm(bb)/np.linalg.norm(aa)),combined_rounding_cross=float(np.linalg.norm(aa-s-t)/np.linalg.norm(aa)),
         layer='blk.39.ffn_down_shexp.weight',weight_norm=norm,coefficient_budget=2*(512+2048)*8)
    assert abs(info['cos_control'])<.25 and .95<info['norm_ratio_control']<1.05
    save(OUT/'fits.json',info)
    return info
def plan():
    assert curriculum.plan()==sha(OUT/'weights-plan.json')
    return freeze(OUT/'fit-plan.json',dict(impl=sha(H/'learn19.py'),prior={k:sha(H.parent/'qop16'/k)for k in ['lab16.py','math16.py','gradient16.py','fit16.py']},
      inputs=sha(OUT/'development.json'),reader=sha(tap.EXE),compiled_before=sha(OUT/'paired.patch'),
      model='Use the prior calibrated single-position Q8 reader on fixed placement (MTP0, KV Q8). Use each fit prompt once and no development or transfer features to optimize. The readout gradient approximates the effect on a last-position logit. Re-evaluate every inference after exporting to the original layout. Each objective has at most 20480 low-rank coefficients, rank 8, pre-rounding norm cap 2.5% of the layer. No router training.',
      objective='Logistic loss on correct minus wrong word with a paired equal-shift penalty of .10, or the average logit of the allowed first words minus the leading unrelated token, no paired penalty. Use same local damping. Rank-truncate each continuous direction. Add before requantization. Random control reflects independent output rows in the combined edit. Reconstructed margins are proposals only. Actual native predictions control the decision.',
      limits='All variants are frozen before development scoring. Score the two-choice ranking, opening token and requested entire answer separately under the original checkpoint, no-op and four candidate arms. No external service or trial release.'))
def collect():
    tap.st.ROOT_BENCH=A
    print('Weights',plan(),flush=True)
    rows=read(OUT/'development.json')
    with tap.st.reserve('train')as root:
        tap.invoke(root,'base',rows['train'],features=True)
        new=train()
        print('Fits',new['training']['ranked'],'of 64',new['cos_objectives'],flush=True)
        ds={}
        for k in TAGS:
            y=tap.invoke(root,k,rows['development'],features=False,binding=binding(k))
            vals=tap.load(y);ds[k]=dict(score=score(vals),outputs=vals,receipt=read(y/'receipt.json'))
            assert [x['id']for x in vals]==[x['id']for x in rows['development']]
            print('Development',k,ds[k]['score']['ranked'],ds[k]['score']['top'],flush=True)
        assert ds['original']['outputs']==ds['noop']['outputs']
        save(OUT/'development-scores.json',ds)
        save(OUT/'train-capture.json',dict(scores=tap.load(root/'base'),receipt=read(root/'base/receipt.json')))
if __name__=='__main__':
    if '--live'in sys.argv:collect()
    else:print(plan())
