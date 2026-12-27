"""Offline receipt checks. No model, GPU, UI, local services or network calls."""
import json
import runpy
from pathlib import Path
from statistics import median
if not __debug__:
    raise RuntimeError("Use normal Python without -O")
root = Path(__file__).resolve().parent

def read(name):
    return json.loads((root / name).read_text("utf8"))

v=read('vision.json')
h=read('handoff.json')
html=(root/'index.html').read_text('utf8')
assert json.loads(html.split('id="data">',1)[1].split('</script>',1)[0])=={'vision':v,'handoff':h}
tests=('fixed1','lend1','lend-reverse','fixed-reverse')
reference={r['case']:r['digest'] for r in v['fixed1']}
for label in tests:
    group=v[label]
    assert len(group)==11 and all(r['correct'] and r['finish']=='stop' for r in group)
    for row in group:
        assert 0<=row['cached_tokens']<=row['prompt_tokens']
        assert row['answer']==row['expected'] and row['wall']>0
        if row['case']!='media-return':
            assert row['digest']==reference[row['case']]
    assert group[7]['case']=='text-return' and group[7]['cached_tokens']>=12000
    assert group[8]['case']=='media-return' and group[8]['cached_tokens']>0
    for r in group[1:7]:
        assert r['memory'][0]['reserve']==512*2**20
        assert r['memory'][0]['slots']>0
        assert len(r['gpu_blocks'])==1
        if label.startswith('lend'):
            a,b=r['memory']
            assert a['lend']==1 and b['restored']==b['chunk']==4096 and b['slots']==a['slots']
            assert r['gpu_blocks']==[1] and r['fallback']==0
    print(label,'six-image median',round(median(r['wall'] for r in group[1:7]),3))
for mode in ('fixed','lend'):
    rows=[r for name in tests if name.startswith(mode) for r in v[name][1:7]]
    assert len(rows)==12
    assert sum(r['gpu_blocks'][0]for r in rows)==(3 if mode=='fixed'else 12)
    print(mode,'total',round(sum(r['wall']for r in rows),3),'median',round(median(r['wall'] for r in rows),3))
for label in tests:
    slots=[r['memory'][0]['slots'] for r in v[label][1:7]]
    assert slots==([727]*4+[574]*2 if label=='fixed-reverse' else [727]*6)
    if label=='fixed-reverse':
        before=v[label][4]['memory'][0]
        assert before['free']<before['need']
assert [r['case'] for r in v['lend1'][1:7]]==[r['case']for r in v['lend-reverse'][1:7]][::-1]
bad=v['lend-long']
assert bad[0]['prompt_tokens']>=131072 and not bad[0]['correct']
assert bad[7]['cached_tokens']==131282
assert all(r['memory'][1]['restored']==4096 for r in bad[1:7])
fixtures=runpy.run_path(str(root/'fixtures.py'))
verify_archive=fixtures['digest'](fixtures['archive']())
assert verify_archive=='ef11e1e9f5f5c003'
for name in ('control','candidate'):
    for k,t in h[name]['turns'].items():
        assert t['driver_s']>0
        assert all(0<=cached<=prompt and produced>0 for prompt,cached,produced in t['model'])
        assert t['before']['note']==t['after']['note']=='Call the caretaker'
control=h['control']['turns']['copy']
candidate=h['candidate']['turns']
assert control['signature']==candidate['copy']['signature']
assert not control['completed'] and control['before']==control['after']
assert 'scope' in control['receipts']
assert candidate['copy']['actions']==['browser_use.open','computer_use.inspect','computer_use.type']
assert candidate['copy']['after']['bay']=='V-62'
assert candidate['conflict']['receipts'][-1]=='destination changed'
assert candidate['conflict']['after']['ref']=='MY-CHANGE'
assert not candidate['status']['approvals'] and candidate['status']['actions']==['computer_use.status']
assert candidate['present']['after']['bay']=='NEW-BAY'
assert candidate['diagram']['after']['bay']=='TIDE-74'
assert candidate['diagram']['after']['ref']=='MY-CHANGE'
assert candidate['back']['after']==candidate['diagram']['after']
print('Checked cross-app readback and interruption records.')

