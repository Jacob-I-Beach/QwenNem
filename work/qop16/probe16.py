"""Does a hidden signal transfer across the wording and the subject of a contrast pair?
The sign target says whether the value changes (quantity) or the second state (decision).
It never uses position, pair index or the answer token as a predictor."""
from math16 import *
import string,collections
def matrix(d1,d2,bank,layer,kind):
    if layer=='tokens':
        lens=np.array([[z['tokens']]for z in d1.logs+d2.logs[:64]],dtype='d')
        return lens
    if layer=='lexical':
        # Fit vocabulary and weights on training prompts only. Mask digits and single letter answer labels.
        words=[re.findall(r'[a-z]{2,}',v['messages'][0]['content'].lower())for v in bank]
        items=[w+[x+' '+y for x,y in zip(w,w[1:])]for w in words]
        dictionary=sorted(set(a for w in items[:80]for a in w))
        count=np.array([[c[k]for k in dictionary]for c in map(collections.Counter,items)],dtype='d')
        x=np.log1p(count)*(np.log(81/(1+(count[:80]>0).sum(axis=0)))+1)
        return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1.e-9)
    p=np.vstack((d1.block[layer],d2.block[layer][:64]))
    x=p[:,{'input':slice(2565,4613),'routing':slice(4613,4869),'shared':slice(0,512)}[kind]].astype('d')
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1.e-10)
def measure(bank,ind,x):
    pieces=[(bank[j]['side'],bank[j]['pair'])for j in ind]
    assert all(s==0 and t==1 and k==l for (s,k),(t,l)in zip(pieces[::2],pieces[1::2]))
    ix=np.array(ind)
    u=x[ix];mask=ix<80
    base=u[mask].mean(0);u=u-base
    diff=u[1::2]-u[::2]
    z=diff[mask[::2]]
    gram=z@z.T;scale=np.diag(gram).mean()
    w=z.T@np.linalg.solve(gram+np.eye(len(z))*max(scale,1.e-8),np.ones(len(z)))
    results={}
    for key,low,high in [('train',0,80),('dev',80,112),('transfer',112,len(bank))]:
        pick=(ix[::2]>=low)&(ix[::2]<high)
        values=diff[pick]@w
        single=(u[np.repeat(pick,2)]@w).reshape(-1,2)
        pair=[dict(pair=pairs[1],score=float(sc))for pairs,sc in zip([pair for pair,keep in zip(pieces[::2],pick)if keep],values)]
        results[key]=dict(n=len(values),positive=int((values>1e-9).sum()),negative=int((values< -1e-9).sum()),tied=int((abs(values)<=1e-9).sum()),both=int(((single[:,0]<0)&(single[:,1]>0)).sum()),rows=pair)
    return results
def run():
    train=Data(H/'runs/learning/base')
    other=Data(H/'runs/probe-transfer/noop')
    bank=read(OUT/'learning.json')+read(OUT/'transfer-inputs.json')[:64]
    assert [v['id']for v in bank]==[v['id']for v in train.logs+other.logs[:64]]
    allscores={}
    for target in ['quantity','decision']:
        indices=[j for j,v in enumerate(bank)if v['kind']==target]
        result={}
        for layer in ['tokens','lexical']+BLOCKS:
            for name in ['reference']if isinstance(layer,str)else ['routing','input','shared']:
                x=matrix(train,other,bank,layer,name)
                result[str(layer)+'-'+name]=measure(bank,indices,x)
        allscores[target]=result
        for k,v in result.items():print(target,k,v['dev']['positive'],v['transfer']['positive'],v['transfer']['tied'],v['transfer']['both'])
    save(OUT/'representation.json',allscores)
if __name__=='__main__':run()
