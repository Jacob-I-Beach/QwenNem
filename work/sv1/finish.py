"""Final integrity test. Reconstruct the model ledger using numeric receipts only."""
from coincidence import *
from measure import numeric
from review import audit
from pathlib import Path
import re,os
def finish():
    register();lock_handoff();audit()
    all_reqs=[]
    for series in ('receipts','secondary','handoffs','cap'):
        for f in (HERE/series).glob('*.json'):
            r=load(f)
            if series=='receipts' and r['mode']!='live':continue
            for c,m in zip(r['calls'],numeric(r)[0],strict=True):all_reqs.append((c['at'],c['at_end'],r['id'],m))
    all_reqs.sort()
    low=all_reqs[0][0];high=all_reqs[-1][1]
    assert len(all_reqs)==87
    logs=[json.loads(t) for t in (TOOLS.parent/'state/usage.json').read_text(encoding='utf8').splitlines() if t.strip()]
    logs=[x for x in logs if int(low)<=x['at']<=int(high)]
    assert len(logs)==len(all_reqs),(len(logs),len(all_reqs))
    for m,(st,end,name,r) in zip(logs,all_reqs):
        assert m['model']=='qwen4-local' and st-1.1<=m['at']<=end+1.1
        assert all(m[k]==r[k] for k in ('prompt_tokens','completion_tokens','cached_tokens','prefill_ms','decode_ms','finish'))
    caps=[]
    for name,q in variants():
        r=load(HERE/'cap'/(name+'.json'))
        assert r['request_sha256']==sha(compact(q).encode())
        r['requests']=numeric(r)[0];r.pop('calls')
        caps.append(r)
    assert '139,264' in caps[0]['answer'] and '126,976' not in caps[0]['answer'] and '126,976' in caps[1]['answer']
    save(DEST/'cap-probe.json',caps)
    p=load(DEST/'checks.json')
    assert p['unique_engine_requests']==85 and p['engine_generation_tokens']==131134
    p['summed_request_count_before_cap_probe']=p.pop('unique_engine_requests')
    p['all_requests']=len(all_reqs)
    p['ledger_check']='All events matched one-to-one in chronological order by time, tokens, cache, finish reason, prefill and decode duration. No additional engine requests in the interval. Cut requests counted even without the final streaming usage message.'
    p['engine_generation_tokens_before_cap_probe']=p.pop('engine_generation_tokens')
    p['all_generation_tokens']=sum(r['completion_tokens'] for st,en,n,r in all_reqs)
    p['all_input_tokens_incl_cache']=sum(r['prompt_tokens'] for st,en,n,r in all_reqs)
    p['all_cached']=sum(r['cached_tokens'] for st,en,n,r in all_reqs)
    p['all_service_seconds']=round(sum(r['prefill_ms']+r['decode_ms'] for st,en,n,r in all_reqs)/1000,3)
    p['all_xhigh']=sum(r['effort']=='xhigh' for st,en,n,r in all_reqs)
    p['all_other']=sum(r['effort']!='xhigh' for st,en,n,r in all_reqs)
    p['study_span_seconds']=round(high-low,3)
    save(DEST/'checks.json',p)
    for doc in ('trials','skill-reruns','diagnostics','cap-probe','handoffs'):
        v=(DEST/(doc+'.json')).read_text(encoding='utf8')
        assert not any(s in v for s in ('reasoning_content','<think>','C:\\\\Users\\\\the user','Bearer ','scope_ticket": "'))
    print({k:v for k,v in p.items() if k.startswith('all_') or k.startswith('study_')})
if __name__=='__main__':finish()
