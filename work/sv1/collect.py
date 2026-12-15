"""Assemble reproducible, observed results. Preserve failures. Never publish agent thought fields or private profiles."""
from measure import *
from fork import plan,compact,fork
def fetch_secondary():
    output=[]
    bycode={x[0]:x[1:] for x in plan()}
    for p in sorted((HERE/'secondary').glob('*.json'),key=lambda p:p.stat().st_mtime):
        obj=load(p)
        key=obj['id']
        rows,n=numeric(obj)
        assert len(rows)==1
        boundary=n
        if n:
            # Engine epoch stamps round starts down to full seconds. Require a uniquely
            # matched next request whose higher-resolution start follows this one.
            nxt=min((load(f) for f in (HERE/'secondary').glob('*.json') if load(f)['submitted']>obj['submitted']),
                key=lambda r:r['submitted'])
            tail=obj['calls'][0]['at_end']
            assert n==1 and nxt['submitted']>=tail and int(nxt['submitted'])==int(tail)
            nx=numeric(nxt)[0][0]
            ledger=[json.loads(l) for l in (TOOLS.parent/'state/usage.json').read_text(encoding='utf8').splitlines() if l.strip()]
            frame=[m for m in ledger if obj['submitted']-1<=m['at']<obj['submitted']+obj['wall_s']]
            assert len(frame)==2 and frame[1]['at']==int(nxt['submitted'])
            assert all(frame[1][k]==nx[k] for k in ['completion_tokens','prompt_tokens','cached_tokens','decode_ms','prefill_ms'])
            n=0
        if key.startswith('native-entry-'):
            first=key[-3:];mode='sampling';arm='native';limit=60
            request=load(HERE/'captures'/first/'input-01.json')
            del request['seed'],request['temperature']
        else:
            first,mode,arm,limit=bycode[key]
            request=fork(first,mode,arm)
        assert obj['request_sha256']==sha(compact(request).encode())
        assert obj['effort']==request['reasoning_effort']
        if not obj['completed']:assert rows[0]['finish']=='cut'
        else:assert obj['finish']==rows[0]['finish']
        output.append(dict(id=key,forked_from=first,mode=mode,reader_or_sampler=arm,limit_s=limit,requests=rows,other_engine_records=n,adjacent_start_in_same_second=boundary,
            **{k:obj[k] for k in ('request_sha256','wall_s','completed','effort','proposed','answer','archive_returns') if k in obj}))
    return output
def compare():
    rows=all_done();assert len(rows)==10
    active=[evaluate(load(p)) for p in sorted((HERE/'receipts').glob('c??.json'))]
    for a in active:
        prior=rows[int(a['id'][1:])-1]
        assert a['normalized_initial_sha256']==prior['normalized_initial_sha256'],a['id']
    all_native=rows+active
    assert len(set(x['session'] for x in all_native))==len(all_native)
    assert not any(x['game_seen'] or x['other_engine_records'] for x in all_native)
    extra=fetch_secondary()
    assert len(set(x['initial_tool_schema_sha256'] for x in all_native))==1
    print('Native trials (original + retest), secondary',len(rows),len(active),len(extra))
    print('Counts and cost')
    for data in [rows[:4],rows[4:8],rows[8:],rows,active,extra]:
        print([r['id'] for r in data],round(sum(r['wall_s'] for r in data),2),sum(x['completion_tokens'] for r in data for x in r['requests']),sum(len(r['requests']) for r in data))
    for r in active:
        print(r['id'],r['state_native'],r['wall_s'],[t['name'] for t in r['tools']],r['final'][:60])
    for r in extra:print(r['id'],r['wall_s'],[x['name'] for x in r['proposed']],r['answer'][:100],r['requests'][0]['finish'])
    save(DEST/'trials.json',rows)
    if active:save(DEST/'skill-reruns.json',active)
    save(DEST/'diagnostics.json',extra)
    return rows,active,extra
if __name__=='__main__':compare()
