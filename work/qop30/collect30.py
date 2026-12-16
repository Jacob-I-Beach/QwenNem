"""Reconcile the original outbound messages, the actual sampler log and the per-call engine receipts."""
from common30 import *
from desktop30 import TAGS,identify
from scores30 import aggregate
def row(raw):
    turns=[]
    for e in raw['events']:
        calls=[]
        for c in e['calls']:
            calls.append({k:c.get(k)for k in ['phase','effort','engine','sampler','seed30','original30','submitted30','sha256','finish','token_limit','budget','start_s','end_s','text_s']})
        turns.append(dict(wall=e['wall_s'],first=e['channel']['first_answer'],calls=calls))
    return turns
def assemble():
    plan=read(OUT/'protocol.json');all_jobs=read(OUT/'projects.json')
    table={}
    for k in sorted(all_jobs):
        masked=read(H/f'blind/{k}.json');labels=read(H/f'judgment/{k}.json')
        for name,t in read(H/f'key/{k}.json').items():
            raw=read(F/f'{k}{t}.json')
            assert masked[name]['turns']and len(masked[name]['turns'])==len(raw['events'])
            table[k+t]=dict(attempt=masked[name],grade=labels[name],telemetry=row(raw),initial=raw['initial'],after=raw['after'])
    assert len(table)==48
    save(OUT/'evidence.json',table)
    z=validate(OUT)
    save(OUT/'confirmation.json',z)
    metrics=aggregate(OUT);save(OUT/'results.json',metrics)
    for k,v in metrics['arms'].items():print(k,v)
    print(metrics['gate'])
def validate(root):
    plan=read(root/'protocol.json');table=read(root/'evidence.json');jobs=read(root/'projects.json')
    confirmations=collections.Counter()
    signatures={}
    for j,g in enumerate(plan['blocks']):
        for t in g['order']:
            data=read(root/'batches'/f'{j}{t}.json')
            config=data['config']
            assert config['engine']==plan['exe']and config['ctx']==135168 and config['cache_ram']==4096
            assert config['kv']=='q8' and config['mtp']==1 and config['fixed'] and config['slots']==963
            assert data['tickets']==[k+t for k in g['ids']]
            requests=[]
            for name in data['tickets']:
                entry=table[name];k=name[:2];logs=entry['telemetry']
                assert entry['initial']=={p:digest(x.encode())for p,x in jobs[k]['files'].items()}
                start=logs[0]['calls'][0]['original30'];assert start
                assert signatures.setdefault(k,start)==start,k
                for tr in logs:
                    for c in tr['calls']:
                        assert c['sha256']==c['submitted30']
                        if c['phase']=='ordinary':
                            mode,seed=identify(t)
                            assert c['seed30']==seed and c['sampler']==expect(sampler(mode))
                            assert c['token_limit']==32768 and c['budget']is None and c['effort']=='xhigh'
                            confirmations[mode]+=1
                        else:confirmations['helpers']+=1
                        requests.append(c)
            assert [q['engine']for q in requests]==data['ledger']
            check_samples(requests,data['sampling'])
    return dict(first_equal=len(signatures),calls=dict(confirmations),matched=sorted(signatures))
if __name__=='__main__':assemble()
