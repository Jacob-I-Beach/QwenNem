"""Compute identical primary and secondary statistics on a working copy or an offline study."""
from pathlib import Path
import json,math,collections,random,statistics,re,itertools
def paired(values,topics):
    n=len(values);w=values.count(1);l=values.count(-1);m=w+l
    rng=random.Random(2707)
    def interval(nums):
        k=len(nums)
        vals=sorted(sum(rng.choices(nums,k=k))/k for _ in range(10000))
        return [vals[249],vals[9749]]
    topic=collections.defaultdict(list)
    for k,t in zip(values,topics):topic[t].append(k)
    return dict(n=n,wins=w,losses=l,ties=n-m,net=w-l,delta=(w-l)/n,
        p=min(1,2*sum(math.comb(m,k)for k in range(min(w,l)+1))/2**m),
        interval=interval(values),by_topic={k:sum(v)for k,v in topic.items()},domain_interval=interval([statistics.mean(v)for v in topic.values()]))
def analyze(path):
    read=lambda n:json.loads((path/n).read_bytes())
    plan=read('plan.json');cases=read('exam.json')['cards']
    settings=['original','complete','final']
    groups={};summaries={};prefixes={};distinct=set()
    for a in settings:
        groups[a]={};d=groups[a];events=[]
        for i in range(3):
            data=read('transfer/'+str(i)+a+'.json')
            assert data['tag']==a and data['config']['policy']['frozen']and data['config']['slots']==963
            assert data['config']['engine']==plan['engine']
            assert data['config']['binding']==read('exports/'+a+'.json')['binding']
            assert data['config']['kv']=='q8'and data['config']['ctx']==135168 and data['config']['cache_ram']==4096
            distinct.add(data['mask']);assert int(data['mask'],16).bit_count()==963
            calls=[data['warm']]+[q for r in data['rows']for q in r['calls']]
            assert len(calls)==len(data['usage'])==len(data['records'])
            for q,m in zip(calls,data['usage']):
                assert q['completion']==m['completion_tokens']and q['prompt']==m['prompt_tokens']
            events+=data['rows']
            for row in data['rows']:
                k=row['id'];op=row['mode']
                assert op not in d.setdefault(k,{})
                d[k][op]=row
                if op!='changed':
                    assert prefixes.setdefault((k,op),row['calls'][0]['body'])==row['calls'][0]['body']
        assert len(events)==224
        for k,c in cases.items():
            assert set(d[k])=={'lookup','local-first','public-first'}|({'changed'}if c['follow']else set())
        def stats(rs):
            return dict(n=len(rs),success=sum(x['success']for x in rs),flexible=sum(x['flexible']for x in rs),rival=sum(x['rival_only']for x in rs),finished=sum(x['timely']for x in rs),requests=sum(len(x['calls'])for x in rs),seconds=sum(x['seconds']for x in rs),actions=sum(len(x['actions'])for x in rs),first=sum(bool(x['correct_first'])for x in rs),observed=sum(x['observed']for x in rs),length=sum(x['stop']=='length'for x in rs),tokens=sum(sum(c['completion']for c in x['calls'])for x in rs))
        t={m:stats([v for v in events if v['mode']==m])for m in ['lookup','local-first','public-first','changed','retention']}
        t.update({label:stats([v for v in events if v['mode']=='lookup'and v['target']==i])for i,label in enumerate(['private','public'])})
        lookup=[v for v in events if v['mode']=='lookup']
        t.update(wall=sum(v['seconds']for v in events),calls=sum(len(v['calls'])for v in events),
            first_then_success=sum(x['correct_first']and x['success']for x in lookup),
            recovered=sum(not x['correct_first']and x['success']for x in lookup),
            public_for_local=sum(x['target']==0 and any(y['operation']=='search_sources'for y in x['actions'])for x in lookup),
            extra_calls=sum(len(v['actions'])>1 for v in lookup),
            used_conflicting_value_after_read=sum(x['observed']and x['rival_only'] for x in lookup),
            complete_switch=sum(d[k]['lookup']['success']and d[k]['changed']['success']for k in cases if 'changed'in d[k]),
            both_orders=sum(d[k]['local-first']['success']and d[k]['public-first']['success']for k in cases),
            right_first_record=sum(d[k][['local-first','public-first'][c['target']]]['success']for k,c in cases.items()),
            right_last_record=sum(d[k][['public-first','local-first'][c['target']]]['success']for k,c in cases.items()),
            switch_order_grade=sum(d[k]['local-first']['success']!=d[k]['public-first']['success']for k in cases))
        summaries[a]=t
    assert len(distinct)==1
    out={}
    for before,after in [('original','complete'),('original','final'),('final','complete')]:
        for metric in ['answer','first','orders','flexible']:
            def solved(tag,k):
                row=groups[tag][k]
                if metric=='orders':return row['local-first']['success']and row['public-first']['success']
                return row['lookup'][{'answer':'success','first':'correct_first','flexible':'flexible'}[metric]]
            delta={k:int(solved(after,k))-int(solved(before,k))for k in cases}
            summary=paired(list(delta.values()),[v['topic']for v in cases.values()])
            if (before,after,metric)!=('original','complete','answer'):summary.pop('p')
            out[before+'_'+after+'_'+metric]=dict(summary,wins_on=[k for k,v in delta.items()if v==1],losses_on=[k for k,v in delta.items()if v==-1])
    return dict(n_cases=len(cases),executions=224*len(settings),first_request_matches=len(prefixes),metrics=summaries,contrasts=out,
        scope='Primary unit is the 64 new project subjects. Each of 3 sets of weights generates 64 end-to-end lookups, 16 same-project corrections, 128 order reversals and 16 retention answers. Secondary conditions are correlated. Bootstrap resamples the paired scenario differences, then separately eight group means. The exact two-sided test conditions on discordant primary grades. These authored topics are not a random sample of all requests.')
if __name__=='__main__':
    from base27 import OUT,save
    obj=analyze(OUT);save(OUT/'results.json',obj)
    for k,s in obj['metrics'].items():print(k,s['lookup'],s['both_orders'],s['complete_switch'],s['retention']['success'])
    print(obj['contrasts']['original_complete_answer'])
