"""Replay line-level inspection of the four crossed server configurations."""
from pathlib import Path
import json
def results(root):
    get=lambda f:json.loads((root/f).read_bytes())
    p=get('draft-plan.json')
    base={v['id']:v for i in range(3)for v in get(f'transfer/{i}upper.json')['rows']if v['mode']=='lookup'}
    masks={};replay={};logs={}
    for arm,n in p['schedule']:
        name=arm+str(n)
        data=get(f'draft-final/{name}.json');cfg=data['config']
        assert cfg['mtp']==n and cfg['slots']==940+23*n and cfg['policy']['frozen']and cfg['variant']=='upper'
        assert int(data['mask'][:2560],16).bit_count()==940 and len(data['mask'])==2560+64*n
        assert masks.setdefault(arm,data['mask'][:2560])==data['mask'][:2560]
        assert cfg['engine']==get('r4draft-build.json')['digest']
        if name=='numbers1':
            assert data['mask']==get('transfer/0upper.json')['mask']
            pilot=get('draft/numbers1.json')
            assert all(a[k]==b[k]for a,b in zip(pilot['rows'],data['rows'],strict=True)for k in ['calls','answer','stop','actions'])
        assert [v['id']for v in data['rows']]==p['inputs']
        assert cfg['flags_checked']['--mtp']==str(n)and cfg['separate_channels']
        assert len(data['channel'])==len(data['records'])==len(data['usage'])==sum(len(v['calls'])for v in data['rows'])+1
        stats=[]
        for v in data['rows']:
            other=base[v['id']]
            assert other['calls'][0]['body']==v['calls'][0]['body']
            stats.append(dict(id=v['id'],outcome=v['exact'],first=v['first'],unfinished='<tool_call>'in v['answer'],
               same=all(other[d]==v[d]for d in ['answer','calls','actions','stop'])))
        logs[name]=stats
        replay[name]=stats[0]
    assert masks['numbers']==get('transfer/0upper.json')['mask'][:2560]and masks['numbers']!=masks['story']
    return dict(case04=replay,outcomes=logs,interpretation='One exposed failure of the upper-only update. A comparison of numerical execution settings on this PC. Other projects, devices and unaffected calls may behave differently.')
if __name__=='__main__':
    from base28 import OUT,save
    x=results(OUT);save(OUT/'draft-results.json',x);print(x['case04'])
