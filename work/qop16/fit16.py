"""Low-rank learning on the paired logit difference, with and without paired centering."""
from gradient16 import *
import lab16 as lab
from scipy.linalg import svd
SPEC={
    'late':dict(layers=[39],rank=8,budget=.036,project=0,paired=0.),
    'contrast':dict(layers=[39],rank=8,budget=.036,project=3,paired=.12),
    'inside':dict(layers=[35,37,38],rank=4,budget=.046,project=3,paired=.12),
    'together':dict(layers=[35,37,38,39],rank=4,budget=.028,project=3,paired=.12)}
def schedule():
    return freeze(OUT/'fits-plan.json',dict(parent=sha(OUT/'plan.json'),files={p:sha(H/p)for p in ['math16.py','gradient16.py','fit16.py']},
      models=SPEC,method='Learn low-rank shared-expert down projections using native observed state and the first-token margin between correct and incorrect alternatives. Fit and SVD use only training rows. Remove the three strongest common directions of paired means in contrast treatments. Penalize moving both prompts toward one option. Compare one late projection and several earlier ones. Use native updates at original Q8 block precision. Treat these as combinations of interventions. They do not separately identify the contribution of each regularizer.',
      ranking='Rank development results by both partners correctly ranked, then top-1 token hits, then smaller mean pair logistic loss. Report every candidate. Rank applied among learned candidates. Keep no-op base as comparator. Commit that pick before transfer. Generate direction controls by random row reflection with the native norm matched after quantization. Fit only the first 80 observations. Synthetic decision templates and their reversals are grouped. Extra controls require no transfer data.'))
def pack(source,delta):
    # Compare reusing a stored scale to recomputing the block scale, retaining the better reconstruction.
    original=np.frombuffer(source,'u1').reshape(-1,34)
    scale=original[:,:2].copy().view('<f2').astype('f')
    ref=decode(source)
    target=ref+delta.reshape(-1,32).astype('f')
    if not np.any(delta):return source
    fixed=np.clip(np.rint(target/np.where(scale==0,1,scale)),-128,127)
    alt=(np.max(abs(target),axis=1,keepdims=True)/127).astype('<f2').astype('f')
    rebuilt=np.clip(np.rint(target/np.where(alt==0,1,alt)),-127,127)
    use=np.sum((fixed*scale-target)**2,axis=1,keepdims=True)>np.sum((rebuilt*alt-target)**2,axis=1,keepdims=True)
    sc=np.where(use,alt,scale);codes=np.where(use,rebuilt,fixed).astype('i1')
    result=original.copy();result[:,:2]=sc.astype('<f2').view('u1').reshape(-1,2);result[:,2:]=codes.view('u1')
    return result.tobytes()
def export(tag,deltas,root=None):
    root=root or OUT/'candidates'
    folder=root/tag;folder.mkdir(exist_ok=True,parents=True)
    blob=bytearray();tensors={};info={}
    for i,delta in sorted(deltas.items()):
        key=name(i);w=weight(key);data=raw(key)
        assert i in LATE and w.shape==delta.shape==(2048,512) and INDEX[key]['ggml_type']==8 and not INDEX[key]['differs_from_stock']
        assert np.isfinite(delta).all()
        b=pack(data,delta)
        actual=decode(b).reshape(w.shape)-w
        norm=float(np.linalg.norm(actual))
        tensors[key]=dict(offset=len(blob),span=len(b),dims=[512,2048],ty=8)
        assert len(blob)%32==0 and len(data)==len(b)==1114112
        info[str(i)]=dict(base_sha=digest(data),export_sha=digest(b),norm=norm,
            weight_norm=float(np.linalg.norm(w)),ratio=norm/float(np.linalg.norm(w)),
            changed_bytes=int(np.count_nonzero(np.frombuffer(data,'u1')!=np.frombuffer(b,'u1'))),
            rounding_fraction=float(np.linalg.norm(actual-delta)/max(np.linalg.norm(delta),1e-12)))
        blob.extend(b)
    p=folder/'expert.q8'
    if p.is_file():assert p.read_bytes()==blob
    else:p.write_bytes(blob)
    manifest=folder/'binding.json'
    save(manifest,dict(format='same-layout-gguf-v1',source=p.name,tensors=tensors))
    save(folder/'measurements.json',dict(tensors=info,digest=sha(p),manifest=sha(manifest)))
    return manifest
def binding(tag):return OUT/'candidates'/tag/'binding.json'
def actual(tag):
    p=binding(tag);obj=read(p);blob=(p.parent/obj['source']).read_bytes()
    return {int(k.split('.')[1]):decode(blob[t['offset']:t['offset']+t['span']]).reshape(2048,512)-weight(k)for k,t in obj['tensors'].items()}
