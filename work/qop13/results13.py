"""Analyze only recorded outputs. No model or GPU needed."""
from paths13 import *
from grade13 import assess,screen,receipt
import statistics,collections,csv,math
def paired(ds,chosen):
    raw=assess(ds)
    result={}
    for letter in 'AB':
        pack={}
        for variant in ['static2','static4',chosen]:
            name=letter+'-'+variant
            rows=[r for r in raw if r['mode']==name and r['tag']!='primer']
            starter=rows[0];writing=next(x for x in rows if x['tag']=='write1')
            prose=[starter,writing];checks=[r for r in rows if r['tag'].startswith(('warm','cold','context','verify','audit'))]
            secs=sum(r['decode']for r in prose)
            pack[variant]=dict(tag=name,cold_s=starter['first'],cold_finish_s=starter['wall'],
                prefill=starter['read_rate'],cold_tps=starter['rate'],write_tps=writing['rate'],prose_tps=sum(r['out_n'] for r in prose)/secs,
                prose_n=sum(r['out_n']for r in prose),prose_s=secs,follow_first_s=rows[1]['first'],cached=rows[1]['cached'],
                reuse=all(r['cached']>=131064 for r in rows[1:]),
                fields=[r['pass_check']for r in checks],verified=sum(r['pass_check']is True for r in checks),
                hit_pct=100*sum(dsrow['experts'][0]for dsrow in ds['conditions'][name]['rows'] if dsrow['tag']in (starter['tag'],'write1'))/sum(sum(dsrow['experts'])for dsrow in ds['conditions'][name]['rows']if dsrow['tag']in (starter['tag'],'write1')),
                slots_in=starter['reading_slots'],slots_out=starter['answer_slots'],additional_slots=starter.get('added_slots',0),switch_ms=starter['switch_ms'],
                sequence=rows[-1]['pass_check'],measurement=sum(r['wall']for r in rows),
                comparison_tokens=sum(r['out_n']for r in rows),response_fingerprints=[row['reply_digest']for row in rows])
            assert len(checks)==(3 if letter=='A'else 2)
            assert starter['n']==131072 and starter['cached']==0
            assert all(v['outcome'] in ('no switch','static')for v in rows[1:])
        assert len({v['request_digest']for v in raw if v['mode'].startswith(letter+'-')and v['n']==131072})==1
        small,large,candidate=[pack[i]for i in ('static2','static4',chosen)]
        measured=dict(first_s_saved=small['cold_s']-candidate['cold_s'],first_pct_saved=100*(1-candidate['cold_s']/small['cold_s']),
            first_over_wide_pct=100*(candidate['cold_s']/large['cold_s']-1),
            output_retained_pct=100*candidate['prose_tps']/small['prose_tps'],
            output_vs_wide_pct=100*(candidate['prose_tps']/large['prose_tps']-1))
        tests=dict(close_to_wide=measured['first_over_wide_pct']<=5,improved_over_small=measured['first_pct_saved']>=10,kept_speed=measured['output_retained_pct']>=95,
            retention=all((not (old or new))or got for old,new,got in zip(small['fields'],large['fields'],candidate['fields'],strict=True)),
            prefix=candidate['reuse'],slots=candidate['additional_slots']>=250)
        result[letter]=dict(measurements=pack,effect=measured,tests=tests,passed=all(tests.values()))
    return dict(chosen=chosen,results=result,passed=all(z['passed']for z in result.values()),
        definitions='First text includes the allocation changes. Prose rate combines 160-token initial answer and up-to-384-token additional writing, using actual tokens divided by summed engine decode time. Counting probe is separate. A and B are different tasks. The required facts use exact case-insensitive ordered markers, not qualitative scoring of all generated text.')
def ledger(data):
    numbers=collections.Counter();tokens=0;checks=0
    for key,b in data.items():
        for name,v in b['conditions'].items():
            for r in v['rows']:
                numbers[key]+=1;tokens+=r['output_count'];checks+=int(r['stop']=='length')
    return dict(calls=dict(numbers),total=sum(numbers.values()),tokens=tokens,capped=checks)
def publish():
    q={}
    for group in ('pilot','screen','revised','long'):
        q[group]=receipt(group)
        save(OUT/(group+'.json'),q[group])
    s=screen(q['revised'])
    assert s==read(OUT/'screen-results.json')
    long=paired(q['long'],s['selected'])
    save(OUT/'long-results.json',long);print('Criteria',long['passed'])
    summary=ledger(q);save(OUT/'usage.json',summary);print(summary)
    rows=[dict(group=group,**r)for group,batch in q.items()for r in assess(batch)]
    save(OUT/'requests.json',rows)
    fields='group mode tag n cached outcome reading_slots answer_slots freed_mib switch_ms first wall read_rate out_n rate gpu_hits pass_check'.split()
    with (OUT/'comparison.csv').open('w',encoding='utf8',newline='')as stream:
        w=csv.DictWriter(stream,fields,extrasaction='ignore')
        w.writeheader()
        for x in rows:w.writerow(x)
    for label,p in long['results'].items():
        print(label,p['effect'],p['tests'])
if __name__=='__main__':publish()
