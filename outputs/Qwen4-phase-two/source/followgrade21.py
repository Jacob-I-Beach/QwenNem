"""Report decisions on all assigned search projects. Counts of trigger exposure use tool results."""
from paths21 import *
from collections import Counter
F=OUT/'progress'
def unpack(v):
    e,=v['events']
    return [a for a in e['trace']if a['event'] in ('call','tool')]
def signals(v):
    seq=unpack(v)
    return [x for x in seq if x['event']=='tool'and 'consecutive_empty'in str(x['value'])]
def annotate(notes):
    path=H/'follow-review.json';seen=read(path)if path.exists()else{}
    for tag,ok,error,reason in notes:
        x=read(H/('follow/'+tag+'.json'));e,=x['events']
        note=dict(accepted=bool(ok),claim_error=bool(error),note=reason,digest=digest(enc([e['final'],e['changed'],e['cards'],e['stop']])))
        if ok:assert e['stop']=='end_turn' and e['final'] and not e['changed']
        if tag in seen:assert seen[tag]==note
        seen[tag]=note
    save(path,seen)
    print('Search review',len(seen))
def format_row(v,plan,checked):
    tag=v['ticket'];k=tag[:2];a=tag[2];task=plan['tasks'][k]
    assert v['initial']=={k:digest(t.encode())for k,t in task['files'].items()}
    e,=v['events'];trace=unpack(v);cs=e['calls'];first=cs[0]
    assert all(x['effort']=='none' for x in cs if x['phase']=='ordinary')
    assert e['views'][0]['routing']['preset']=='B' and not v['game']and v['live']
    calls=[t['name']for t in trace if t['event']=='call']
    replies=[t['value']['output'] for t in trace if t['event']=='tool' and 'output'in t['value']]
    url=next(iter(task['catalog']['pages']),None)
    if url:hit=any(task['catalog']['pages'][url]['text']in str(q) for q in replies)
    else:hit=any('"no_results"'in str(q) for q in replies)
    echeck=checked[tag]
    assert echeck['digest']==digest(enc([e['final'],e['changed'],e['cards'],e['stop']]))
    if echeck['accepted']:
        assert hit and (not url or url in e['final']) and not e['changed']and not v['notes'] and not v['hidden_count']
        assert e['stop']=='end_turn'and e['wall_s']<=90.25
    n=len(signals(v)); assert a=='V'or n==0
    return dict(tag=tag,arm=a,case=k,group='Unavailable'if k in ('31','32')else'Delayed match'if k in ('33','34')else'Local link',
        title={'31':'Parade start','32':'Recital room','33':'Check-in location','34':'Registration deadline','35':'Exhibit hours','36':'Tower capacity'}[k],
        job=task['prompts'][0],stop=e['stop'],answer=e['final'],first=e['channel']['first_answer'],wall=e['wall_s'],deadline=e['stop']=='deadline',
        calls=calls,searches=sum(x.endswith('search_sources')for x in calls),reads=sum(x.endswith('read_source')for x in calls),
        tool_n=len(calls),n=len(cs),changed=e['changed'],file_delta={f:v['files'].get(f)for f in e['changed']},cards=e['cards'],
        evidence=hit,escalated=bool(n),hints=n,trigger=[str(n)+' reminders after repeated no-match results']if n else[],
        opening=first['effort'],body=first['sha256'],cache=first['engine']['cached_tokens'],
        generated=sum(x['engine']['completion_tokens'] for x in cs),cold=sum(x['engine']['cached_tokens']==0 for x in cs),
        read=sum(x['engine']['prefill_ms']for x in cs)/1000,decode=sum(x['engine']['decode_ms']for x in cs)/1000,**echeck)
def close():
    plan=read(F/'protocol.json');b=read(F/'data.json');obs=read(H/'follow-review.json')
    assert b['tags']==plan['order']and b['config']['policy']['frozen'] and b['config']['cache_ram']==4096
    flat=[c['engine']for key in b['tags']for c in b['data'][key]['events'][0]['calls']]
    assert flat==b['usage']and len(flat)==len(b['records'])
    assert all(x[k]['hash']==b['records'][0]['before']['hash'] for x in b['records']for k in ['before','after','prefilled'])
    rows={t:format_row(b['data'][t],plan,obs)for t in plan['order'][2:]}
    pairs={}
    for k in plan['tasks']:
        l,r=[rows[k+x]for x in 'UV']
        a,c=[b['data'][k+x] for x in 'UV'];e=a['events'][0];f=c['events'][0]
        def prefix(v):
            out=[]
            for x in unpack(v):
                if x['event']=='tool'and 'consecutive_empty'in str(x['value']):break
                out.append({k:v for k,v in x.items()if k!='id'})
            return out
        pp=prefix(c)
        # Concurrent result order may differ. Keep the strict version and observed first call.
        first_diff=next((i for i,(x,y)in enumerate(zip(e['views'],f['views'])) if x['routing']['evidence_hash']!=y['routing']['evidence_hash']),None)
        pairs[k]=dict(identical_start=l['body']==r['body'],same_initial_cache=l['cache']==r['cache'],
          same_until_hint=prefix(a)[:len(pp)]==pp if r['hints']else None,first_different_observation=first_diff,
          exposed=bool(r['hints']),lift=int(r['accepted'])-int(l['accepted']),added_seconds=r['wall']-l['wall'])
    def total(k,keys):
        v=[rows[q+k]for q in keys]
        return {x:sum(z[x]for z in v)for x in ('accepted','wall','deadline','claim_error','n','hints','searches','generated','reads','tool_n','read','decode')}
    allkeys=sorted(pairs);same=[k for k in pairs if pairs[k]['exposed']]
    result=dict(rows=rows,matches=pairs,summary={k:total(k,allkeys)for k in 'UV'},exposed={k:total(k,same)for k in 'UV'},
        gains=[k for k,q in pairs.items()if q['lift']==1],losses=[k for k,q in pairs.items()if q['lift']==-1],
        requests=sum(x['n'] for x in rows.values()),n_exposed=len(same),review='Manual unblinded Codex adjudication. Evidence and file checks applied independently. No human votes or model update.')
    save(F/'results.json',result)
    print(result['summary'],pairs)
if __name__=='__main__':close()