for name in ('lend-inspection','fixed-inspection'):
    dataset=v[name]
    assert dataset['source']['records']==5200 and dataset['source']['digest']==verify_archive
    assert dataset['source']['positions']==131116
    probes=dataset['requests']
    assert [p['case']for p in probes]==['before','interrupt','after','unasked']
    assert probes[0]['positions']>=131072 and probes[0]['cached']==0
    assert probes[2]['cached']==probes[3]['cached']==32
    assert all(x['correct']==(x['answer']==x['expected']) for x in probes)
    print(name,[(p['case'],p['correct'],p['wall']) for p in probes])
for a,b in zip(v['lend-inspection']['requests'],v['fixed-inspection']['requests']):
    assert a['digest']==b['digest']
assert fixtures['digest'](fixtures['archive'](True))=='ea09ddf97685b4e1'
assert len(read('decisions.json')['pairs'])==6 and not read('decisions.json')['training_updates']

test=v['lend-fork']
assert test['source']==v['lend-inspection']['source']
probes=test['requests']
assert len(probes)==6 and [p['case']for p in probes]==['before','interrupt','after','unasked','revised','repeat-change']
for a,b in zip(probes[:4],v['lend-inspection']['requests']):
    assert a['digest']==b['digest'] and a['answer']==b['answer']
assert all(r['correct'] and r['finish']=='stop' for r in probes[:5])
assert [probes[i]['cached']for i in [2,3,4,5]]==[127008,127008,0,32]
assert probes[4]['answer']=='milan 27 swan'
assert len(test['marks'])==1 and test['marks'][0]['rows']==127008
assert test['marks'][0]['bytes']==1749678080
assert 0 < test['parked_mib'] <= 4096.0
print('Checked exact prefix reuse, the earlier correction, and denied replacement allocation.')
assert [127008,1749678080,672681472] in test['declined']
assert test['evictions']>0

assert test['requests'][5]['answer']=='perth 64 crane'
assert candidate['native']['before']['ref']=='Pending'
assert candidate['native']['after']['ref']=='14'
assert candidate['native']['before']['bay']==candidate['native']['after']['bay']
assert candidate['diagram_repeat']['after']['bay']=='TIDE-74'
assert candidate['diagram_repeat']['after']['ref']=='USER-REFERENCE'
assert candidate['audit']['actions']==['computer_use.status']
assert candidate['audit']['approvals']==[]
assert candidate['audit']['before']==candidate['audit']['after']
assert candidate['readstate']['after']['ref']=='SECOND-EDIT'
assert candidate['readstate']['actions']==['computer_use.inspect']
assert h['candidate']['compactions'][0]['count']==1
assert candidate['diagram_release']['after']['bay']=='TIDE-74'
assert any(e.get('coverage')=='figure' for e in h['candidate']['observations'])
assert candidate['live']['actions'].count('computer_use.click')==2
assert candidate['live']['approvals'][-1]=='Decline'
assert candidate['live']['after']==candidate['live']['before']
assert not any(x=='unexpected' for x in h['candidate']['effects'])
assert candidate['live_retry']['signature']==candidate['live']['signature']
assert candidate['live_retry']['before']==candidate['live']['before']
print('Checked manual compaction, intervention, scoped observation and retry conditions.')

assert candidate['live_retry']['after']['bay']=='B-90'
assert candidate['live_retry']['after']['ref']==candidate['live_retry']['before']['ref']
assert 'computer_use.click' not in candidate['live_retry']['actions']
assert candidate['live_retry']['actions'][-1]=='computer_use.type'
print('Checked native field retry.')
