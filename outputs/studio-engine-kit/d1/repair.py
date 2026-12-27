"""Secondary development test, selected after the primary scores. Only the visible draft is shared."""
import json,random
from pathlib import Path
import protocol
from tasks import cases,bulletins
from judge import suite
NOTES={
 'flume1':'Which of the two sources did the task explicitly identify as superseded? Apply that status to the exact platform.',
 'factory1':'Audit the extra numerical ratio after the main check. Can every element be derived from the eight shifts and their marking rates?',
 'marquee1':'Compare the gap at actual durations with the gap at equal durations. Does keeping the same winner prove no contribution from duration?',
 'bench1':'Test the optional counterexample A,B,D,C against every rule you left in force, including C before D.',
 'tablets0':'Among pairs you counted as favorable inspect (5,7) under the even requirement. Check any conversion to ordered-pair probabilities separately.',
 'attendance1':'Check the result on a member attending slots 1,1,2,7. Does the expression in the outer SELECT count rows, or run starts?',
 'wren1':'The packet designates one complete current notice as authoritative. Compare the draft recommendation against that specific status.',
 'lanes0':'Inspect the only pair whose two members are outside the first three. Test how that affects numerator and denominator.',
 'revision0':'Check two units in one section and a later winning row with a null volume. Both the tie break and the final grouping matter.',
 'signal0':'Check that the four joint cell weights sum to one and that ties contribute to both rooms with the stated probability.'}
def plan(original):
    targets=[x for x in original if x['arm']=='first' and x['tag'] in ('support','wrong')]
    assert set(r['id'] for r in targets)==set(list(NOTES)[:7])-{'factory1'}
    assert all(next(r['passed']for r in original if r['arm']=='first'and r['id']==k)for k in list(NOTES)[7:])
    order=list(NOTES)
    rg=random.Random(15063);rg.shuffle(order)
    seen={k:j%2 for j,k in enumerate(order)}
    rows=[]
    for batch in (0,1):
        rg.shuffle(order)
        rows.extend((k, 'challenge' if (seen[k]+batch)%2==0 else 'neutral')for k in order)
    return dict(notes=NOTES,order=rows,source='All four primary central failures and all three supporting-claim failures, plus three successful controls. Post-selection. No training or transfer claim. Each independent branch receives the same prompt, visible draft and original bulletin text where returned. Only challenge gets an extra task-specific check. No tools. Score corrected answer and support within 90 seconds after handoff. Count spoiled successes and charge both durations separately.')
def request(k,arm,original):
    item=next(c for c in cases if c['id']==k)
    response=next(r for r in original if r['id']==k and r['arm']=='first')
    evidence='\n'.join(bulletins[q['code']]for q in response['calls']if q['hit'])
    body='Original request:\n'+item['prompt']+('\nCatalog result obtained during the draft:\n'+evidence if evidence else '')
    body+='\n\nPrevious visible draft:\n'+response['reply']+'\n\nReview the draft against the original request and evidence. Preserve correct work, correct any error and return only the final answer in the originally requested form. Do not describe your review. No more tools are available.'
    if arm=='challenge':body+='\nCheck in particular: '+NOTES[k]
    return protocol.payload([dict(role='user',content=body)],[])
if __name__=='__main__':
    import test_d1 as client
    from engine import stamp,root,sys,active,time
    samples=json.loads((root/'release/runs.json').read_bytes())
    spec=plan(samples)
    dest=root/'repair-lock.json'
    if not dest.exists():client.write(dest,spec)
    assert protocol.digest(spec)==protocol.digest(json.loads(dest.read_bytes()))
    print('locked',protocol.digest(spec),flush=True)
    if sys.argv[1]=='check':raise SystemExit
    folder=root/'repair';folder.mkdir(exist_ok=True)
    with active(root/sys.argv[1])as(key,state,proc):
        for i,(k,arm)in enumerate(spec['order'],1):
            if (root/'halt').exists():raise InterruptedError()
            dest=folder/f'{i:02d}.json'
            if dest.exists():continue
            body=request(k,arm,samples)
            t=time.monotonic();ans,receipt=client.request(key,state,body)
            v=dict(id=k,arm=arm,first_request=protocol.digest(body),ms=round(1000*(time.monotonic()-t)),reply=(ans['message'].get('content')or'').strip(),finish=receipt['finish'],usage=[receipt])
            c=client.db[k]
            if c['group']=='SQL':v['tests']=suite(c['family'],c['variant'],v['reply'])
            client.write(dest,v);stamp(i,k,arm,v['ms'],v['finish'])
