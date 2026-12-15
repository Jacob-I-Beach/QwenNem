"""Once-per-task routing probe on Qwen itself after the three-arm study. No tools or private data."""
from projects import *
from guide import MANUAL,group
from selector import get_plan,KINDS
from classify import payload
import time,sys,random,requests
def run():
    import desktop as host
    assert len(list((HERE/'receipts').glob('*.json')))==54
    assert all(read(HERE/'receipts'/(k+'.json'))['mode']=='live' for k in study_order())
    host.freeze();host.check_resources()
    order=list(JOBS);random.Random(531842).shuffle(order)
    where=HERE/'probe';where.mkdir(exist_ok=True)
    ledger=host.LEDGER
    with requests.Session() as session:
        session.trust_env=False
        for k in order:
            p=where/(k+'.json')
            if p.exists():continue
            host.check_resources();start=ledger.stat().st_size
            body=payload(JOBS[k]['prompt'])
            stamp=utc();t=time.monotonic()
            r=session.post('http://127.0.0.1:8097/v1/chat/completions',json=body,timeout=90)
            dt=time.monotonic()-t
            r.raise_for_status();z=r.json();choice=z['choices'][0]
            answer=(choice['message'].get('content')or'').strip()
            assert not choice['message'].get('reasoning_content')
            assert choice['finish_reason']=='stop' and answer[0] in 'NRW' and answer[1]==' ' and answer[2:] in KINDS
            with ledger.open('rb')as f:
                f.seek(start)
                additions=[json.loads(ln) for ln in f if ln.strip()]
            assert len(additions)==1
            info={a:additions[0][a] for a in ('at','finish','prompt_tokens','cached_tokens','completion_tokens','prefill_ms','decode_ms')}
            assert info['prompt_tokens']==z['usage']['prompt_tokens'] and info['completion_tokens']==z['usage']['completion_tokens']
            record=dict(key=k,started=stamp,payload_hash=digest(enc(body)),response=answer,seconds=round(dt,6),usage=info)
            save(p,record)
            print('Probe',k,answer,round(dt,2),'s',flush=True)
    assert host.n.idle()
    print('GPU PROBE COMPLETE',utc(),flush=True)
def summarize():
    rows=[]
    for k,t in JOBS.items():
        r=read(HERE/'probe'/(k+'.json'))
        assert r['payload_hash']==digest(enc(payload(t['prompt'])))
        label=group(MANUAL[k]);policy=group(get_plan(t['prompt']))
        rows.append(dict(r,expected=label,automatic=policy))
    out={}
    for column in ('response','automatic'):
        out[column]=dict(correct=sum(x[column]==x['expected']for x in rows),
          false_constraint=[x['key']for x in rows if x['expected']=='N open' and not x[column].endswith(' open')],
          missed_type=[x['key']for x in rows if x['expected']!='N open' and x[column].endswith(' open')],
          mismatch=[x['key']for x in rows if x[column]!=x['expected']],
          type_only=sum(x[column][2:]==x['expected'][2:] for x in rows))
    summary=dict(n=len(rows),rows=rows,scores=out,seconds=sum(r['seconds']for r in rows),tokens=sum(r['usage']['completion_tokens']for r in rows),
       limits='Qwen used a separate short menu call, no history, no tools and no thought mode. It did not drive the live S arm. The Python selector used zero additional model calls. Exact matches include the evidence stage as well as the output type. Teacher annotations and the menu are experimental choices.')
    save(OUT/'student-probe.json',summary)
    print(out,summary['seconds'],summary['tokens'])
if __name__=='__main__':
    if sys.argv[1]=='live':run()
    summarize()
