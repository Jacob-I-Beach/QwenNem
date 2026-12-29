"""Offline verification with Python 3.10+. No device, network, engine or prompt logs."""
import hashlib
import json
import math
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import fixtures
import policy


def read(n):
    return json.loads((ROOT/n).read_bytes())


def digest(v):
    return hashlib.sha256(json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def check_call(r,expected,limit):
    assert 0<=r['reused']<=r['prompt'] and 0<r['generated']<=limit+4
    assert r['finish'] in ('stop','length','tool_calls')
    assert r['exact']==(r['result']==expected and r['call_count']==0)
    assert 0<r['read_ms']+r['decode_ms']<=r['elapsed_ms']+80
    assert re.fullmatch('[a-f0-9]{64}',r['digest'])


def verify_job(item,route,n):
    family=item['family']
    case=item['case']
    assert family in ('atlas','silk') and case in ('base','resident','foreign','edited')
    assert item['arm']==route['backend']
    alias='qwen4-local' if item['arm']=='qwen' else 'inkling2-mini-local'
    count=0 if case=='resident' else (2 if family=='atlas' else 1)
    rows=item['calls']
    assert len(rows)==count+2
    assert [r['stage']for r in rows]==['start']+['helper'+str(i+1)for i in range(count)]+['return']
    assert item['correct']==all(c['exact'] for c in rows)
    for field,calls in [('end_ms',rows),('interrupt_ms',rows[1:])]:
        gap=item[field]-sum(r['elapsed_ms'] for r in calls)
        assert -len(rows)<=gap<10000
    _,_,_,codes=fixtures.task(family,case in ('resident','edited'))
    base=fixtures.start(family,alias)
    body=[(base,codes[0])]+[fixtures.helper(family,alias,i)for i in range(count)]
    for c,(prompt,answer) in zip(rows,body):
        prompt['max_tokens']=n
        if route['cohort']=='bounded':prompt['thinking_budget']=192
        assert digest(prompt)==c['digest']
        check_call(c,answer,n)
    # Full rendered answers and internal reasoning are intentionally absent.
    # The return fingerprint can only be reconstructed from an exact lead-in.
    if rows[0]['exact']:
        query,_=fixtures.followup(family,alias,codes[0],case in ('resident','edited'))
        query['max_tokens']=n
        if route['cohort']=='bounded':query['thinking_budget']=192
        assert digest(query)==rows[-1]['digest']
    check_call(rows[-1],codes[1],n)
    assert all(c['prompt']+n<=route['capacity'] for c in rows)
    if item['arm']not in ('on','combo') or case=='resident':
        assert 'slot'not in item
        return
    slot=item['slot']
    assert len(slot['copies'])==count
    assert 0 < slot['copies'][0]['bytes'] <= 640<<20
    assert all(v['bytes']==0 for v in slot['copies'][1:])
    if case=='base':
        assert slot['restored']==rows[-1]['reused']==rows[0]['prompt']
        assert slot['resume_ms']>=0
    else:
        assert slot['restored']==0 and rows[-1]['reused']<rows[0]['prompt']
        assert slot['miss']=={'edited':'Changed','foreign':'Owner'}[case]


def main():
    if not __debug__:raise RuntimeError('Do not disable checks')
    assert policy.test()==20
    contract=read('contract.json')
    assert contract['stage']=='research-only' and contract['max_concurrent_gpu_workers']==1
    eligible=[x for x in contract['profile_rules']if x.get('new_slot')]
    assert len(eligible)==1 and eligible[0]['eligible']['max_payload_mib']==640
    assert len(set(re.findall(r'\]\((https://[^)]+)\)',(ROOT/'research.md').read_text('utf8'))))>=40
    m=read('manifest.json')
    for path,h in m['inputs'].items():
        assert Path(path).name==path
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h,path
    hashes=m['hashes']
    for n in ('state.rs','fixtures.py','protocol.md'):
        assert hashes['source'][n]==m['inputs'][n]
    assert hashes['off']==hashes['on']!=hashes['installed']
    runs=read('results.json')['runs']
    assert len({r['tag']for r in runs})==len(runs)
    assert {r['tag'] for r in runs}=={'stock','off','on','qwen','woff','won','wstock','wqwen','bstock','bon','boff','late','tag191','combo'}
    for r in runs:
        assert r['capacity']==(135168 if r['backend']=='qwen' else 65536)
        assert r['engine']==(m['combined']['combo'] if r['backend']=='combo'else m['independent']['v191'] if r['backend']=='v191'else hashes[r['backend']])
        assert r['max_total_gpu_mib']>0 and r['samples']>0 and r['min_available_ram_mib']>0
        for j in r['jobs']:verify_job(j,r,96 if r['cohort']=='screen' else 1024)
    by_tag={r['tag']:r for r in runs}
    def jobs(tag):
        return {j['family']:j for j in by_tag[tag]['jobs'] if j['case']=='base'}
    for a,b in [('combo','tag191'),('bstock','bon'),('won','woff')]:
        x,y=jobs(a),jobs(b)
        for fam in ('silk','atlas'):
            left,right=x[fam]['calls'],y[fam]['calls']
            assert [r['digest']for r in left]==[r['digest']for r in right]
            if a=='bstock':
                assert [r['generated']for r in left]==[r['generated']for r in right]
    for tag in ['combo','tag191','bon','bstock','wqwen','qwen']:
        assert all(j['correct'] for j in jobs(tag).values())
    for c in ('screen','wide','bounded'):
        groups={r['backend']:[j for j in r['jobs'] if j['case']=='base'] for r in runs if r['cohort']==c}
        for k,items in groups.items():
            assert {j['family']for j in items}=={'silk','atlas'}
        for key in ['installed','off','on']:
            rows=groups[key]
            print(c,key,'correct',sum(j['correct'] for j in rows),'/2, interrupted ms',
                  sum(j['interrupt_ms']for j in rows),'full ms',sum(j['end_ms'] for j in rows))
    edits = {r['tag']:j for r in runs for j in r['jobs'] if j['case']=='resident'}
    assert set(edits)=={'late','tag191','combo'}
    assert all(j['calls'][-1]['result']=='LARK' for j in edits.values())
    assert [edits[n]['calls'][-1]['reused']for n in ['late','tag191','combo']]==[4096,7589,7589]
    for tag in ('tag191','combo','bstock','bon','off','on'):
        group = jobs(tag)
        assert sum(c['exact']for j in group.values()for c in j['calls'])==(0 if tag in ('off','on')else 7)
    earlier=read('field-clock.json')
    assert sum(x['read_ms']for x in earlier['windows'])==280026
    assert sum(x['read_ms']for x in earlier['windows']if x['within_token_limit'])==122507
    assert all(x['within_token_limit']==(4096<=x['before']<=24576) for x in earlier['windows'])
    page=(ROOT/'index.html').read_text('utf8')
    assert json.loads(re.search(r'const results=(.*);',page)[1])=={'runs':runs}
    assert json.loads(re.search(r'const field=(.*);',page)[1])==earlier
    assert '@@' not in page and '<script src=' not in page
    assert all((ROOT/name).is_file()for name in re.findall(r'href="([^"]+)"',page))
    print('Verified',len(runs),'workers,',sum(len(j['calls']) for r in runs for j in r['jobs']),'model receipts, request construction, timing and offline viewer data.')


if __name__=='__main__':main()
