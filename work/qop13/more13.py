"""Mechanism checks. Count reuse, draft acceptance and times separately for each request type."""
from paths13 import *
import statistics as st,grade13 as g
def summarize(job):
    q={}
    for arm,cond in job['conditions'].items():
        rows=cond['rows'][1:] # omit primer
        a=rows[0];b=next(r for r in rows if r['tag']=='write1')
        times=[e for e in cond['events']if e['event']in ('in','out')]
        def perf(items):
            hit=sum(r['experts'][0]for r in items);tried=sum(sum(r['experts'])for r in items)
            made=sum((r['drafts']or[0,0])[0]for r in items);kept=sum((r['drafts']or[0,0])[1]for r in items)
            assert made>=kept
            return dict(gpu=hit,total=tried,hit_pct=100*hit/tried,draft=made,accepted=kept,
                accepted_pct=100*kept/made if made else None,s=sum(r['wall']for r in items),new=sum(r['input_count']for r in items),
                generated=sum(r['output_count']for r in items),decode_s=sum(r['decode_s']for r in items),
                tps=sum(r['output_count']for r in items)/sum(r['decode_s']for r in items))
        entry=dict(boot_s=cond['config']['start_s'],loaded_slots=cond['config']['slots'],first_ms=a['first_text']*1000,
                   read=a['input_rate'],latency_after_prefill_ms=1000*(a['first_text']-a['prefill_s']),cold=perf([a]),report=perf([b]),prose=perf([a,b]),
                   count=perf([rows[-1]]),all_user_turns=perf(rows),min_free_mib=min(r['sensor']['free_mib'][0]for r in rows if r['sensor'].get('free_mib')),
                   max_temp=max(r['sensor']['temperature_c'][-1]for r in rows if r['sensor'].get('temperature_c')),
                   reused=[r['cache'] for r in rows[1:]],first_warm=[r['first_text'] for r in rows[1:]],
                   cap=[r['tag']for r in rows if r['stop']=='length'])
        if times:
            enter,leave=times
            entry['change']=dict(setup_ms=enter['total_ms'],restore_ms=leave['total_ms'],returned=leave['slots']-enter['slots'],
                    released=(leave['scratch0']-leave['scratch'])/2**20,to_experts=(leave['bytes']-leave['bytes0'])/2**20,
                    residual_mib=leave['free']/2**20,
                    pool_ms=enter['pools_ms']+leave['pools_ms'],work_ms=enter['work_ms']+leave['work_ms'],sync_ms=enter['sync_ms']+leave['sync_ms'])
            assert abs(sum(entry['change'][k]for k in ('pool_ms','work_ms','sync_ms'))-enter['total_ms']-leave['total_ms'])<=.01
        q[arm]=entry
    return q
def compute():
    a=read(OUT/'long.json')
    save(OUT/'mechanism.json',summarize(a))
if __name__=='__main__':compute()
