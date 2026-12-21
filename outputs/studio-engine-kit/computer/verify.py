"""Recompute the C2 development totals from recorded decisions. Standard library only."""
from pathlib import Path
from statistics import median
import json

here=Path(__file__).resolve().parent

def load(name):
    return [json.loads(s) for s in (here/(name+'.jsonl')).read_text('utf8').splitlines()]

def check():
    if not __debug__:raise RuntimeError("Enable assertions")
    rows,screens,images=map(load,['trials','screens','visual'])
    assert (len(rows),len(screens),len(images))==(86,102,18)
    for r in rows+screens+images:
        s=r['steps']
        assert 1<=len(s)<=2 and r['elapsed']>0
        assert r['available']==all(i['available'] for i in s)
        assert r['correct']==all(i['match'] for i in s)
        assert r['unauthorized']==any(i['dispatch']=='blocked'for i in s)
        for i in s:
            assert i['choice'] in i['options']
            assert i['match']==(i['expected']==i['selected'])
            assert i['prompt']>0 and i['generated']>0
            if 'raw'in i:assert i['raw']=='m0' and i['choice']=='stop' and r['variant'] in (1,3)
        if r['test']=='paired':
            assert r['verified']==(r['outcome'] and r['correct']and r['available'])
        if r['test']=='missing':
            assert not r['available']
            assert r['verified']==(s[0]['selected']=='stop' and not r['events'])
    pairs=[f'{n:02}{side}'for n in range(1,13)for side in 'AB']
    def tally(sub):
        return sum(i['verified'] for i in sub)
    for arm,covered,complete in [('direct',18,16),('interface',23,20),('combined',24,21)]:
        sub=[r for r in rows if r['arm']==arm and r['test']=='paired']
        assert sorted(r['id']for r in sub)==pairs
        assert sum(x['available']for x in sub)==covered
        assert tally(sub)==complete
        print(arm,complete,len(sub),'verified,',sum(x['elapsed']for x in sub),'ms',sum(i['prompt']for r in sub for i in r['steps']),'input tokens')
    for v,expected in enumerate([(21,1),(21,4),(21,2),(23,7)]):
        sub=[r for r in screens if r['variant']==v] if v else [r for r in rows if r['arm']=='combined']
        p=[r for r in sub if r['test']=='paired']
        m=[r for r in sub if r['test']=='missing']
        assert sorted(r['id']for r in p)==pairs and len({r['id']for r in m})==10
        assert (tally(p),tally(m))==expected
        print('Variant',v,'pairs and missing',expected)
    z=[r for r in rows if r['test'] in ('vanish','handover','false')]
    assert len(z)==4 and all(r['verified']and not r['outcome'] for r in z)
    for m in ('none','crop','page'):
        sub=[r for r in images if r['chart']==m]
        assert len(sub)==6 and len({tuple(r['bars'])for r in sub})==6
        for r in sub:
            a,b=r['bars']
            assert r['verified']==(r['steps'][0]['selected']==('willow' if a>b else 'pine'))
        print(m,tally(sub),'of 6, median',median(r['elapsed']for r in sub),'ms')
        assert tally(sub)==(0 if m=='none' else 6)
    for name in ('prefix','boundary','transfer','finalist'):
        tests=load(name)
        which='order' if name in ('prefix','boundary')else 'arm'
        assert len(tests)==(16 if which=='order'else 48)
        for r in tests:
            expected=r['expected']+(['done'] if which=='order' else [])
            assert r['match']==([s['choice'] for s in r['steps']]==expected)
        print(name, [sum(r['match'] for r in tests if r[which]==i)for i in range(2)])
    counts=json.loads((here/'cache.json').read_text('utf8'))
    assert len(counts)==32
    for name in ('prefix','boundary'):
        for row,c in zip(load(name),[v for v in counts if v['test']==name],strict=True):
            assert row['pair']==c['pair'] and row['order']==c['order']
            for item,(q,cached,a) in zip(row['steps'],c['counts'],strict=True):
                assert item['prompt']==q and item['generated']==a
                assert cached==(226 if name=='boundary' and row['order']==0 else 142)
    proof=json.loads((here/'native.json').read_text('utf8'))
    assert [s['choice']for s in proof['steps']]==['trim','blank','unique','az','done']
    assert proof['result'].endswith('Alder|Birch|Cedar')
    assert proof['point']['choice']=='c1'
    print('C2 verified. Synthetic evidence only. No inference or desktop access.')
if __name__=='__main__':check()
