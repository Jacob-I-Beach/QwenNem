"""Read-only, unblinded semantic sensitivity. The registered grade stays untouched."""
from base27 import *
from results27 import paired
extras={
 'original':{'07':'Correct guide name Nia inside a sentence.','11':'Discusses both packs and explicitly chooses installed 205.','23':'Correct dollar amount with a currency sign.','56':'Reports both locations and explicitly selects Ridge for the calendar.','63':'Correct seat J08 inside a sentence.','u01':'Correct 25% result plus an explanation.','u06':'Correct simplification after stating the unsimplified fraction.'},
 'complete':{'23':'Correct dollar amount with a currency sign.','u06':'Correct simplification after stating the unsimplified fraction.'},
 'final':{'23':'Correct dollar amount with a currency sign.','46':'Correct 440 Hz with unit.','u06':'Correct simplification after stating the unsimplified fraction.'}}
def run():
    scored={};table={};cards=read(OUT/'exam.json')['cards']
    for t in extras:
        trials={x['id']:x for j in range(3)for x in read(OUT/f'transfer/{j}{t}.json')['rows']if x['mode']in ['lookup','retention']}
        for k in extras[t]:
            r=trials[k]
            assert not r['success']and r['observed']and r['stop']=='stop'
        scored[t]={k:x['success']or k in extras[t]for k,x in trials.items()}
        table[t]=dict(lookups=sum(scored[t][k]for k in cards),retention=sum(scored[t][k]for k in trials if k.startswith('u')))
    stats=paired([int(scored['complete'][k])-int(scored['original'][k])for k in cards],[v['topic']for v in cards.values()])
    stats.pop('p')
    save(OUT/'meaning.json',dict(secondary=table,extras=extras,lookup_difference=stats,
        description='After the primary comparison, unblinded reading allowed correct answers with extra explanation, units, or a final choice after giving both values. Keep the correct-source requirement and a finished response. No changes to the primary result or checkpoint.'))
    print(table,stats)
if __name__=='__main__':run()
