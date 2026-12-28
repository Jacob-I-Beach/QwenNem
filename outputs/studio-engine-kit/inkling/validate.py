"""Offline review of recorded answers. No network, inference or app installation."""
from pathlib import Path
import json,hashlib,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import questions, grades
def read(n):
    return json.loads((here/(n+'.json')).read_bytes())
def check():
    questions.validate()
    assert questions.protocol()==read('protocol')
    assert hashlib.sha256((here/'protocol.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='af2444d60a6d2f9bdb8becb11306e3e5607a4f5cf2c38afcddfc4313a79e3809'
    arms=read('attempts')
    votes=read('reviews')
    hw=read('hardware')
    pins=read('pins')
    assert set(hw)==set(arms)=={'stock','edited','reference'}
    assert set(pins)=={'control','paired','vision'}
    assert pins['control']['bytes']==pins['paired']['bytes']==17627940768
    assert pins['control']['sha256']!=pins['paired']['sha256']
    assert len({r['engine'] for r in hw.values()})==1
    seen=set()
    for name,rows in arms.items():
        assert hw[name]['context']==65536
        variant={'stock':'control','edited':'paired','reference':'qwen'}[name]
        assert hw[name]['variant']==variant
        if name!='reference':
            assert hw[name]['verified']==pins[variant]['sha256']
        assert [r['id'] for r in rows]==[r['id'] for r in questions.jobs]
        for r in rows:
            assert 0<r['ms'] and 0<len(r['usage'])<=3
            assert all(u['input']>=u['cached']>=0 and u['output']>0 for u in r['usage'])
            assert r['finish']==r['usage'][-1]['stop']
            for call in r['calls']:
                if call['ok']:
                    assert call['fn']=='read_bulletin'
                    assert call['receipt']==questions.NOTICES[call['key']]
            checks=grades.grade(r,votes)
            if grades.verify_body(grades.hooks[r['id']],r['answer']) is None:seen.add(checks['key'])
            assert all(r[k]==v for k,v in checks.items()),(name,r['id'])
    assert set(votes)==seen
    assert read('totals')==grades.summarize(arms)
    supplemental=read('diagnostics')
    for key,success in [('stock',4),('edited',3)]:
        items=supplemental[key]
        assert [t['case'] for t in items]==['labels','labels','constraint','sqlcount']
        assert sum(t['delivered'] for t in items)==success
        assert all(0<t['out']<=t['limit'] and t['ms']>0 for t in items)
    check=read('switch')
    assert check['same_chat'] and len(check['turns'])>=3
    for row,alias,codes in zip(check['turns'],
            ['inkling2-mini-local','qwen4-local','inkling2-mini-local','inkling2-mini-local','inkling2-mini-local'],
            [['COPPER-73'],['COPPER-73'],['COPPER-73','MINT-28'],['MINT-28'],['COPPER-73']]):
        assert row['state']=='completed' and row['seconds']>0
        assert all(t in row['answer']for t in codes)
        assert row['requests'] and all(u['model']==alias and u['prompt']>=u['cached'] for u in row['requests'])
    for a,b in [('stock','edited'),('reference','edited')]:
        for metric in ['core','pass90']:
            wins=[y['id']for x,y in zip(arms[a],arms[b])if y[metric]and not x[metric]]
            losses=[x['id']for x,y in zip(arms[a],arms[b])if x[metric]and not y[metric]]
            print(b,'against',a,metric,'gained',wins,'lost',losses)
    print('Verified 72 first attempts,',sum(len(r['usage']) for rows in arms.values()for r in rows),'calls and',len(seen),'distinct answer judgments.')
if __name__=='__main__':check()
