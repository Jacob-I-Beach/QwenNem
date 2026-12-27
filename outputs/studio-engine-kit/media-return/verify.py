"""Rebuild synthetic request fingerprints and check the recorded timings offline."""
import json
import hashlib
import runpy
from pathlib import Path
from statistics import median

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
base=Path(__file__).resolve().parent
kit=runpy.run_path(str(base/'fixtures.py'))
d=json.loads((base/'measurements.json').read_text('utf8'))
assert hashlib.sha256((base/'media-return.patch').read_bytes().replace(b'\r\n',b'\n')).hexdigest()==d['patch']
assert len(d['releaseBinary'])==64
def byname(key, field='release'):
    raw=d[field][key]
    result={x['label']:x for x in raw}
    assert len(result)==len(raw)
    return result
def replay(tag, long=False):
    recorded=d['release'][tag]
    actual=[]
    def emit(label,dialog,expected):
        row=recorded[len(actual)]
        assert row['label']==label and row['expected']==expected
        assert kit['digest'](kit['req'](dialog))==row['hash']
        assert row['correct']==(row['answer']==expected and row['finish']=='stop')
        assert 0<=row['cached_tokens']<=row['prompt_tokens'] and row['ms']>0
        actual.append(label)
    kit['exercise'](emit,padding=117900 if long else 6200,long=long)
    assert len(recorded)==len(actual)
for tag in ('off','on','long'):
    replay(tag,tag=='long')
    assert 0 <= d['trace'][tag]['maxParkedBytes'] <= 4096*2**20
old=byname('off')
new=byname('on')
assert len(new)==len(old)==18
assert all(new[k]['correct'] and old[k]['correct'] and new[k]['hash']==old[k]['hash'] for k in old)
def middle(arm):
    return median(arm['return-'+str(i)]['ms']for i in range(3))
for i in range(3):
    k='return-'+str(i)
    assert old[k]['cached_tokens']==old[k]['system_tokens']==13254
    assert new[k]['cached_tokens']==new['image_control']['cached_tokens']==19550
assert new['text_return']['cached_tokens']==old['text_return']['cached_tokens']==19484
assert new['different_image']['answer']=='red' and new['different_image']['cached_tokens']==13254
assert new['different_text']['answer']=='west' and new['different_text']['cached_tokens']==13254
assert not d['trace']['off']['events'] and d['trace']['on']['events']
print('Interrupted image return, median ms:',middle(old),middle(new))
print('All 18 requests in order, ms:',sum(v['ms']for v in old.values()),sum(v['ms']for v in new.values()))
for key in ('stock','standard','withoutmtp','candidate'):
    p=byname(key,'pilot')
    assert len(p)==18
    for x,y in [('image_repeat','image_return'),('image_shifted','shifted_return')]:
        b=p[y]
        assert b['input_hash']==p[x]['input_hash']
        if key in ('stock','standard'):
            assert b['cached_tokens']==b['system_tokens']
        else:
            assert b['cached_tokens']>=b['prompt_tokens']-5
    assert p['image_changed']['answer']=='red'
long=byname('long')
head=long['long_head']
join=long['long_join']
assert head['prompt_tokens']>=131072 and head['cached_tokens']==0
assert join['cached_tokens']==head['prompt_tokens']-5 and all(v['correct']for v in long.values())
assert long['long_pause']['prompt_tokens']==5328 and join['answer']=='blue copper ash'
print('Long first input, follow-up reuse and answers:',head['prompt_tokens'],join['cached_tokens'],head['answer'],join['answer'])
for tag in ('control','release'):
    turns={r['name']:r for r in d['native'][tag]}
    assert len(turns)==(10 if tag=='control' else 20)
    total=0
    for r in turns.values():
        name=r['name']
        if name.endswith(('check','next')):
            picture='-image-'in name
            assert r['stable_messages'] and r['stable_tools']
            assert r['classifiers']==1 and r['media']==[int(picture),0,int(picture)]
            assert r['tools']==['read_source']
            assert r['answer'].lower()==('blue, 36'if name.endswith('check') else 'blue, 19')
            start,end=r['usage']
            if picture and tag=='control':assert end[1]==13254
            else:assert end[1]==start[0]-4
            if name.startswith('project-image'):total+=r['seconds']
    print(tag,'Project picture, two turns',round(total,3),'s')
    if tag=='release':
        for mode in ('ids','idp'):
            q=turns['self-'+mode]
            assert q['tools']==['studio_environment'] and q['usesEnvironment']
            assert all(q['mentions'][key]for key in ('checkpoint','backend','visionFile','receiptConfirmed'))
            v=turns['vision-'+mode]
            assert v['mentions']['widths'] and v['mentions']['layers']
            assert not turns['retention-'+mode]['tools'] and turns['retention-'+mode]['mentions']['compute']
print('Checked synthetic measurements. No model, web, personal data or GPU required.')
