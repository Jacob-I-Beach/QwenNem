"""Mechanistic follow-up on the preselected layer, using the training-only directions.
For these weight interventions, every token sees the change on the shared branch."""
from math16 import *
from fit16 import pack,margin,assess
import lab16 as lab,counter16 as cf,probe16
from scipy.linalg import eigh
from collections import defaultdict
TRACKS={'quantity':('shared','blk.24.ffn_down_shexp.weight'),'decision':('input','blk.24.ffn_up_shexp.weight')}
def unit(v):return v/np.linalg.norm(v)
def vectors(d,kind):
    feature,key=TRACKS[kind]
    rows=read(OUT/'learning.json')
    ix=np.array([i for i,r in enumerate(rows)if i<80 and r['kind']==kind])
    # Reproduce the ridge probe exactly. The regression used paired differences, so the constant subtraction cancels.
    z=d.block[24][ix, :512 if feature=='shared'else 4613].astype('d')
    if feature=='input':z=z[:,2565:4613]
    else:z*=expit(d.block[24][ix,2560].astype('d'))[:,None]
    x=z/np.linalg.norm(z,axis=1,keepdims=True)
    g=x[1::2]-x[::2];km=g@g.T
    v=unit(g.T@np.linalg.solve(km+np.eye(len(g))*np.diag(km).mean(),np.ones(len(g))))
    # Match Frobenius size and training-input output perturbation energy, before quantization.
    # Keep the same output direction in both arms. Null input axis cannot read the original probe direction.
    basis=z-(z@v)[:,None]*v
    _,u=np.linalg.eigh(basis@basis.T)
    target=np.linalg.norm(z@v)
    rng=np.random.default_rng(81182 if kind=='quantity'else 81183)
    null=unit(rng.normal(size=v.shape));null-=v*(null@v)
    # v lies in the training span. Projecting out the original full span avoids
    # an extra arbitrary vector in QR of the rank-deficient residual matrix.
    q=np.linalg.qr(z.T,mode='reduced')[0]
    null=unit(null-q@(q.T@null))
    best=None
    # Among eigen-directions with enough energy choose the one least correlated with the training contrast.
    for j in range(u.shape[1]):
        v0=basis.T@u[:,j]
        if np.linalg.norm(v0)<1e-10:continue
        candidate=unit(v0)
        ratio=target/max(np.linalg.norm(z@candidate),1e-9)
        if ratio>1:continue
        candidate=unit(ratio*candidate+np.sqrt(1-ratio*ratio)*null)
        loss=abs((g@candidate).mean())
        if best is None or loss<best[0]:best=(loss,candidate)
    assert best is not None
    control=best[1]
    assert abs(control@v)<1e-6
    w=weight(key).astype('d');direction=w@v
    return w,z,v,control,direction
def export(tag,key,delta):
    source=raw(key)
    blob=pack(source,delta)
    matrix=decode(blob).reshape(weight(key).shape)
    folder=OUT/'ablation'/tag;folder.mkdir(exist_ok=True,parents=True)
    p=folder/'weights.q8'
    if p.exists():assert p.read_bytes()==blob
    else:p.write_bytes(blob)
    save(folder/'binding.json',dict(format='same-layout-gguf-v1',source=p.name,tensors={key:dict(offset=0,span=len(blob),dims=INDEX[key]['shape_gguf'],ty=8)}))
    return matrix.astype('d')-weight(key).astype('d')
def stages():
    return ['untouched']+[a+'-'+b+'-'+s for a in TRACKS for b in ['trained','orthogonal']for s in ['subtract','add']]
def prepare():
    states=Data(H/'runs/learning/base')
    approved=read(OUT/'counter-results.json')
    jobs={}
    for task in TRACKS:
        assert approved[task]['advance']
        feature,key=TRACKS[task]
        w,z,v,r,direction=vectors(states,task)
        control_energy=np.linalg.norm(z@r)/np.linalg.norm(z@v)
        assert .999<control_energy<1.001
        for role,axis in [('trained',v),('orthogonal',r)]:
            base=np.outer(direction,axis)
            for sign,factor in [('subtract',-1.),('add',1.)]:
                tag=f'{task}-{role}-{sign}'
                change=export(tag,key,factor*base)
                jobs[tag]=dict(key=key,role=role,task=task,
                   trained_axis_alignment=float(v@axis),before_energy_ratio=float(control_energy),
                   weight_size=float(np.linalg.norm(w)),original_sha=digest(raw(key)),norm=float(np.linalg.norm(change)),intended_norm=float(np.linalg.norm(base)),
                   after_energy=float(np.linalg.norm(z@change.T)),intended_energy=float(np.linalg.norm(z@base.T)),
                   remaining_gain=float(((w+change)@v)@direction/(direction@direction)),change_ratio=float(np.linalg.norm(change)/np.linalg.norm(w)),
                   digest=sha(OUT/'ablation'/tag/'weights.q8'))
    return jobs
def lock():
    jobs=prepare()
    return freeze(OUT/'ablation-plan.json',dict(code=sha(H/'layer16.py'),eligibility=sha(OUT/'counter-results.json'),conditions=jobs,order=stages(),input_hash=digest(enc(cf.make())),
        reason='Both predeclared layer-24 ranking probes passed the same-token criterion. Investigate the causal effect of the learned axis in one shared branch. Frozen before any modified block-24 predictions. No changes to installed files. No connection to a daily user profile or the protected reserve.',
        method='For a learned unit axis v and original matrix W, compare W minus (Wv)v^T, W plus (Wv)v^T, and matched additions and subtractions with an orthogonal input axis u and the same output direction Wv. The orthogonal control matches the intended change in Frobenius norm and the observed local RMS on training inputs before quantization. Audit realized scale after Q8. Quantities use block 24 shared down. Decisions use the shared up projection only. Every token is affected. The test does not remove a whole concept or all routes. No optimization on the outcomes.',
        metric='For each task count correctly ranked first-token alternatives, both sides and raw top-token accuracy. Primary measure is the mean paired difference of signed margin changes, add minus subtract for the learned feature compared with that same difference for the control. Positive means the original feature direction is consistent with improving the margin. Report each of two template groups independently, cross-task effects, and whether any correctness threshold changed. These are mechanism probes, not a selection gate or an independent transfer set. Threshold and sign do not justify deployment.'))
def evaluate(packs):
    items=cf.make()
    original=packs['untouched']
    results={}
    for target in TRACKS:
        def score(tag,split):
            ix=[j for j,v in enumerate(items)if v['kind']==split]
            cal=[packs[tag][j]for j in ix]
            delta=[margin(packs[tag][j])-margin(original[j])for j in ix]
            raw=assess(cal,[items[j]for j in ix])
            return dict(stats=raw,changes=delta,mean_delta=statistics.mean(delta))
        report={}
        for split in TRACKS:
            table={tag:score(tag,split)for tag in packs if tag.startswith(target+'-') or tag=='untouched'}
            diffs={}
            for role in ('trained','orthogonal'):
                a,b=[table[target+'-'+role+'-'+sign]['changes']for sign in ('add','subtract')]
                diffs[role]=np.array(a)-np.array(b)
            values=(diffs['trained']-diffs['orthogonal']).reshape(-1,2).mean(1)
            report[split]=dict(table=table,mean=float(values.mean()),median=float(np.median(values)),group1=float(values[:8].mean()),group2=float(values[8:].mean()),
                 positive=int((values>0).sum()),pairs=len(values),values=values.tolist())
        results[target]=report
    return results
if __name__=='__main__':print(lock())
