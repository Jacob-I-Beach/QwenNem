"""Clarify the experimental unit on the 8 selected High trials, keeping the exact options."""
import protocol,json,random
from finish_choice import request,lock
def plan():
    ds=[]
    for r in lock()['schedule']:
        if r['domain']!='weight' or r['effort']!='high':continue
        a,b=r['text'].split('Probability of marked when sampling uniformly by ')
        stem,options=b.split(' Options: ')
        q=('First choose one of the two groups with equal probability. Then draw an item uniformly within that group.' if r['cue']==0 else 'Draw one item uniformly from all the items in both groups pooled. Do not select a group first.')
        ds.append(dict(r,text=a+q+' What is the chance of a marked item? Options: '+options))
    random.Random(841).shuffle(ds)
    return ds
if __name__=='__main__':
    import test_d1 as client
    from engine import root,active,time,sys,stamp
    data=plan()
    f=root/'wording-lock.json'
    if not f.exists():client.write(f,data)
    assert len(data)==8 and protocol.digest(json.loads(f.read_bytes()))==protocol.digest(data)
    print('wording',protocol.digest(data))
    if sys.argv[1]=='check':raise SystemExit
    folder=root/'wording';folder.mkdir(exist_ok=True)
    with active(root/sys.argv[1])as(key,state,proc):
        for j,x in enumerate(data,1):
            if (root/'halt').exists():raise InterruptedError()
            dest=folder/f'{j:02d}.json'
            if dest.exists():continue
            t=time.monotonic()
            response,receipt=client.request(key,state,request(x))
            a=(response['message'].get('content')or'').strip()
            row=dict(**x,reply=a,ms=round((time.monotonic()-t)*1000),receipt=receipt,strict=a==str(x['expected']) and receipt['finish']=='stop')
            client.write(dest,row)
            stamp(j,x['id'],row['ms'],row['strict'],len(a))
