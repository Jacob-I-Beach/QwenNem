"""Post-hoc sensitivity to independent prompt classification and family sign randomization.
Positions and lexical features are controls. These results do not select a model."""
from math16 import *
from itertools import product
import probe16 as probe
import collections
def measure(x,train,test):
    train_x=x[:112];features=train_x[train]
    z=features[1::2]-features[::2]
    geom=z@z.T
    rhs=geom+max(float(np.diag(geom).mean()),1e-8)*np.eye(len(z))
    zz=x[112:][test]
    scores=(zz-features.mean(0))@z.T@np.linalg.solve(rhs,np.eye(len(z)))
    delta=(scores[1::2]-scores[::2])
    signs=np.array(list(product([-1,1],repeat=8))).T.repeat(len(z)//8,axis=0)
    reference=delta@signs
    correct=(reference>1e-9).sum(0)
    original=correct[-1]
    center=scores.sum(1).reshape(-1,2)
    total=int((center[:,0]<0).sum()+(center[:,1]>0).sum())
    return dict(ordered=int(original),single=total,complete_pairs=int(((center[:,0]<0)&(center[:,1]>0)).sum()),
     equivalent_or_better=int((correct>=original).sum()),permutations=256,mean_control=float(correct.mean()),
     side0=int((center[:,0]<0).sum()),side1=int((center[:,1]>0).sum()))
def features(bank):
    import re
    bag=[]
    for r in bank:
        text=r['messages'][0]['content'].lower()
        words=re.findall(r'[a-z]+|[0-9]+|[^\w\s]',text)
        # Mask digits and preserve rough position. Each term contributes at two resolutions.
        terms=[x if not x.isdigit()else'#' for x in words]
        a=collections.Counter(k+':'+str(min(3,int(4*j/len(terms)))) for j,k in enumerate(terms))
        a.update(terms)
        bag.append(a)
    vocab=sorted({k for b in bag[:80]for k in b})
    v=np.array([[a[x]for x in vocab]for a in bag],dtype='d')
    return v/np.maximum(1e-9,np.linalg.norm(v,axis=1,keepdims=True))
def run():
    first=Data(H/'runs/learning/base')
    bank=read(OUT/'learning.json')
    controls={}
    for tag,lab,file in [('original','probe-transfer','transfer-inputs'),('reordered','binding','counter-inputs')]:
        x=Data(H/'runs'/lab/'noop');other=read(OUT/(file+'.json'))[:64]
        z=bank+other;controls[tag]={}
        for kind in ['quantity','decision']:
            ti=np.array([i for i,o in enumerate(bank[:80])if o['kind']==kind])
            si=np.array([i for i,o in enumerate(other)if o['kind']==kind])
            assert len({bank[i]['family']for i in ti})==8
            for j in range(0,len(ti),len(ti)//8):assert len({bank[i]['family']for i in ti[j:j+len(ti)//8]})==1
            ft='input'if kind=='decision'else'shared'
            controls[tag][kind]=out={}
            for name,val in [('block24',probe.matrix(first,x,z,24,ft)),('block39',probe.matrix(first,x,z,39,ft)),('position_words',features(z))]:
                out[name]=measure(val,ti,si)
            print(tag,kind,out)
    return controls
if __name__=='__main__':save(OUT/'axis-checks.json',run())
