"""Exploratory counterchecks after the first replay. Compare a harder baseline and damage a prior deliberately."""
from trace_study import *
def proxy(live,base,pid,sizes,seen,steady):
    # Model only common cache rules. No prefill, trace feedback, rejected drafts, overlap or actual OS.
    start=profile(seen,base,pid)
    score=np.bincount(seen.ravel(),minlength=NE).astype(float)/len(seen)*steady
    init=int(sizes[start&~base].sum());churn=hits=0
    for i in range(0,len(live),16):
        current=live[i:i+16]
        if i>=64:hits+=int(start[current].sum())
        if len(current)!=16 or i+16>=len(live):break
        score=(score+np.bincount(current.ravel(),minlength=NE))*0.95
        for j in np.unique(pid):
            members=np.flatnonzero(pid==j);resident=members[start[members]];away=members[~start[members]]
            if not len(resident):continue
            outs=resident[np.lexsort((-resident,score[resident]))[:16]]
            ins=away[np.lexsort((away,-score[away]))[:16]]
            for a,b in zip(outs,ins):
                if score[b]<1.5*score[a]+2:break
                start[a]=False;start[b]=True
                churn+=int(sizes[b])
            assert int(start[members].sum())==len(resident)
    return dict(hits=hits,fraction=hits/live[64:].size,initial_bytes=init,later_bytes=churn,total_bytes=init+churn)
def brief(d):return {k:v for k,v in d.items() if k in ('hits','fraction','total_bytes','initial_bytes','later_bytes')}
def run(k,ix,sizes):
    hist,_,_,_=traces(k+'-draft');live,_,bf,_=traces('new-'+k);base=bf[:NE]
    offsets=[0,1,7,31,67,91,127,193,233]
    # Shift expert identity within each layer while preserving the shape and chronology of demand.
    out={}
    first=profile(live[:32],base,ix)
    early=float(first[live[32:64]].mean())
    for off in offsets:
        wrong=hist//256*256+(hist%256+off)%256
        initial=profile(wrong,base,ix)
        initial_hit=float(initial[live[32:64]].mean())
        a=brief(replay(wrong,live,base,ix,sizes,'blend'))
        b=brief(replay(wrong,live,base,ix,sizes,'blend_bounded'))
        c=brief(proxy(live,base,ix,sizes,wrong,160))
        d=brief(replay(wrong,live,base,ix,sizes,'rolling'))
        good=initial_hit>=early
        # A proposed diagnostic only: reject history that loses to the fresh 32-position profile.
        gated=a if good else d
        out[str(off)]=dict(prior_fraction=initial_hit,recent_fraction=early,use_prior=good,blend=a,blend_bounded=b,decay_approximation=c,recent=d,gated=gated)
    return out
def main():
    ix,sizes,_=pools()
    evidence={k:run(k,ix[:NE],sizes[:NE]) for k in ('B','C')}
    for k,v in evidence.items():
        original=read(OUT/'offline-results.json')['arms'][k]
        for n in ('blend','blend_bounded'):assert v['0'][n]==brief(original['placement'][n])
        print(k,'recent calibration vs prior',v['0']['recent_fraction'],v['0']['prior_fraction'],v['0']['use_prior'])
        print('shift acceptance',[(j,u['use_prior']) for j,u in v.items()])
        for n in ('recent','blend','blend_bounded','decay_approximation','gated'):
            other=[u[n]['fraction'] for j,u in v.items() if j!='0']
            print(n,round(v['0'][n]['fraction']*100,3),round(v['0'][n]['total_bytes']/2**30,3),'shifted mean',round(np.mean(other)*100,3),'range',round(min(other)*100,2),round(max(other)*100,2))
    save(OUT/'history-stress.json',dict(scope='Post-hoc. For eight negative controls per trace, relabel every historical expert by a constant offset modulo 256 inside each layer. This is synthetic mismatch, not eight new tasks. The gate compares hits on positions 32:64 from historical placement with a map fitted to positions 0:32. It falls back to rolling-64 when the prior loses. Score from position 64. No accuracy, live speed or daily-runtime claim.',proxy='Approximation inspired by local serve defaults. Warm from counts of the historical trace scaled to 160 positions. Add observations, multiply by 0.95, up to 16 swaps per pool every 16 target positions for a missed score at least 1.5x resident score plus two. Charge initial map and subsequent changes. Omits actual disk history, prompt settling, drafts, memory resizing, first-position offset, scheduling, original tie order and any changes in demand. Model memory counts only.',script_sha256=digest(Path(__file__)),arms=evidence))
if __name__=='__main__':main()
