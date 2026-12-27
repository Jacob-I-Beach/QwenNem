"""Handle timing separately from grading and preserve paired clocks and failure costs."""
from statistics import median
def total(r):
    requests=[u for item in r for u in item['usage']]
    prompt=sum(u['prompt_tokens']for u in requests)
    reused=sum(u['cached_tokens']for u in requests)
    output=sum(u['completion_tokens']for u in requests)
    prefill=sum(u['prefill_ms']for u in requests)
    decode=sum(u['decode_ms']for u in requests)
    return dict(count=len(r),time_ms=sum(x['ms']for x in r),prompt=prompt,reused=reused,generated=output,read_ms=round(prefill,2),decode_ms=round(decode,2),throughput=round(output*1000/decode,3))
def summarize(data):
    d={}
    by_arm={f'{arm}-{mode}':[v for v in data if v['arm']==arm and v['mode']==mode]for arm in ['base','active']for mode in ['direct','brief']}
    for label,items in by_arm.items():
        d[label]=total(items)
        if label.endswith('brief'):
            d[label]['usable_summaries']=sum(v['applied']for v in items)
            d[label]['brief_tokens']=sum(v['usage'][0]['completion_tokens']for v in items)
            d[label]['brief_caps']=sum(v['usage'][0]['finish']=='length' for v in items)
            d[label]['within_20_words']=sum(v['applied'] and len(v['brief'].split())<=20 for v in items)
    for mode in ['direct','brief','all']:
        sets=[[r for r in data if r['arm']==arm and (mode=='all'or r['mode']==mode)]for arm in ('base','active')]
        assert all(x['id']==y['id']and x['mode']==y['mode']for x,y in zip(*sets,strict=True))
        pairs=list(zip(*sets))
        diffs=[a['ms']-b['ms']for a,b in pairs]
        exclusive=[(a,b)for a,b in pairs if a['passed']and b['passed']]
        longest=max(range(len(diffs)),key=lambda i:abs(diffs[i]))
        rest=[v for j,v in enumerate(diffs)if j!=longest]
        d[mode]=dict(base=total(sets[0]),active=total(sets[1]),faster=sum(d>0 for d in diffs),median_saved_ms=median(diffs),
            max_abs_change=diffs[longest],longest_id=pairs[longest][0]['id'],longest_mode=pairs[longest][0]['mode'],saved_without_largest=sum(rest),
            both_pass=len(exclusive),both_time_ms=[sum(pair[i]['ms']for pair in exclusive)for i in (0,1)],
            both_generated=[sum(t['completion_tokens']for pair in exclusive for t in pair[i]['usage'])for i in (0,1)])
    return d
if __name__=='__main__':
    from local import *
    results=summarize(read(KIT/'observations.json'))
    write(KIT/'timing.json',results)
    for label in ('direct','brief','all'):print(label,results[label])
