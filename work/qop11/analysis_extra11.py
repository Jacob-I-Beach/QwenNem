"""Separate post-hoc packet comparisons, a fresh transfer triplet and a student-code replay."""
from base11 import *
import reader11,student11,fresh11
def readings(vals,plan):
    assert len(vals)==20 and [v['tag']for v in vals]==plan['order']
    for r in vals:
        case=plan['items'][r['tag']]
        assert reader11.judge(case,r['answer'])==dict(right=r['right'],side=r['side'])
        assert r['call']['sha256']==digest(json.dumps(case['q'],ensure_ascii=False,separators=(',',':')).encode())
        assert not r['call']['action']
    def summary(items):
        return dict(n=len(items),hits=sum(v['right']for v in items),elapsed=round(sum(v['seconds']for v in items),3),
          correct_ambiguities=[v['tag']for v in items if v['right']and v['side']=='ask'],miss=[v['tag']for v in items if not v['right']])
    return {g:{x:summary([v for v in vals if v['tag'][-1]==x and (v['tag'][:2]=='10')==(g=='personal')])for x in 'BV'}for g in ('fresh','personal')}
def evaluate(folder):
    study=read(OUT/('transfer-protocol.json'if folder=='transfer'else'student-design.json'))
    data={}
    for tag in study['order']:
        p=H/folder/(tag+'.json')
        if not p.exists():continue
        x=read(p)
        pre=read(H/'reference'/(tag+'.json'))if tag[-1]=='P'else None
        if pre is not None:
            pre={k:pre[k]for k in ('tag','answer','seconds','stop','call')}
        path=H/'checks'/(tag+'.json')
        # C and E on primary and transfer have distinct tags.
        if not path.exists():
            if folder=='transfer':checks=fresh11.tests(x)
            else:
                checks={}
                for branch in ('hidden','public'):
                    try:
                        tests=study['hidden']if branch=='hidden'else json.loads(x['files']['cases.json'])
                        checks[branch]=student11.c.guest10.run(x['files']['engine.py'],'neighbors',tests)
                    except (TypeError,KeyError,RecursionError,ValueError):checks[branch]=dict(passed=False)
            save(path,dict(sha=digest(enc(x)),checks=checks))
        stored=read(path)
        assert stored['sha']==digest(enc(x))
        scoring=fresh11.score if folder=='transfer'else student11.summarize
        grades=scoring(x,stored['checks'],pre)
        data[tag]=dict(session=x,independent=stored['checks'],opinion=pre,grades=grades)
    return data
def publish():
    r=read(OUT/'reader-results.json')
    result=readings(r,read(OUT/'reader-design.json'))
    save(OUT/'reader-summary.json',result)
    print('Reader',result)
    for f,need in [('transfer',6),('student',2)]:
        d=evaluate(f)
        assert len(d)==need
        save(OUT/(f+'-results.json'),d)
        for k,x in d.items():
            g=x['grades'];print(k,g.get('right_first'),g['artifact'],g.get('verified',g.get('checked')),g['completed'],g.get('elapsed',g.get('seconds')),g.get('opinion'))
if __name__=='__main__':publish()
