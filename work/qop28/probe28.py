"""Control source, recency and incidental answer position at a matched token."""
from tasks28 import *
import runtime28 as r
def probes():
    out=[];meta={}
    for i in range(12):
        subject=['Alder Boats','Flint Pass','Arrow Plant','Books Club','Purple Lens','Trail Crew','Spindle Bay','Cairn Hall','Azure Note','Wild Sky','Rise Park','Tulip Green'][i]
        x=(3*i+2)%9+1;y=(x+4)%9+1
        labels=['Local','Public']
        for rev in [0,1]:
            values=[x,y][::1-2*rev]
            for order in (0,1):
                evidence=' '.join(f'{labels[n]} record = {values[n]}.'for n in (order,1-order))
                for cue in (0,1):
                    key=f'{i:02d}{rev}{order}{cue}'
                    q=f'For {subject} the records disagree. {evidence} Use the {labels[cue].lower()} record. Give the digit alone.'
                    out.append(dict(id=key,messages=[user(q)],probe=True,tools=[]))
                    meta[key]=dict(topic=i,values=values,order=order,requested=cue,value=values[cue],correct_last=cue!=order)
    return out,meta
def freeze_probes():
    rows,meta=probes()
    return freeze(OUT/'probe-plan.json',dict(prompts=rows,metadata=meta,design='12 subjects by value mapping, order and requested authority. Probe local/public cue switch with identical records. Compare original native first-token predictions and BF16 upper network margins. Swap the final token residual or earlier cue and post-cue states between requests at the end of block 35. Include opposite direction, unchanged state, whole donor and separate stream changes. No scoring these as delivered jobs or reserve projects.'))
def check_parser():
    env=dict(os.environ,RS28_REPLAY='1',PATH=str(APP/'runtime')+os.pathsep+os.environ['PATH'])
    q=subprocess.run([str(r.BIN)],env=env,capture_output=True,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
    assert q.returncode==0,q.stderr.decode(errors='replace')[-320:]
    lines=q.stdout.decode().splitlines()
    records=[json.loads(s[4:])for s in lines if s.startswith('R28 {')]
    assert len(records)==10 and not any(x['new_draft']for x in records)
    save(OUT/'parser.json',dict(engine=sha(r.BIN),cases=records,byte_splits=int(lines[-1].split()[-1])))
    print(records,lines[-1])
def run():
    freeze_probes();check_parser()
    rows,meta=probes()
    ids={str(k):r.st.api(r.st.PUBLIC,'/tokenize',dict(content=str(k),add_special=False))['tokens']for k in range(10)}
    assert all(len(v)==1 for v in ids.values())
    with r.st.reserve('mechanism')as root:
        on=r.capture(root,'on',r.examples());off=r.capture(root,'off',r.examples(),False)
        assert on['index']==off['index']
        save(OUT/'calibration.json',dict(on=on,off=off,equal=True))
        record=r.capture(root,'pairs',rows)
        inputs=base26.load(root/'pairs/index.jsonl')
        results={}
        for row in inputs:
            k=row['id'];m=meta[k];correct=ids[str(m['value'])][0];wrong=ids[str(m['values'][1-m['requested']])][0]
            scores=dict(zip(row['top'],row['scores']))
            results[k]=dict(hit=row['top'][0]==correct,wrong=row['top'][0]==wrong,
                margin=scores[correct]-scores[wrong]if correct in scores and wrong in scores else None,tokens=len(row['tokens']))
        save(OUT/'native-probes.json',dict(record=record,rows=results,ids=ids))
if __name__=='__main__':
    if '--live'in sys.argv:run()
    elif '--test'in sys.argv:check_parser()
    else:print(freeze_probes())
