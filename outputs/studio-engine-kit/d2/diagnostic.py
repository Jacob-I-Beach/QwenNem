"""All numerical summaries are based on the 24 whole trajectories, never treating tokens as subjects."""
import statistics,math,collections
FITS=['original','zero','fixed','adaptive','reverse','restored']
def top(r):return [v[3] for v in r['positions']]
def nll(r):return [v[4] for v in r['positions']]
def mean(xs):return statistics.mean(xs)
def corr(a,b):
    x=mean(a);y=mean(b)
    return math.fsum((u-x)*(v-y) for u,v in zip(a,b))/max(1e-20,math.sqrt(math.fsum((u-x)**2 for u in a)*math.fsum((v-y)**2 for v in b)))
def part(pack,start,end):
    runs={k:v[start:end] for k,v in pack['native'].items()}
    base=runs['original']
    expected=[t[2]for row in base for t in row['positions']]
    def props(group):
        best=[t for r in group for t in top(r)]
        old=[t for r in base for t in top(r)]
        losses=[mean(nll(r)) for r in group]
        return dict(items=len(group),mean_nll=mean(losses),tokens=len(best),token_mean_nll=mean(t for r in group for t in nll(r)),
            top_matches=sum(x==y for x,y in zip(best,expected)),changed=sum(x!=y for x,y in zip(old,best)),
            improved=sum(a>b for a,b in zip(map(lambda r:mean(nll(r)),base),losses)),worsened=sum(a<b for a,b in zip(map(lambda r:mean(nll(r)),base),losses)),
            corrected=sum(x!=t and y==t for x,y,t in zip(old,best,expected)),spoiled=sum(x==t and y!=t for x,y,t in zip(old,best,expected)))
    summary={k:props(runs[k])for k in FITS}
    hf0=pack['reconstruction']['base'][start:end]
    hf1=pack['reconstruction']['active'][start:end]
    hf_shift=[mean(p['nll'])-mean(q['nll'])for p,q in zip(hf0,hf1)]
    native_shift=[mean(nll(p))-mean(nll(q))for p,q in zip(base,runs['adaptive'])]
    def compare(a,b):
        return sum(t==s for p,q in zip(a,b)for t,s in zip(p['top'],top(q)))
    contrasts=dict(n=len(hf0),base_nll=mean(mean(p['nll']) for p in hf0),active_nll=mean(mean(p['nll']) for p in hf1),
      base_top_agreement=compare(hf0,base),updated_top_agreement=compare(hf1,runs['adaptive']),
      same_direction=sum(u*v>0 for u,v in zip(hf_shift,native_shift)),correlation=corr(hf_shift,native_shift))
    by_type={}
    for kind in ('call','answer'):
        values={}
        for arm in FITS:
            v=[t for row in runs[arm]for t in row['positions'] if row['kinds'][t[1]]==kind]
            values[arm]=dict(n=len(v),loss=mean(z[4]for z in v),correct=sum(z[2]==z[3]for z in v))
        by_type[kind]=values
    return dict(native=summary,agreement=contrasts,by_type=by_type,examples=[dict(id=a['id'],base=mean(nll(a)),active=mean(nll(b)),native_gain=g,replay_gain=h)for a,b,g,h in zip(base,runs['adaptive'],native_shift,hf_shift)])
def calculate(data):
    return dict(fit=part(data,0,12),validation=part(data,12,24))
if __name__=='__main__':
    from local import *
    a=read(ROOT/'step.json');plan=read(ROOT/'plan.json')
    cases=plan['fit']+plan['validation']
    pack=dict(native={},reconstruction={'base':a['base_train']+a['base_validation'],'active':a['loaded_train']+a['updated_validation']},traces=[])
    for tag in FITS:
        data=rows(RUN/tag/'index.jsonl')
        assert [x['id']for x in data]==[x['id']for x in cases]
        pack['traces'].append(read(RUN/tag/'receipt.json'))
        seq=[]
        for x,case in zip(data,cases):
            assert [i for i in range(len(x['tokens']))if any(a<=i<b for a,b in x['spans'])]==[p[0]for p in x['positions']]
            assert [x['tokens'][p[0]] for p in x['positions']]==[p[2]for p in x['positions']]
            kinds=['call'if m.get('tool_calls')else 'answer'for m in case['messages']if m['role']=='assistant']
            seq.append(dict(id=x['id'],positions=x['positions'],spans=x['spans'],kinds=kinds,tokens_digest=digest(x['tokens'])))
        pack['native'][tag]=seq
    assert pack['native']['original']==pack['native']['zero']==pack['native']['restored']
    result=calculate(pack)
    write(KIT/'native.json',pack)
    write(KIT/'diagnosis.json',result)
    for k,row in result.items():
        print(k,[(tag,round(r['mean_nll'],4),r['top_matches'],r['changed'],r['improved'])for tag,r in row['native'].items()])
        print(row['agreement'])
