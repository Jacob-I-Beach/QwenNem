"""Paired clean-state interchange. Token prompts see their own history. The donor is an experimenter-only control."""
from paths17 import *
import lab17 as lab,pilot17 as pl,cases17 as cases,axes17 as ax
import numpy as np
GROUPS={'prior':cases.familiar,'new':cases.new,'lag':cases.token_position,'format':cases.prompt_follow}
def shared(b):
    coded=np.frombuffer(b,dtype='i1',count=512,offset=16389*4).astype('d')
    scale=np.frombuffer(b,dtype='<f4',count=16,offset=16389*4+512)
    return (coded.reshape(16,32)*scale[:,None]).ravel()
def readpart(b,off,width):return np.frombuffer(b,dtype='<f4',count=width,offset=off*4).astype('d')
def inject(b,off,shift):
    v=readpart(b,off,len(shift))
    y=(v+shift).astype('<f4')
    assert np.isfinite(y).all()
    return b[:off*4]+y.tobytes()+b[(off+len(shift))*4:]
def noise(shift,seed):
    rng=np.random.default_rng(seed);rand=rng.standard_normal(shift.shape)
    norm=np.linalg.norm(shift)
    if norm<1e-15:return shift*0
    v=shift/norm
    return norm*ax.unit(rand-v*(rand@v))
def patches(buf,items):
    ids={v['id']:n for n,v in enumerate(items)}
    dirs=np.load(OUT/'directions.npz')
    def perturb(row):
        i=ids[row['id']];task=row['kind']
        assert items[i^1]['pair']==row['pair']and items[i^1]['labels']==row['labels'][::-1]
        for layer in pl.DEPTH:
            yield 6,layer,'all'+str(layer),pl.frame(buf,i^1,layer)
        for layer in (16,23,24,25,32):
            other=pl.frame(buf,i^1,layer)
            for op,label in [(2,'mixer'),(3,'input'),(4,'shared'),(5,'ffn')]:
                yield op,layer,label+str(layer),other
        own=pl.frame(buf,i,24);other=pl.frame(buf,i^1,24)
        yield 6,24,'sham-state',own
        yield 3,24,'sham-input',own
        yield 4,24,'sham-shared',own
        # Swap just the paired coordinate. h is the current FFN input. The shared operation acts
        # on the down-projection output by W v times the difference in its input coordinate.
        for name,off,op in [('input',2048,3),('shared',4096,7)]:
            if name=='input':
                x=readpart(own,off,2048);y=readpart(other,off,2048)
                v=dirs[task+'_h'];u=v
            else:
                x=shared(own);y=shared(other)
                v=dirs[task+'_b'];u=dirs[task+'_y']
            shift=((y-x)@v)*u
            yield op,24,name+'-axis',inject(own,off,shift)
            yield op,24,name+'-reverse',inject(own,off,-shift)
            yield op,24,name+'-control',inject(own,off,noise(shift,int(digest((row['pair']+name).encode())[:8],16)))
    return perturb
def plan():
    return freeze(OUT/'activation-plan.json',dict(source={f:sha(H/f)for f in ['activation17.py','lab17.py','pilot17.py','cases17.py','run17.rs','points17.rs','axes17.py']},
      engine=sha(lab.EXE),axes=sha(OUT/'directions.npz'),dataset={k:dict(n=len(fn()),hash=digest(enc(fn())))for k,fn in GROUPS.items()},
      design='Interchange a single token from the counterfactual twin at twelve block boundaries and four components at five depths. Natural matter is held in the recipient token history. Both partners contribute and task labels are reversed. Native greedy scores of both labels, four leading IDs, full-vocabulary fingerprint. Fixed 1600 MiB placement with speculation off. Last original prompt token, one token earlier and a shared forced prefix of two asterisks tracked separately. The latter is a formatting control, not a generated response.',
      control='On every original prompt require equal paired input length, suffix identity, no drift between graph and observer, exact repeat after state restoration, exact no-op writes and full donor equivalence at block 39 on the last token. A lagged intervention leaves later computation and therefore has no final-donor equality requirement.',
      primary='On the 48 new prompts report the reduction of the recipient correct-over-foil margin after full state at 24 vs 16, 23, 25 and 32. Pool both directions per pair. Report sign and relative fraction of final-state movement, changes from correct preference to donor and opposite flips. No selection of a best layer by the new scores. Test whether 24 looks uniquely decisive by requiring a larger adjacent increase from 23 than either other immediate step 22→23 or 24→25 and consistent movement in both tasks. Treat the sweep as exploratory.',
      specific='Compare amount projection along the existing block-24 training direction at the shared down input and decision projection along the measured FFN input direction, vs equal-size orthogonal perturbations and reverse signs. Also measure the whole shared output and whole combined FFN and mixer branch transfers. Compare the signed mean effect with both controls at the paired level, with individual decisions and directions reported. A label probe or transfer of a donor answer does not imply a way to improve a single real prompt.',
      integrity='This is on the original weights. Previously exposed 64 questions are diagnostics only. The new 24 pairs are four new templates. The 12-pair timing and format subset is the first, third and fifth pair per template. The donor method is never used at deployment. No production edits or claims of generality.'))
def verify(rows,measures):
    assert len(rows)==len(measures)
    for i,r in enumerate(rows):
        y=pl.scores(r);z=pl.scores(measures[i]);q=pl.scores(rows[i^1])['base']
        assert r['suffix']==rows[i^1]['suffix'] and r['tokens']==rows[i^1]['tokens']
        assert y['base']==y['observe']==y['restore']==z['base']==z['restore']
        assert all(z['base']==z[n]for n in ['sham-state','sham-input','sham-shared'])
        if len(r['suffix'])==1:assert z['all39']['hash']==q['hash']
def run(sequence):
    assert plan()==sha(OUT/'activation-plan.json')
    with lab.st.reserve('activations')as root:
        for group in sequence:
            items=GROUPS[group]()
            path=root/group
            if (OUT/(group+'-activation.json')).exists():continue
            original=lab.experiment(root,group,items)
            data=pl.full(path)
            altered=lab.experiment(root,group+'-edit',items,patches(data,items))
            verify(original,altered)
            save(OUT/(group+'-activation.json'),dict(items=items,baseline=original,interventions=altered,capture=read(path/'receipt.json'),edit=read(root/(group+'-edit')/'receipt.json')))
            print('All controls matched',group,flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:run(['prior','new','lag','format'])
    else:print(plan())
