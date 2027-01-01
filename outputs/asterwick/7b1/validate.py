"""Offline verification of anonymous examples and receipts. Python 3.10+, no packages."""
import sys,re
from pathlib import Path
p=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(p))
from matched import read,digest,tasks,order,packet,metrics
from format_rule import exact_output
from collections import Counter

def need(ok,why):
    if not ok:raise ValueError(why)
def validate():
    group=read('classification.json')['groups']
    for g,(old,first) in zip(group,[(11,24),(9,20),(12,20)],strict=True):
        items=g['items']
        need(len(items)==24 and len({r['prompt']for r in items})==24,'duplicate items')
        need(all(sorted(r['exact']for r in items if r['pair']==pair)==[False,True]
                 for pair in {r['pair']for r in items}),'unpaired')
        for tag,n in [('before',old),('first',first),('replay',24)]:
            need(sum(r[tag]==r['exact']for r in items)==n,'advice '+tag)
        need(all(exact_output(r['prompt'])==r['replay']for r in items),'final rule replay')
    controls=read('checks.json')
    need([controls[t]['pass']for t in ('before','now')]==[66,80],'hook scores')
    need(controls['now']['counts']['defect_note']==28 and controls['now']['counts']['stop_block']==3,'recovery')
    renders=read('render.json')
    need([r['build']for r in renders]==['before','first','final'],'render list')
    for r in renders:
        baseline=r['build']=='before'
        need(r['reloaded']==1 and r['reloaded_notes']==int(not baseline),'reload')
        need(len(r['results'])==5,'five chats')
        for i,item in enumerate(r['results']):
            need(item['answers']==1+int(baseline and i<3),'full completions')
            need(item['rendered_notes']==int(not baseline and i<3),'notes')
            need(item['body'].count('Asterwick · Source check')==item['rendered_notes'],'note vs recorded text')
        need(r['results'][-1]['body']=='417','strict answer')
    byid={a['id']:a for a in tasks()}
    rows=read('outputs.json')
    need(len(rows)==42 and len({(a['arm'],a['id'])for a in rows})==42,'contrasts')
    need([(a['id'],a['arm'])for a in rows[:24]]==[(t['id'],k)for t,k in order()],'first sequence')
    for r in rows:
        t=byid[r['id']]
        follow=r['arm']in ('adjusted','minimal')
        req=packet(t,r['arm']if not follow else 'new')
        if follow:
            req['messages'][1]['content']=t['question']+'\n\nApplication guidance: '+read('followup.json')[r['id']][r['arm']]
        need(digest(req)==r['request'],'request hash')
        need(r['metrics']==metrics(t,r['answer'],r['finish']),'score')
        need(r['finish']in ['stop','length']and r['cached']<=r['prompt'] and r['wall_ms']>0 and
             0<r['generated']<=req['max_tokens'],'receipt')
    for tag,n in [('old',4),('new',6)]:
        compact=[r for r in rows if r['arm']==tag and byid[r['id']]['compact']]
        need(sum(r['answer'].strip().lower().rstrip('.')==byid[r['id']]['key'].lower() for r in compact)==n,'usable short')
        need(sum(r['metrics']['strict']for r in compact)==4,'literal score')
    live=read('native.json')
    need([a['build'] for a in live]==['original','updated','proof','guide'],'native comparison')
    for a in live:
        need(all(x['model']=='qwen4-local' and x['completion_tokens']>0 for x in a['engine']),'live receipt')
        need(all(x['state']=='completed' for x in a['jobs']),'completion')
        if a['build']!='guide':
            need(a['jobs'][0]['exact'] and a['jobs'][1]['link'],'catalog')
    print('Verified communication study, 72 requests, 15 scripted and 11 model chat turns, 42 direct attempts.')
if __name__=='__main__':validate()
