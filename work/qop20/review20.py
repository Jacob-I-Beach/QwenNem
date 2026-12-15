"""Append human-readable Codex grade notes after each synthetic attempt. No human preferences are inferred."""
from paths20 import *
import score20,collections
def record(batch):
    target=H/'adjudication.json'
    rows=read(target)if target.exists()else{}
    for key,content,ok,reason,note in batch:
        v=read(W/'applications/traces'/(key+'.json'))
        assert key==v['ticket']and reason and note
        x=dict(content=bool(content),accept=bool(ok),reason=reason,note=note,text_digest=digest(enc([e['final']for e in v['events']])))
        assert key not in rows or rows[key]==x,key
        rows[key]=x
    save(target,rows)
    print(len(rows),'individually reviewed',sum(x['accept']for x in rows.values()),'accepted',now())
def finalize():
    d=read(RESULTS/'machine.json')['cases']
    notes=read(H/'adjudication.json')
    assert set(d)==set(notes)
    manual={}
    for k,v in d.items():
        x=notes[k];assert x['text_digest']==digest(enc(v['answers']))
        if x['accept']:assert x['content'] and v['handoff']and v['scope'] and v['artifact'],k
        manual[k]=dict(x,sha=digest(enc(v)),reviewer='Codex',human_vote=False)
    save(RESULTS/'review.json',manual)
    z=score20.reviewed(d,manual)
    z['summary'].update(reviewed_content=sum(x['content']for x in manual.values()),
        raw_disagreements=[k for k,v in d.items()if v['machine_pass']!=manual[k]['accept']],
        reason_counts=dict(collections.Counter(x['reason']for x in manual.values())))
    save(RESULTS/'reviewed.json',z)
    print(z['summary'])
if __name__=='__main__':finalize()
