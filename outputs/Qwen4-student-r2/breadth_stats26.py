"""Paired comparisons, clustered by scenario. Every row from the same card stays together."""
from pathlib import Path
import random,statistics,math,collections,json
def comparison(deltas,topics):
    n=len(deltas)
    wins=deltas.count(1);losses=deltas.count(-1);diff=wins+losses
    p=min(1.,2*sum(math.comb(diff,k) for k in range(min(wins,losses)+1))/2**diff)
    counts=collections.defaultdict(list)
    for v,d in zip(topics,deltas):counts[v].append(d)
    # One paired measurement per scenario. The interval is descriptive for this design.
    rng=random.Random(52841)
    def resample(u):
        vals=sorted(sum(rng.choices(u,k=len(u)))/len(u)for _ in range(10000))
        return [vals[249],vals[9749]]
    topics_mean=[statistics.mean(x)for x in counts.values()]
    return dict(n=n,gains=wins,losses=losses,unchanged=n-diff,net=sum(deltas),change=sum(deltas)/n,
        paired_bootstrap=resample(deltas),topic_bootstrap=resample(topics_mean),by_topic={k:sum(v)for k,v in counts.items()},
        exact_p=p if diff else 1.0,discordant=diff)
def compile_stats(dest):
    read=lambda p:json.loads((dest/p).read_bytes())
    cards=read('cards.json')['cases'];plan=read('plan.json');arms=['noop','r2']
    rows={a:{}for a in arms};masks=set();calls=0;primers=0
    for j,b in enumerate(plan['groups']):
        for tag in b['order']:
            t=read(str(j)+tag+'.json');raw=t['rows'];usage=t['usage']
            assert len(raw)==48 and t['tag']==tag and t['block']==j
            assert t['config']['engine']==plan['engine'] and t['config']['policy']['frozen'] and t['config']['slots']==963
            masks.add(t['mask'])
            assert int(t['mask'],16).bit_count()==963 and len(t['records'])==len(usage)
            for v in t['records']:
                assert len(set(v[c]['hash']for c in ('before','prefilled','after')))==1
            ledger=[c for v in [t['warm']]+raw for c in v['calls']]
            assert len(ledger)==len(usage)
            calls+=len(ledger);primers+=len(t['warm']['calls'])
            for c,u in zip(ledger,usage):
                assert c['prompt']==u['prompt_tokens']and c['completion']==u['completion_tokens']
            assert [v['case'] for v in raw[::3]]==b['cards']
            for x in raw:
                v=cards[x['case']]
                assert x['topic']==v['domain']
                if x['live']:
                    assert x['index']==v['live_target']
                    assert x['first_ok']==(x['first']==('search_sources'if x['index']else'search_notes'))
                else:assert not x['actions']
                assert x['mode']not in rows[tag].setdefault(x['case'],{})
                rows[tag][x['case']][x['mode']]=x
    assert len(masks)==1
    cases=sorted(cards);metrics={};flags={};groups={}
    for tag in arms:
        assert set(rows[tag])==set(cards)and len(cards)==64
        flags[tag]={}
        for k in cases:
            unit=rows[tag][k];t=unit['tool'];local=unit['local'];pub=unit['public']
            for x in (t,local,pub):
                assert x['calls'][0]['body']==rows['noop'][k][x['mode']]['calls'][0]['body']
            u=flags[tag][k]=dict(first=t['first_ok'],tool_exact=t['exact'],tool_supported=t['mention'],
                pair_exact=local['exact']and pub['exact'],pair_mentions=local['mention']and pub['mention'],
                supplied_same_target=unit[['local','public'][t['index']]]['mention'],local_evidence=local['mention'],public_evidence=pub['mention'],
                conflicting_read=t['rival'],right_record_observed=t['support'],both_sources_seen=len({a['name'] for a in t['actions']if a['valid']})==2)
        metrics[tag]={name:sum(z[name]for z in flags[tag].values())for name in flags[tag][cases[0]]}
        metrics[tag].update(wall=sum(x['wall']for unit in rows[tag].values()for x in unit.values()),actions=sum(len(u['tool']['actions'])for u in rows[tag].values()))
        groups[tag]={}
        for who in [0,1]:
            pool=[flags[tag][k]for k in cases if cards[k]['live_target']==who];assert len(pool)==32
            groups[tag][['private','public'][who]]={q:sum(t[q]for t in pool)for q in pool[0]}
    differences={}
    for measure in ['first','tool_exact','tool_supported','pair_exact','pair_mentions','supplied_same_target']:
        diffs=[int(flags['r2'][k][measure])-int(flags['noop'][k][measure])for k in cases]
        q=comparison(diffs,[cards[k]['domain']for k in cases])
        if measure!='first':q.pop('exact_p')
        q.update(win_ids=[k for k,v in zip(cases,diffs)if v>0],loss_ids=[k for k,v in zip(cases,diffs)if v<0])
        differences[measure]=q
    return dict(n=64,subjects=8,model_attempts=384,engine_calls=calls,primer_calls=primers,counts=metrics,split=groups,differences=differences,flags=flags,
        scope='One paired binary result per new authored scenario for each comparison. Primary is correct first tool. 10,000 paired resamples of scenario differences and separately eight topic means. Exact two-sided conditional binomial on discordant primary pairs. Intervals are descriptive for the authored task mix. With zero discordance an empirical bootstrap can be degenerate and does not demonstrate parity. No external data.')
if __name__=='__main__':
    from base26 import OUT,save
    r=compile_stats(OUT/'breadth');save(OUT/'breadth/summary.json',r)
    print(r['counts'],r['differences']['first'])
