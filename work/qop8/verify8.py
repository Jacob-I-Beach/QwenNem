"""Independent consistency checks from exported receipts. Requires no network and no model, no file access to user projects."""
from base8 import *
import tests8,grade8,publish8,lessons8,transfer8,follow8,sys
def check():
    if not __debug__:raise RuntimeError('Enable Python assertions')
    if (ROOT/'hashes.json').is_file():
        items=read(ROOT/'hashes.json')
        assert all(sha(ROOT/k)==v for k,v in items.items())
        print('Hashes verified',len(items))
    plan=read(OUT/'design.json')
    assert tests8.checks()==plan['tests']
    assert all(sha(H/p)==h for p,h in plan['hashes'].items())
    assert sha(ROOT/'work/qop7/coach.py')==plan['earlier']
    prot=read(OUT/'protocol.json')
    assert prot['tasks']==grade8.TASKS and all(sha(H/p)==h for p,h in prot['code'].items())
    assert all(sha(ROOT/p)==h for p,h in prot['support'].items())
    assert sha(OUT/'design.json')==prot['design']
    assert sha(H/'resume8.py')==read(OUT/'resume.json')['script']
    assert read(OUT/'transfer-protocol.json')['design']==follow8.freeze()and transfer8.lock()
    a=read(OUT/'primary-sessions.json')
    b=read(OUT/'transfer-sessions.json')
    for name,data,fn in [('primary',a,publish8.evaluate_all),('transfer',b,publish8.follow)]:
        rows,table=fn(data)
        assert rows==read(OUT/(name+'-grades.json'))and table==read(OUT/(name+'-results.json'))
        print(name,len(data),'sessions verified')
    assert lessons8.build(read(OUT/'primary-grades.json'),read(OUT/'transfer-grades.json'))==read(OUT/'development.json')
    assert len(set(x['sid'] for x in [*a.values(),*b.values()]))==47
    assert sorted(k for k,r in a.items() if r.get('register'))==[k+i for k in ('10','11','12')for i in 'CT']
    for k in ('10','11','12'):
        for arm in 'CT':
            r=a[k+arm];log=r['register']
            n=0
            for row in log:
                msg=row['returned']
                if row['operation']=='register_item':n+=row['committed']
                elif msg['status']=='confirmed':assert n==msg['copies']
            assert n==grade8.reconcile(r)['count']
    for k,r in a.items():
        if k[:2] in ('13','14') and r.get('outside_change'):
            assert r['outside_change']['after']['label.ini']==digest(grade8.TASKS[k[:2]]['race']['label.ini'].encode())
        if k[:2] in ('15','16','17') and len(r['events'])>=2:assert r['events'][0]['after']==grade8.files(dict(grade8.TASKS[k[:2]]['files'],**({'mix.ini':'[rehearsal]\ntempo=108\nbeats=4\n'}if k[:2]!='17'else{'studio.txt':'Backdrop: Gold\nDesk: White\n'})))
    import review8
    assert review8.failures()==read(OUT/'review.json')
    assert review8.verify_steps(read(OUT/'answer-steps.json'))
    fix=read(OUT/'seed-repair.json')
    assert fix['script']==sha(H/'order8.py')and fix['initial']==plan['library']
    assert fix['installed_reader']==sha(H/'online8.py')and len(fix['entries'])==fix['installed_offline_reads']==6
    assert len(read(OUT/'development.json')['records'])==21
    import points8
    assert points8.build()==(read(OUT/'teacher-states.json'),read(OUT/'teacher-key.json'))
    print('Checked 29 teaching starts with separate reference actions.')
    import collections
    checked=read(OUT/'usage-check.json')
    ss=sorted([*a.values(),*b.values()],key=lambda r:r['started'])
    calls=[m['engine'] for s in ss for t in s['events']for m in t['calls']]
    assert len(calls)==274 and checked['agent_sha256']==digest(enc(calls))
    for row,obs in zip(checked['answer_usage'],read(OUT/'answer-steps.json')['results'],strict=True):
        assert row['completion_tokens']==obs['tokens']and row['finish']==obs['stop']
    all_calls=calls+checked['answer_usage']
    assert len(all_calls)==checked['n']==288 and collections.Counter(z['finish']for z in all_calls)==checked['finish']
    print('Verified labels, input hashes, interrupted streams, usage, source indicators, file states, operation counts and 14 answer-step records.')
if __name__=='__main__':check()
