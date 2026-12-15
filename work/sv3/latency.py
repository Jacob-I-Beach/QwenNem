"""Sensitivity, no driver changes. All times from the numeric engine clock or confirmed native job wall clock."""
from inspect_live import gather
from fresh import *
from statistics import median
def budget(rr):
    duration=sum(v['wall_s'] for v in rr)
    inputtime=sum(v['prefill_s'] for v in rr);gentime=sum(v['decode_s']for v in rr)
    return dict(n=len(rr),total=round(duration,3),prefill_s=round(inputtime,3),decode_s=round(gentime,3),input_fraction=round(inputtime/duration,4),
           average_saved_s={str(x):round(inputtime*(1-1/x)/len(rr),3) for x in (1.05,1.1,1.15,1.5,2.0)},
           median_saved_s_if_15pct=round(median(v['prefill_s']*(1-1/1.15) for v in rr),3),seconds_in_auxiliary=round(sum(v['aux_seconds'] for v in rr),3),
           all_cached=sum(v['cached']for v in rr),all_inputs=sum(v['input_tokens']for v in rr))
def make():
    raw,r,proof=gather()
    cutoff=load(ROOT/'outputs/Qwen4-local/benchmark-results.json')['runs'][0]
    assert cutoff['usage']['prompt_tokens']==131072
    t=cutoff['timings']['prompt_ms']/1000
    out=dict(method='One-factor sensitivity. Assume ALL prefill time scales uniformly, while generation, cache, waiting, tools and work attempted stay unchanged. Excludes setup. Auxiliary time overlaps prefill and decode. A cut request may have continued if made faster. Does not predict a changed timeout verdict. No unlocked timing, GPU-kernel attribution or hardware change.',
           cold_128K=dict(prior_prefill_s=t,saved_s_if_15pct=round(t*(1-1/1.15),3)),
           suite={k:budget([v for v in r if v['policy']==k]) for k in 'AFSH' if any(v['policy']==k for v in r)},
           matched_numerical={k:budget([v for v in r if v['policy']==k and int(v['job'])<=6]) for k in 'AFSH' if any(v['policy']==k and int(v['job'])<=6 for v in r)})
    if len(r)==42:save(OUT/'stock-timing.json',out)
    print({k:(v['n'],v['total'],v['prefill_s'],v['decode_s'],v['average_saved_s']['1.15']) for k,v in out['suite'].items()})
if __name__=='__main__':make()
