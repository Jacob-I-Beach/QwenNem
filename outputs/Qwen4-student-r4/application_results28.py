"""Use observed read receipts, not prediction text, to measure repeated source accesses."""
from pathlib import Path
import json, math
def evidence(root):
    read=lambda f:json.loads((root/f).read_bytes())
    out={}
    for tag in ['r3','r4']:
        d=read(f'desktop/{tag}.json');summary={}
        for k,v in d['rows'].items():
            e=v['events'][0];h=e['trace'];calls=e['calls'];ordinary=[q for q in calls if q['phase']=='ordinary']
            visited=[];ids=[];rounds=[];pending=False
            for item in h:
                if item['event']=='call':
                    if not pending:rounds.append([])
                    pending=True
                    rounds[-1].append(item['name'].split('__')[-1])
                if item['event']!='tool':continue
                pending=False
                if item['name'].split('__')[-1]!='read_source':continue
                try:q=json.loads(item.get('value',{}).get('output',''))
                except (TypeError,ValueError):continue
                if not(q.get('url')and q.get('passages')):continue
                visited.append([q['url'],q['passages']])
                ids.append(len(rounds)-1)
            n=len(visited)
            aligned=len(rounds)==sum(q.get('finish')=='tool_calls'for q in ordinary)
            high_bound=None
            if ids and aligned and ids[0]+1<len(ordinary):high_bound=ordinary[ids[0]+1]['start_s']
            summary[k]=dict(requests=len(calls),ordinary=len(ordinary),helpers=len(calls)-len(ordinary),
                helper_request_seconds=math.fsum(q['end_s']-q['start_s']for q in calls if q['phase']=='auxiliary'),
                elapsed=e['wall_s'],groups=rounds,aligned=aligned,first_page_received_before_s=high_bound,
                page_reads=n,repeated_page_passages=n-len({json.dumps(a,sort_keys=True)for a in visited}))
        out[tag]=dict(jobs=summary,parser_rows=len(d['channel']),requests=len(d['usage']),
             drafts=sum(v['draft_open']for v in d['channel']),different=sum(not v['same']for v in d['channel']),
             unclosed=sum(v['visible_open']>v['visible_close']for v in d['channel']),
             seconds=math.fsum(v['elapsed']for v in summary.values()),repeated=sum(v['repeated_page_passages']for v in summary.values()))
    return dict(variants=out,method='Group adjacent tool declarations until a result arrives. Use the next model request start as an upper bound on the time the first retrieved passage reached the agent when call groups align. A repeated URL with identical passages is a duplicate observation. It need not be an identical full request or pure wasted time. This is a descriptive measure.')
if __name__=='__main__':
    from base28 import OUT,save
    data=evidence(OUT);save(OUT/'app-reads.json',data)
    for t,x in data['variants'].items():print(t,{k:v for k,v in x.items()if k!='jobs'})
