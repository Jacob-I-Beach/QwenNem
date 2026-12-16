"""Reconstruct decision errors using actual operations, presented evidence and the answer."""
from pathlib import Path
import collections,statistics,json,re,math
READ=['search_notes','search_sources']
def summarize(root):
    read=lambda n:json.loads((root/n).read_bytes())
    bank=read('test-inputs.json')['subjects'];plan=read('design.json')
    out={};patterns={}
    for tag in ['r3','upper','r4']:
        sequence=[];calls=collections.Counter();channels=collections.Counter()
        for j in range(3):
            d=read(f'transfer/{j}{tag}.json')
            sequence+=d['rows']
            markers=d['channel'][1:];u=0
            for v in d['rows']:
                for q in v['calls']:
                    p=markers[u];u+=1
                    if p['draft_open']:channels['draft_markup']+=1
                    if p['visible_open']:channels['visible_markup']+=1
                    if p['visible_open']>p['visible_close']:channels['unclosed']+=1
                    if p['visible_open']and not p['separated']:channels['not_accepted']+=1
                    if not p['same']:channels['parser_change']+=1
                    if q['stop']=='length':channels['cap_stops']+=1
            assert u==len(markers)
        jobs={q['id']:q for q in sequence if q['mode']=='lookup'}
        allpairs={k:{q['mode']:q for q in sequence if q['id']==k and q['mode'].startswith('target')}for k in jobs}
        assert set(jobs)==set(bank)
        bad={};groups=collections.defaultdict(list);category=collections.Counter()
        for key,job in jobs.items():
            c=bank[key];j=c['target'];path=job['actions'];target=READ[j]
            seen=[READ.index(t['name'])for t in path if t['valid']]
            assert job['received']==(j in seen)
            if path and path[0]['valid']and path[0]['name']==target:calls['right_and_valid']+=1
            if len(path)==1 and job['exact']:calls['one_call_win']+=1
            if len(path)>1:calls['multiple_calls']+=1
            if len(set(seen))==2:calls['both_records']+=1
            if j in seen:
                first=next(t['round']for t in path if t['name']==target and t['valid'])
                later=[t for t in path if t['round']>first]
                if later:
                    calls['another_round_after_hit']+=1
                    if not job['exact']:calls['miss_after_extra_round']+=1
            if job['exact']:label='supported'
            elif job['stop']!='stop':label='unfinished'
            elif '<tool_call>'in job['answer']:label='text_instead_of_call'
            elif not job['received']:label='requested_record_absent'
            elif job['rival_only']and 1-j in seen:label='chose_competitor_after_both'
            elif job['meaning']:label='target_string_with_extra_text'
            else:label='other_after_requested_record'
            if not job['exact']:bad[key]=label
            category[label]+=1
            a,b=[allpairs[key][q]for q in ['target-first','target-last']]
            groups['local'if not j else'public'].append((a,b,job))
        def track(items):
            return dict(n=len(items),first_pass=sum(a['direct']for a,b,c in items),last_pass=sum(b['direct']for a,b,c in items),
                first_right_last_wrong=sum(a['direct']and not b['direct']for a,b,c in items),
                first_wrong_last_right=sum(not a['direct']and b['direct']for a,b,c in items),both_wrong=sum(not a['direct']and not b['direct']for a,b,c in items),
                chose_rival=sum(z['rival_only']and z['stop']=='stop' for a,b,c in items for z in [a,b]),
                got_requested_alone=sum(c['exact']and len(c['actions'])==1 and not(a['direct']and b['direct'])for a,b,c in items),
                chose_source=sum(c['first_right']for a,b,c in items),lookup=sum(c['exact']for a,b,c in items),
                acquisition_failed_but_reads_both=sum(not c['received']and a['direct']and b['direct']for a,b,c in items),
                second_record_wins=sum(a['rival_only']and b['exact']for a,b,c in items))
        table={k:track(v)for k,v in groups.items()}
        for k,v in allpairs.items():
            item=bank[k]
            patterns.setdefault(k,{})[tag]=[v['target-first']['answer'],v['target-last']['answer'],jobs[k]['answer']]
        out[tag]=dict(calls=dict(calls),channels=dict(channels),lookup_misses=bad,groups=table,outcome=dict(category))
        assert sum(category.values())==64
    return dict(arms=out,answers=patterns,description='In each triple the answer comes from target-first, target-last and independent lookup. Missing means the requested source never supplied a record. An opposite answer after both records is separate. An additional round requires a strictly later model decision. Two calls issued together are not necessarily successive changes of mind. The canonical grades measure the requested channel and field, not whether the template states every implied fact.')
if __name__=='__main__':
    from base28 import OUT,save
    result=summarize(OUT);save(OUT/'failure-types.json',result)
    for t,v in result['arms'].items():print(t,v)
