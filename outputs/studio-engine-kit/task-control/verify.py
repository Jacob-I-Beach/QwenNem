"""Offline verification of the recorded Studio C2.3 data. No app or model."""
from pathlib import Path
import json

root=Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Run without -O")
runs=json.loads((root/'turns.json').read_text(encoding='utf8'))
assert set(runs)=={'before','after','repeat'}
page=(root/'index.html').read_text(encoding='utf8')
embedded=json.loads(page.split('id="evidence">',1)[1].split('</script>',1)[0])
assert embedded==runs
main=['guide','route','change','absent']
for label,group in runs.items():
    for task in main:
        assert group[task]['prompt_digest']==runs['before'][task]['prompt_digest']
    for case,result in group.items():
        assert len(result['returned'])==len(result['calls'])
        assert 0<result['native_s']<=result['wall_s']
        assert result['model']
        for inp,hit,out,sec in result['model']:
            assert inp>=hit>=0 and out>0 and sec>=0
    assert group['warm']['calls']==[]
    def last(task):
        return group[task]['observed'][-1]['value']
    assert last('route')['result']=='Hill departure · 12:37 · platform 8'
    changed=group['change']['observed']
    old=next(e['value'] for e in changed if e['op']=='select')
    assert old['route']=='Orchard' and old['result'].startswith('Hill ')
    assert last('change')['result']=='Orchard departure · 17:46 · platform 9'
    assert last('change')['events']==['select-Hill','show-Hill','select-Orchard','show-Orchard']
    assert all(e['op']=='read' and e['value']['events']==last('change')['events'] for e in group['absent']['observed'])
    print(label,'matched',sum(len(group[t]['approvals'])for t in main),'decisions,',
          sum(len(group[t]['calls'])for t in main),'tool requests,',
          round(sum(group[t]['wall_s']for t in main),2),'seconds')
    if label=='before':
        continue
    assert not group['progress']['observed'] and not group['progress']['approvals']
    assert last('override')['route']=='Museum' and last('override')['result'].startswith('Orchard ')
    assert last('override')['manual'] and 'show-Museum' not in last('override')['events']
    assert last('resume')['events'].count('select-Museum')==last('resume')['events'].count('show-Museum')==1
    assert last('resume')['manual'] and last('resume')['result']=='Museum departure · 16:23 · platform 2'
    assert last('switch')==last('resume')
    assert group['deny']['approvals']==['Decline'] and not group['deny']['observed']
    assert len(group['deny']['model'])==1
assert runs['after']['change']['returned'][0] is False
print('Checked',sum(len(g) for g in runs.values()),'turns,',sum(len(r['model'])for g in runs.values()for r in g.values()),'local model requests and the offline replay.')
