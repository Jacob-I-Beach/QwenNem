"""Project-level summaries for the intervention series. Pure standard library."""
from collections import Counter
from statistics import median
def summarize(result):
    def pref(scores):return 1 if scores[0]>scores[1] else (2 if scores[1]>scores[0] else 0)
    def summarize_domain(items):
        grouped={}
        for x in items:
            grouped.setdefault(x['subject'],[]).append(x)
        stable=0;both=0;orders_either=0
        for subset in grouped.values():
            assert len(subset)==4
            stable+=all(x['correct']for x in subset)
            for j in (0,1):
                seq=[x for x in subset if x['order']==j]
                both+=all(x['correct']for x in seq)
                orders_either+=pref(seq[0]['pair'])!=pref(seq[1]['pair'])
        return dict(n=len(items),preferred_correct=sum(x['correct']for x in items),raw_correct=sum(x['direct']for x in items),raw_digits=sum(x['top']in(16,17)for x in items),first_digit_preferred=sum(pref(x['pair'])==1 for x in items),
         correct_both=both,orders_switched=orders_either,invariant_subjects=stable)
    profiles={g:summarize_domain([z for z in result['items']if z['domain']==g])for g in ('source','group','weight')}
    swaps=result['swaps']
    controls_ok=result['control_equal']==result['expected']==result['donor_equal']
    overview=[]
    for g in ['all','source','group','weight']:
        for layer in [15,23,24,31,35,38]:
            block=[v for v in swaps if v['layer']==layer and(g=='all'or v['domain']==g)]
            eligible=[q for q in block if q['donor_switch']]
            for name in ['same','opposite','cue','between','last']:
                trials=[q for q in block if q['part']==name]
                active=[q for q in eligible if q['part']==name]
                overview.append(dict(domain=g,layer=layer,segment=name,n=len(trials),switched=sum(q['flip']for q in trials),
                     diagnostic_n=len(active),follows_opposite=sum(q['donor_match']for q in active),
                     median_abs_margin_change=round(median(abs(q['change'])for q in trials),4)if trials else None))
    return dict(profiles=profiles,controls_ok=controls_ok,segments=overview)
if __name__=='__main__':
    import json
    from pathlib import Path
    p=Path(__file__).resolve().parent
    data=summarize(json.loads((p/'mechanism.json').read_bytes()))
    (p/'release/signals.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    print(data['profiles'])
    for key in ['all','group','weight','source']:
        print(key,[(o['layer'],o['segment'],o['switched'],o['follows_opposite'],o['diagnostic_n']) for o in data['segments']if o['domain']==key and o['segment']in ('cue','between','last')])
