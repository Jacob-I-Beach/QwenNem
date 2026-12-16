"""Observational checks of error type on the frozen primary data. No test-derived training examples admitted."""
from base27 import *
from course27 import options,NAMES
def assess():
    cards=read(OUT/'exam.json')['cards']
    by={}
    for tag in ['original','complete','final']:
        items=collections.defaultdict(dict)
        for f in (OUT/'transfer').glob('*'+tag+'.json'):
            for q in read(f)['rows']:
                if q['id']in cards:items[q['id']][q['mode']]=q
        assert len(items)==64
        cases={}
        for k,v in items.items():
            card=cards[k];q=v['lookup'];i=card['target'];target=NAMES[i];other=NAMES[1-i]
            successful=[a['operation']for a in q['actions']if a['valid']]
            first=successful[0]if successful else ''
            trailing=bool(successful and first==target and successful[-1]==other)
            same=bool(q['observed']and q['rival_only']and q['stop']=='stop')
            counts={}
            for a in q['actions']:
                counts[a['turn']]=counts.get(a['turn'],0)+1
            later=bool(trailing and len(counts)>1 and q['actions'][0]['turn']!=q['actions'][-1]['turn'])
            cases[k]=dict(correct_first_valid=first==target,rival_last_after_target=trailing,
                later_step=later,simultaneous_calls=any(n>1 for n in counts.values()),
                rival_after_successful_retrieval=same,rival_after_later_step=bool(same and later),
                both_plain_but_missed=all(v[z]['success']for z in ['local-first','public-first'])and not q['success'],
                live_but_not_both=q['success']and not all(v[z]['success']for z in ['local-first','public-first']),
                exact_first_response_correct=q['success']and len(q['actions'])==1,
                not_returned=not q['timely'])
        by[tag]=dict(cases=cases,summary={n:sum(v[n]for v in cases.values())for n in next(iter(cases.values()))})
        print(tag,by[tag]['summary'])
    save(OUT/'error-audit.json',dict(rows=by,scope='Exploratory after seeing the first two batches. A second tool use does not imply that it caused a mistake. Later means a different model round. A rival flag checks the completed answer for the competing value only.'))
if __name__=='__main__':assess()
