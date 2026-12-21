"""Optional replay of recorded choices against synthetic UI. Requires Playwright + Chromium."""
import json
from pathlib import Path
from pair_lab import chromium, run

def replay():
    folder=Path(__file__).resolve().parent
    count=0
    with chromium() as browser:
        for data in ('trials','screens','visual'):
            for line in (folder/(data+'.jsonl')).read_text('utf8').splitlines():
                r=json.loads(line)
                steps=iter(r['steps'])
                def recorded(goal,view,menu,**kw):
                    step=next(steps)
                    assert goal==r['request'] and view==step['observation'] and menu==step['options']
                    assert step['choice'] in menu
                    return dict(choice=step['choice'],ms=0)
                x=run(browser,recorded,int(r['id'][:2]),r['id'][2]=='B',r['arm'],r['seed'],
                      '' if r['test']=='paired'else r['test'],r['chart']or'crop',r.get('bars',(147,64)))
                for field in ('correct','verified','available','events','outcome','storage','unauthorized','unintended'):
                    assert x[field]==r[field],(field,r['id'],r['test'])
                for a,b in zip(x['steps'],r['steps'],strict=True):
                    for field in ('expected','match','dispatch','selected','channel'):
                        assert a[field]==b[field]
                count+=1
    print(count,'browser states reproduced with recorded choices. No model called.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError("Run with assertions enabled")
    replay()
