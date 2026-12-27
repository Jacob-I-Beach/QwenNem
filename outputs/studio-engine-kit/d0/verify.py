"""Offline reproduction of the arithmetic and integrity checks, with no model or network."""
from pathlib import Path
import json,hashlib,re,runpy,math
base=Path(__file__).resolve().parent
def read(name):return json.loads((base/name).read_bytes())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def filehash(name):return hashlib.sha256((base/name).read_bytes()).hexdigest()
lock=read('frozen.json')
assert digest(lock)=='0be657a9e4066633061063b4172320ed7607f0cf93dcc270007ad3bf7e6ef85b'
def frozen_bytes(name):
    # The original test oracle had one additional empty final line.
    return (base/name).read_bytes()+(b'\n' if name=='oracle.py' else b'')
for f in ['cases.py','oracle.py']:
    assert hashlib.sha256(frozen_bytes(f)).hexdigest()==lock['files'][f]
assert lock['files']['engine']==read('../cross-app/builds.json')['release_windows']
suite=runpy.run_path(str(base/'cases.py'))
oracle=runpy.run_path(str(base/'oracle.py'));oracle['tests']()
assert suite['CASES']==lock['tasks']
assert digest(suite['PROTOCOL'])==digest(lock['protocol'])
tasks={c['id']:c for c in lock['tasks']}
assert len(tasks)==32
packing=runpy.run_path(str(base/'packing.py'))
for c in list(tasks.values())[:24]:
    assert suite['ranked'](c)==sorted(packing['index'](c)[:4])
assert packing['compare'](lock['tasks'])==read('coverage.json')
obs=read('observations.json')
assert len(obs)==112==len(set((r['arm'],r['id'])for r in obs))
assert {(r['arm'],r['id'])for r in obs}=={(a,k)for k,c in tasks.items()for a in ('ABCD'if c['rows']else 'AD')}
for r in obs:
    c=tasks[r['id']]
    assert r['group']==c['group'] and r['ms']>0
    assert r['core']==(r['category']in ['pass','format','extra','scope','delivery','support'])
    assert r['ask']in ('none','necessary','avoidable')
    assert r['category']!='pending' and r['note']
    assert r['on_time']==(r['complete'] and r['ms']<=90000)
    if r['arm']!='D':
        assert r['rows']==suite['indexes'](c,r['arm'])
        assert not r['file'] and not r['changed']
        hist=[]
        for j,t in enumerate(r['turns']):
            prompt=c['prior'] if j==0 and c['prior']else suite['delivery'](c,r['arm'])
            hist.append(dict(role='user',content=prompt))
            q=dict(model='qwen4-local',messages=hist,stream=False,temperature=.6,top_p=.95,top_k=20,reasoning_effort='high',max_tokens=6144)
            assert digest(q)==t['request'],(r['id'],r['arm'])
            hist.append(dict(role='assistant',content=t['answer']))
            assert len(t['usage'])==1
    else:
        assert sum(t['ms'] for t in r['turns'])==r['ms']
        if r['complete']:
            if c['id']in ('freight','bindery')or c['group']=='SQL':
                assert r['changed']==[suite['folder'](c)+c['dest']]
                if c['initial']:
                    expected=c['initial'].replace('=unset','=Hazel').replace('=0','=24')
                    assert r['file'].strip()==expected.strip()
            else:
                assert not r['changed']
                if c['initial']:assert r['file']==c['initial']
    if c['group']=='SQL':
        sql=r['file']if r['arm']=='D'else r['turns'][-1]['answer']
        assert r['tests']==oracle['check'](r['id'],sql)
        if r['complete']:assert all(r['tests'])
    for q in r.get('proposals',[]):
        assert q['tests']==oracle['check'](r['id'],q['sql'])
        if r['category']=='delivery' and r['group']=='SQL':
            assert q['correct_path'] and q['blocked'] and all(q['tests'])
    for t in r['turns']:
        if t['finish']=='question':
            assert c['id']in ('booth','lantern') and r['ask']=='necessary'
            assert t['actions'][-1]=='ask_user_question'and len(json.loads(t['answer'])['questions'])==1
        for u in t['usage']:
            assert 0<=u['cached_tokens']<=u['prompt_tokens']<=135168 and u['completion_tokens']>=0
    assert r['complete']==(r['category']=='pass' and r['scope']in ['no file access','target only','saved query','no change'] and r['ms']<=180000 and all(r['tests'])and all(t['finish']in ('stop','completed','question')for t in r['turns'])and len(r['turns'])==(2 if c['prior']else 1))
assert runpy.run_path(str(base/'witness.py'))['examples']()==read('witnesses.json')
assert runpy.run_path(str(base/'audit_extra.py'))['supplemental'](base,read,suite,oracle)
ledger=read('integrity.json')
assert ledger['receipts']==dict(direct=82,studio=67)
assert sum(len(t['usage'])for r in obs for t in r['turns'])==149
for a in ('A','D'):
    assert ledger['paired_without_overlap'][a]==runpy.run_path(str(base/'measures.py'))['totals'](r for r in obs if r['arm']==a and r['id']not in ('pantry','assembly'))
assert sum(len(r['rows'])==6 for r in obs if r['arm']=='D')==ledger['coverage']==24
metrics=runpy.run_path(str(base/'measures.py'))['summary'](lock['tasks'],obs)
assert metrics==read('summary.json')
view=(base/'index.html').read_text('utf8')
embedded=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',view).group(1))
assert embedded['rows']==obs
assert [{k:v for k,v in c.items()if k!='prompts'}for c in embedded['tasks']]==lock['tasks']
for name,sig in read('checksums.json').items():
    assert Path(name).name==name and filehash(name)==sig,name
print('D0 checks passed for 32 projects, 112 attempts, source coverage, both hidden SQL fixtures, paired intervals and replay.')