def loss(m):return float(np.logaddexp(0,-m).mean())
def fit(ds,training,ncal,model,spec):
    n=len(training);assert n==80 and ncal==32
    values=np.array([margin(v)for v in ds.logs[:n]])
    dv={};km=np.zeros((n,n));stored={}
    for i in spec['layers']:
        a,b=back(ds,i);a=a[:n].astype('d');b=b[:n].astype('d')
        if spec['project']:
            pair_centers=(b[::2]+b[1::2])*.5
            axes=svd(pair_centers,full_matrices=False)[2][:spec['project']]
            b=b-(b@axes.T)@axes
        edge=spec['budget']*float(np.linalg.norm(weight(name(i))))
        g=(a@a.T)*(b@b.T)
        # Balance the predictors so that a strongly coupled last layer cannot absorb the entire fit.
        factor=min(edge**2,64.0/max(np.median(np.diag(g)),1.e-8))
        dv[i]=a,b,factor,edge
        km+=factor*g
    vals,vecs=np.linalg.eigh(km)
    X=vecs*np.sqrt(np.maximum(0.,vals))[None,:]
    def obj(z):
        shift=X@z;score=values+shift
        # Pre-update errors get weight without encouraging already easy answers to run away.
        diff=shift[::2]-shift[1::2]
        penalty=spec['paired']
        objective=np.logaddexp(0,-score).sum()+.5*penalty*(diff@diff)+.03*(shift@shift)+.5*z@z
        d=-expit(-score)+.06*shift;d[::2]+=penalty*diff;d[1::2]-=penalty*diff
        return objective,X.T@d+z
    solution=minimize(obj,np.zeros(n),jac=True,method='L-BFGS-B',options={'maxiter':600,'ftol':1.e-11})
    assert solution.success,solution.message
    coeff=vecs@(solution.x/np.sqrt(np.maximum(vals,1.e-10)))
    deltas={};r=spec['rank']
    for i,(a,b,factor,edge) in dv.items():
        # Thin factorization of the learned full update, truncated to the chosen rank.
        left,Q=np.linalg.qr(a.T,mode='reduced');right,R=np.linalg.qr(b.T,mode='reduced')
        u,sv,v=svd((Q*coeff[None,:])@R.T*factor,full_matrices=False)
        A=(v[:r]@right.T).astype('f')
        B=(left@u[:,:r]*sv[None,:r]).astype('f')
        B*=min(1,edge/max(np.linalg.norm(B@A),1e-10))
        deltas[i]=B@A;stored[f'left{i}']=B;stored[f'right{i}']=A
    out=export(model,deltas)
    np.savez(out.parent/'factors.npz',**stored)
    shifts=np.zeros(len(ds.logs))
    for i,w in actual(model).items():
        a,b=back(ds,i)
        shifts+=np.sum(a*(b@w.T),axis=1)
    return dict(training_rows=n,iterations=int(solution.nit),coefficients=sum(v.size for v in stored.values()),loss_before=loss(values),
       predicted_train_loss=loss(values+shifts[:n]),train_ranked=int((values+shifts[:n]>0).sum()),predicted_effect=shifts.tolist(),
       factors_sha=sha(out.parent/'factors.npz'),dimensions=spec,export=read(out.parent/'measurements.json'))
def main():
    print(schedule())
    p=H/'runs/learning/base'
    ds=Data(p);bank=read(OUT/'learning.json')
    assert [r['split']for r in bank]==['train']*80+['dev']*32
    assert [r['id']for r in bank]==[r['id']for r in ds.logs]
    train=bank[:80]
    for i in range(0,80,2):assert train[i]['pair']==train[i+1]['pair']and train[i]['labels']==train[i+1]['labels'][::-1]
    base=export('noop',{i:np.zeros_like(weight(name(i)))for i in LATE})
    assert all(not v['changed_bytes']for v in read(base.parent/'measurements.json')['tensors'].values())
    controls={str(i):[tangent(ds,i,*back(ds,i),ix)for ix in (3,25,76)]for i in LATE}
    assert max(v['relative']for vv in controls.values()for v in vv)<.001
    save(OUT/'derivatives.json',controls)
    models={}
    for key,s in SPEC.items():
        models[key]=fit(ds,train,32,key,s)
        q=models[key];print(key,q['iterations'],q['coefficients'],round(q['predicted_train_loss'],5),q['train_ranked'],[(k,round(v['ratio'],4),round(v['rounding_fraction'],3))for k,v in q['export']['tensors'].items()],flush=True)
    save(OUT/'fits.json',models)
if __name__=='__main__':main()
