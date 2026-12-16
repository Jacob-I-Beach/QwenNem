"""Recompute published R4 outcomes by subject. The primary result counts one pair per subject."""
import collections,math,random,statistics,json,hashlib,re
from pathlib import Path
def compare(delta,subjects,primary=False):
    n=len(delta);wins=[k for k,v in delta.items()if v>0];lost=[k for k,v in delta.items()if v<0]
    diff=len(wins)+len(lost)
    rng=random.Random(6755)
    def ci(vals):
        a=sorted(sum(rng.choices(vals,k=len(vals)))/len(vals)for _ in range(10000))
        return [a[249],a[9749]]
    by=collections.defaultdict(list)
    for k,v in delta.items():by[subjects[k]['topic']].append(v)
    info=dict(n=n,gain=wins,loss=lost,same=n-diff,change=sum(delta.values())/n,interval=ci(list(delta.values())),
         topic_interval=ci([statistics.mean(x)for x in by.values()]),net_by_topic={k:sum(z)for k,z in by.items()})
    if primary:info['p']=min(1.,2*sum(math.comb(diff,j)for j in range(min(len(wins),len(lost))+1))/2**diff)
    return info
def aggregate(root):
    read=lambda n:json.loads((root/n).read_bytes())
    reg=read('design.json');ex=read('test-inputs.json');subjects=ex['subjects'];other={x['id']:x for x in ex['retention']}
    engine=read('r4-build.json')['digest']
    assert reg['engine']==hashlib.sha256((root/'r4-build.json').read_bytes()).hexdigest()
    arms=['r3','r4','upper'];stats={};table={};masks=set();starts={};total=0;records=0
    norm=lambda v:re.sub(r'\s+',' ',v.strip(' .\t\r\n*_'+chr(96)+'"').casefold())
    for tag in arms:
        results={};all_trials=[]
        for i,group in enumerate(reg['cohorts']):
            block=read(f'transfer/{i}{tag}.json')
            cfg=block['config']
            assert cfg['variant']==tag and cfg['engine']==engine and cfg['separate_channels'] and cfg['policy']['frozen']
            assert cfg['cache_ram']==4096 and cfg['kv']=='q8' and cfg['slots']==963 and cfg['ctx']==135168
            masks.add(block['mask']);assert int(block['mask'],16).bit_count()==963
            calls=[block['warm']]+[q for z in block['rows']for q in z['calls']]
            assert len(calls)==len(block['usage'])==len(block['records'])==len(block['channel'])
            for q,u in zip(calls,block['usage']):
                assert q['completion']==u['completion_tokens']and q['prompt']==u['prompt_tokens']
            total+=len(calls);records+=len(block['rows'])
            assert [v['id']for v in block['rows']if v['mode']=='lookup']==group['subjects']
            seen={}
            for v in block['rows']:
                k=v['id'];mode=v['mode'];results.setdefault(k,{})
                assert mode not in results[k]
                results[k][mode]=v;all_trials.append(v)
                if mode!='change':
                    assert starts.setdefault((k,mode),v['calls'][0]['body'])==v['calls'][0]['body']
                if mode=='retention':
                    assert not v['actions']
                    val=other[k]['target'];has=True
                else:
                    c=subjects[k];j=c['target']if mode!='change'else 1-c['target']
                    assert v['requested']==j
                    if mode=='change':assert c['switch']
                    if mode!='change':seen[k]=set()if mode=='lookup'else {0,1}
                    val=c['values'][j]
                    for a in v['actions']:
                        if a['valid']:
                            idx=['search_notes','search_sources'].index(a['name'])
                            assert a['receipt']==c['records'][idx];seen[k].add(idx)
                    has=j in seen[k]
                success=has and norm(v['answer'])==norm(val)and v['stop']=='stop'
                assert v['received']==has and v['exact']==success and v['direct']==(success and not v['actions'])
        assert len(all_trials)==224
        for k,c in subjects.items():
            assert set(results[k])=={'lookup','target-first','target-last'}|({'change'}if c['switch']else set())
        def score(rows):
            rs=list(rows)
            return dict(n=len(rs),immediate=sum(v['direct']for v in rs),exact=sum(v['exact']for v in rs),
                meaning=sum(v['meaning']for v in rs),right_tool=sum(v['first_right']for v in rs),
                target_seen=sum(v['received']for v in rs),rival_only=sum(v['rival_only']for v in rs),
                only_wrong_after_target=sum(v['rival_only']and v['received']and v['stop']=='stop'for v in rs),
                extra_round=sum(len(v['calls'])>1 for v in rs),operations=sum(len(v['actions'])for v in rs),
                lookup_again=sum(bool(v['actions'])for v in rs),invalid=sum(not a['valid']for v in rs for a in v['actions']),
                wall=sum(v['seconds']for v in rs),requests=sum(len(v['calls'])for v in rs),
                generated=sum(c['completion']for v in rs for c in v['calls']),stops=dict(collections.Counter(v['stop']for v in rs)))
        sums={key:score(v for v in all_trials if v['mode']==key)for key in ['lookup','change','target-first','target-last','retention']}
        for j,label in enumerate(['local','public']):
            sums[label]=score(results[k]['lookup']for k,c in subjects.items()if c['target']==j)
        pair={}
        for k in subjects:
            item=results[k];a=item['target-first'];b=item['target-last'];l=item['lookup']
            pair[k]=dict(both_direct=a['direct']and b['direct'],both_any=a['exact']and b['exact'],both_meaning=a['meaning']and b['meaning'],
              position_sensitive=a['direct']!=b['direct'],rival_won_after_right=a['rival_only']and a['stop']=='stop',
              followed_second=a['rival_only']and b['exact'],lookup=l['exact'],right_tool=l['first_right'],
              looked_outside=bool(l['requested']==0 and any(q['name']=='search_sources'for q in l['actions'])),
              change='change'in item and l['exact']and item['change']['exact'])
        table[tag]=pair
        sums['paired']={k:sum(r[k]for r in pair.values())for k in next(iter(pair.values()))}
        sums['all']=score(all_trials)
        stats[tag]=sums
    assert len(masks)==1 and len(starts)==208
    differences={}
    for a,b in [('r3','r4'),('upper','r4'),('r3','upper')]:
        for metric in ['both_direct','both_any','lookup','right_tool']:
            d={k:int(table[b][k][metric])-int(table[a][k][metric])for k in subjects}
            differences[a+'_'+b+'_'+metric]=compare(d,subjects,primary=(a,b,metric)==('r3','r4','both_direct'))
    return dict(subjects=64,independent_initial_requests=len(starts),trials=records,engine_requests_with_primers=total,
       totals=stats,flags=table,differences=differences,scope='Primary paired unit is a subject. Pass only if both orderings received a correct immediate response. Topic-level intervals use eight topic clusters. This is a constructed sample with shared templates. The conditional binomial test is two-sided on the primary discordances only. No deployment or parity claim.')
if __name__=='__main__':
    from base28 import OUT,save
    z=aggregate(OUT);save(OUT/'results.json',z)
    for a,x in z['totals'].items():print(a,x['paired'],x['lookup']['exact'],x['retention']['exact'])
    print(z['differences']['r3_r4_both_direct'])
