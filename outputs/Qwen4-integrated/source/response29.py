"""Conservative accounting of controlled repeat cases. Keep separate from the original set."""
from base29 import *
from mask29 import facts
def run():
    base=read(OUT/'observations.json');jobs=read(OUT/'projects.json');rules=read(OUT/'criteria.json')
    out={};calls=[]
    for k in read(OUT/'followup-ids.json'):
        a=read(H/f'response/{k}C.json');original=base[k+'C']
        trajectory=facts(k,a,jobs,rules)
        updates=[];tele=[];before=True;matched=True
        for j,e in enumerate(a['events']):
            decisions=[v['policy']for v in e['views']if 'policy'in v]
            for i,choice in enumerate(decisions):
                if choice.get('restart'):updates.append([j,i]);before=False
                if before:
                    prior=original['telemetry']
                    if j>=len(prior)or i>=len(prior[j]['choices'])or choice['sent']!=prior[j]['choices'][i]['sent']:matched=False
            calls.extend(v['engine']for v in e['calls'])
            tele.append(dict(initial=e['calls'][0]['sha256'],choices=decisions,seconds=e['wall_s'],observed_calls=len(e['calls'])))
        out[k]=dict(attempt=trajectory,first_match=tele[0]['initial']==original['telemetry'][0]['initial'],prefix_equal=matched,
              extra_rounds=len(updates),starts=updates[:1],telemetry=tele)
    if out:assert calls==read(H/'follow-record.json')['usage']
    save(OUT/'followup.json',out)
    for k,v in out.items():
        print(k,'initial',v['first_match'],'prefix',v['prefix_equal'],'switches',v['extra_rounds'],v['starts'],round(sum(y['seconds']for y in v['telemetry']),1),
            [(q['stop'],q['answer'][:230],q['edits'])for q in v['attempt']['turns']])
if __name__=='__main__':run()
