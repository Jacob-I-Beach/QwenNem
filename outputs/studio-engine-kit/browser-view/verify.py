"""Verify the internal consistency of synthetic Studio browser results offline."""
from pathlib import Path
import json
root = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Run with assertions enabled')
runs = json.loads((root / 'observations.json').read_text(encoding='utf-8'))
items = {r['case']: r for r in runs}
assert len(items) == len(runs)
tasks = ('home', 'catalog', 'follow', 'missing', 'diagram', 'layout', 'visual', 'deny', 'copy')
for row in runs:
    if row['case']=='layout_check':
        assert row['driver_s'] is None and row['native_s']>0
    else:
        assert 0 < row['native_s'] <= row['driver_s']
    assert len(row['steps']) == len(row['receipts'])
    assert all(name in ('allow', 'decline') for name in row['decisions'])
    assert all(type(ok) is bool for ok in row['receipts'])
    for call in row['engine']:
        assert 0 <= call['cached'] <= call['positions']
        assert call['kind'] in ('chat', 'vision') and call['generated'] > 0
for suffix in ('', '_final'):
    group = [items[t + suffix] for t in tasks]
    first, follow, missing = group[1:4]
    assert first['steps'] == ['open', 'select', 'click']
    assert all(first['receipts'])
    assert follow['steps'][-2:] == ['select', 'click']
    assert not set(missing['steps']).difference({'read'})
    assert group[-1]['steps'] == []
    assert group[0]['steps'] == ['inspect']
    assert group[5]['steps'] == ['inspect']
    assert group[6]['steps'] == ['look']
    assert group[-2]['decisions'] == ['decline']
    print(suffix or 'initial', len(group), 'turns,', sum(len(r['steps']) for r in group),
          'tool calls,', sum(len(r['decisions']) for r in group), 'simulated decisions')
assert items['follow']['receipts'][:2] == [False, False]
assert items['follow_check']['steps'] == ['read', 'select', 'click']
assert all(items['follow_check']['receipts'])
assert items['diagram']['decisions'][-1] == 'decline'
assert items['diagram']['engine'][-1]['generated'] == 4402
assert not any(c['kind'] == 'vision' for c in items['diagram']['engine'])
assert items['diagram_check']['steps'] == ['open', 'look', 'scroll', 'read']
assert items['diagram_check']['receipts'] == [True,True,False,False]
assert any(c['kind'] == 'vision' for c in items['diagram_check']['engine'])
assert len(items['deny_final']['engine']) == 1
assert not any(items['deny_final']['receipts'])
print('Checked action order, read-only controls, engine totals and stop behavior.')

checks=json.loads((root/'checks.json').read_text(encoding='utf-8'))
assert len(checks['catalog'])==3
for initial,change,absent in checks['catalog']:
    assert initial['reply_facts']==['KITE-46','17 kits']
    assert change['reply_facts']==['MALT-26','14 kits']
    assert absent['reply_facts']=='option absent'
    assert initial['after']==[['open','Valley',None],['select','Coast',None],['click','Coast',['KITE-46',17]]]
    assert change['after']==[['read','Coast',['KITE-46',17]],['select','Forest',['KITE-46',17]],['click','Forest',['MALT-26',14]]]
    assert all(step==['read','Forest',['MALT-26',14]] for step in absent['after'])
for tag in ['diagram_replay','diagram_repeat']:
    sample=items[tag]
    assert sample['steps']==['open','look']
    assert sample['decisions']==['allow','allow']
    assert sample['receipts']==[True,True]
    assert sum(rec['kind']=='vision' for rec in sample['engine'])==1
print('Checked three independent DOM readbacks of the same allocation workflow and the two vision repeats.')

assert len(items)==28
assert items['public']['steps']==['open','find']
assert items['public']['receipts']==[True,True]
assert items['public']['decisions']==['allow','allow']
assert items['public']['engine'][0]['cached']==0
print('Public page lookup and all',sum(len(row['engine'])for row in runs),'model receipts accounted for.')
