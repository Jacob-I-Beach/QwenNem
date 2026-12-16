"""Decompose replay error from rounding and full-model recomputation on 40 development positions."""
from base26 import *
import fit26 as learner
from fit26 import torch,T,m,np
def measure(q):
    table=dict(zip(q['ids'],q['scores']))
    return table[q['labels'][0]]-max(v for k,v in table.items()if k!=q['labels'][0])
def study():
    torch.set_num_threads(2)
    s=learner.Replay('dev')
    path=H/'variants/r2';obs=read(OUT/'development.json')
    factors=np.load(H/'factors.npz',allow_pickle=False)
    exact=[];fp=[];pert={}
    with (path/'weights.q8').open('rb')as f:
        for name,z in zip(targets(),s.features):
            lo=T(factors[name+'_0']);right=T(factors[name+'_1'])
            fp.append((z@right.T)@lo.T)
            x=read(path/'binding.json')['tensors'][name]
            f.seek(x['offset']);b=f.read(x['span'])
            assert digest(b)==read(OUT/'exports/r2.json')['tensors'][name]['export']
            w=m.weight(name);dd=m.decode(b).reshape(w.shape)-w
            exact.append(z@T(dd).T)
    def reduced(x):
        dx=torch.bmm(s.gates,torch.stack(x,dim=1))
        shift=torch.bmm(s.proj,(s.hidden(s.x+dx)-s.reference).unsqueeze(-1)).squeeze(-1)
        v=s.orig+shift
        return (s.sign*(v[:,0]-v[:,1:].max(dim=1).values)).numpy().astype(float)
    base=reduced([z*0 for z in exact]);a=reduced(fp);b=reduced(exact)
    for group,term in [('A','.attn_output.'),('R','.ssm_out.'),('F','.ffn_down_shexp.')]:
        pert[group]=reduced([z if term in k else z*0 for k,z in zip(targets(),exact)])-base
    def native(t):return np.array([x['margin']for x in obs[t]['score']['trial']])
    assert max(abs(base-native('noop')))<.0001
    c=native('r2');names=[q['id']for q in s.tasks]
    def summary(x,y):
        return dict(correlation=float(np.corrcoef(x,y)[0,1]),direction_agreement=int(np.sum((x*y)>0)),rmse=float(np.sqrt(np.mean((x-y)**2))),median_absolute_error=float(np.median(abs(x-y))))
    table=[]
    for i,v in enumerate(names):
        table.append(dict(id=v,base=base[i],continuous=a[i],rounded=b[i],actual=c[i],group_effects={k:t[i]for k,t in pert.items()}))
    q=dict(scope='Exposed development set only. Compare the margin between a tool tag and the strongest alternative, or correct name fragment versus its strongest competitor. Replay uses the captured baseline top 32 and labels. Native scores recompute the full vocabulary. Competitor identity can change.',
        fp_to_round=summary(a-base,b-base),round_to_native=summary(b-base,c-base),fp_to_native=summary(a-base,c-base),
        positive={k:int((v>0).sum())for k,v in dict(original=base,continuous=a,rounded=b,native=c).items()},
        gains={k:[names[i]for i in range(len(base))if base[i]<0<v[i]]for k,v in dict(continuous=a,rounded=b,native=c).items()},
        rows=table)
    save(OUT/'attribution.json',q)
    print(q['fp_to_round'],q['round_to_native'],q['positive'],q['gains'])
if __name__=='__main__':study()
