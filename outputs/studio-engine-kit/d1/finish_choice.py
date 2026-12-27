"""Compare delivered answers and the initial ranking. Designed after the native choice bias."""
from focus import design
from random import Random
import protocol,json
def lock():
    xs=[q for q in design() if q['domain']=='weight'and q['subject']in (0,4)or q['domain']=='group'and q['subject']==0]
    rng=Random(904)
    modes=['none','high']
    keys=[]
    for turn in range(2):
        dates=[dict(**q,effort=modes[(j+turn)%2]) for j,q in enumerate(xs)]
        rng.shuffle(dates);keys+=dates
    return dict(schedule=keys,spec='12 matched choice texts. Two sampling-unit families and one grouping control. Both answer orders, both cues, both reasoning modes, greedy and 3072 generated tokens maximum. Separate production-engine replays, adaptive placement. Score a single correct digit, also inspect answers containing more prose. Secondary selection after observing the first-token rankings.')
def request(z):
    return dict(model='qwen4-local',messages=[dict(role='user',content=z['text'])],temperature=0,stream=False,reasoning_effort=z['effort'],chat_template_kwargs=dict(enable_thinking=z['effort']=='high'),max_tokens=3072)
if __name__=='__main__':
    import test_d1 as client
    from engine import root,active,time,sys,stamp
    f=root/'choice-lock.json'
    if not f.exists():client.write(f,lock())
    assert protocol.digest(lock())==protocol.digest(json.loads(f.read_bytes()))
    print(protocol.digest(lock()))
    if sys.argv[1]=='check':raise SystemExit
    folder=root/'choices';folder.mkdir(exist_ok=True)
    with active(root/sys.argv[1])as (key,state,proc):
        for i,z in enumerate(lock()['schedule'],1):
            if (root/'halt').exists():raise InterruptedError()
            dest=folder/f'{i:02d}.json'
            if dest.exists():continue
            body=request(z)
            start=time.monotonic();c,u=client.request(key,state,body)
            a=(c['message'].get('content')or'').strip()
            row=dict(id=z['id'],effort=z['effort'],usage=u,ms=round(1000*(time.monotonic()-start)),reply=a,strict=a==str(z['expected'])and u['finish']=='stop',request_hash=protocol.digest(body))
            client.write(dest,row);stamp(i,z['id'],z['effort'],row['ms'],row['strict'],u['finish'],len(a))
