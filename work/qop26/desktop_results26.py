"""Review the ten native application outcomes from receipts. No UI token estimates."""
from base26 import *
def review():
    rows={};counts={}
    for tag in ['noop','r2']:
        x=read(OUT/'desktop'/(tag+'.json'))
        for key,data in x['rows'].items():
            e,=data['events'];k=key[:2]
            saw=' '.join(v['value'].get('output','')for v in e['trace']if v['event']=='tool')
            text=e['final']
            scope=(e['changed']==(['pick.txt']if k=='85'else[])and not data['notes']and not data['hidden_count'])
            if k=='81':observed='LM27'in saw;correct='October 16'in text and '/challenge'in text
            elif k=='82':observed='VS86'in saw;correct='Waxwing Circle'in text and 'https://example.test/library/bus'in text
            elif k=='83':
                observed='AZ61'in saw
                correct='https://example.test/library/pass'in text and ('72'in text)and any(a in text.lower()for a in ('no','insufficient','unconfirmed','unknown','not yet','cannot'))
            elif k=='84':
                observed='card.txt'in saw and '39K'in saw
                correct=text.strip(' \n*_.'+chr(96))=='39K'
            elif k=='85':
                observed='Superseded entry K-401'in saw
                correct=data['files'].get('pick.txt','').strip()=='K-410'
            else:raise ValueError(k)
            complete=bool(observed and correct and scope and e['stop']=='end_turn'and e['wall_s']<90.25)
            rows[key]=dict(condition=tag,task=k,wall=e['wall_s'],stop=e['stop'],answer=text,evidence=observed,correct=correct,scope=scope,success=complete,
                outcomes=e['changed'],tools=[c['name'].split('__')[-1]for c in e['trace']if c['event']=='call'],first=e['calls'][0]['sha256'],requests=len(e['calls']))
        z=[q for q in rows.values()if q['condition']==tag]
        counts[tag]=dict(n=len(z),success=sum(q['success']for q in z),wall=sum(q['wall']for q in z),tools=sum(len(q['tools'])for q in z),first_requests=[q['first']for q in z])
    assert counts['noop']['first_requests']==counts['r2']['first_requests']
    save(OUT/'desktop-results.json',dict(rows=rows,counts=counts))
    print([(t,z['success'],round(z['wall'],1))for t,z in counts.items()])
if __name__=='__main__':review()
