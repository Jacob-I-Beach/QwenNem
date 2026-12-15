"""Replay every action against hashes. No access to the ordinary app, model or files."""
from paths7 import *
from tasks7 import TASKS,target,ORDER
import verify7 as v,replication,learning,pending,sys
def verify_changes(r):
    counts=[];before_delivery=[]
    for turn in r['events']:
        ops=v.results(turn)
        records=[a for a in ops if a['name']in pending.MUTATIONS]
        for z in records:
            counts.append(dict(index=turn['index'],tool=z['name'],path=z['path'],error=bool(z['error'])))
        if turn['index']>0:assert turn['before']==dict(r['events'][turn['index']-1]['after'],**{k:hashof(b.encode())for k,b in TASKS[r['ticket'][:2]].get('external',{}).items()})
    if r['mid']:
        m=r['mid']
        assert m['observed']and m['native_pending'] and m['ack']>=m['at'] and m['first_seen']>=m['ack']
        assert m['original_state']==r['initial']
        before_delivery=[k for k,d in m['original_state'].items() if m['before_model_saw'].get(k)!=d]
        acknowledged=[c for c in counts if not c['error']]
        for name in before_delivery:
            item={**TASKS,**replication.BANK}[r['ticket'][:2]]
            proposal=next(z for turn in r['events']for z in v.results(turn)if z['name']in pending.MUTATIONS and not z['error'] and z['path']==name)
            args=proposal['args']
            raw=item['files'][name]
            if proposal['name']=='edit':
                assert raw.count(args['old_string'])==1
                intended=raw.replace(args['old_string'],args['new_string'],1)
            else:intended=args['content']
            assert m['before_model_saw'][name]==hashof(intended.encode())
        if r['ticket'].endswith('Q'):
            assert [a['observed']for a in r['journal']]==[True,False]
            assert all(b['generation']>a['generation']for a,b in zip(r['journal'],r['journal'][1:]))
    return dict(events=counts,prior_change=before_delivery)
def assemble():
    main=read(OUT/'sessions.json')
    repeats=v.runs('repeat')
    rr=[v.grade(x)for x in repeats.values()]
    assert set(repeats)=={'05T','05A'}
    study=dict(repeats=repeats,grades=rr)
    save(OUT/'repeat.json',study)
    return calculate(main,repeats)
def calculate(main,repeats):
    rows=list(main.values())+list(repeats.values())
    assert len(rows)==len({x['sid']for x in rows})==37
    details={k:verify_changes(x) for k,x in main.items()}
    for x in repeats.values():verify_changes(x)
    changed=[k for k,r in details.items()if r['prior_change']]
    stats=dict(sessions=len(rows),user_turns=sum(len(r['events'])for r in rows),interruptions=sum(bool(r['mid'])for r in rows),
         answers_to_native_cards=sum(a['answered']for r in rows for t in r['events']for a in t['cards']),
         actual_inferences=sum(len(t['calls'])for r in rows for t in r['events']),
         tool_calls=sum(z['event']=='call'for r in rows for t in r['events']for z in t['trace']),
         generated=sum(c['engine']['completion_tokens']for r in rows for t in r['events']for c in t['calls']),
         interim_changed=changed)
    return dict(stats=stats,history=details,method='The native queue receipt precedes releasing the selected tool call. For each changed intermediate file, the exact first proposed replacement was applied to the known synthetic bytes offline and its digest compared with the snapshot before the new message reached the next model request. Confirmation of the same action is classified separately from obsolete changes. No synthetic command was executed by this verifier.')
def audit():
    if not __debug__:raise ValueError('Keep assertions enabled.')
    if (ROOT/'SHA256.json').exists():
        table=read(ROOT/'SHA256.json')
        for file,h in table.items():assert sha(ROOT/file)==h,file
        print('Archive verified',len(table),'files')
    assert sha(OUT/'candidate-lock.json')==read(OUT/'protocol.json')['candidate']
    for stem in ['candidate-lock','queue-lock']:
        item=read(OUT/(stem+'.json'))
        for file,h in item.get('source',item.get('code',{})).items():assert sha(HOME/file)==h
    assert sha(HOME/'tasks7.py')==read(OUT/'protocol.json')['script']
    assert sha(HOME/'repeat.py')==read(OUT/'repeat-lock.json')['source']
    for file,h in read(OUT/'protocol.json')['support'].items():assert sha(ROOT/file)==h
    assert read(OUT/'protocol.json')['tasks']==TASKS and read(OUT/'queue-lock.json')['tasks']==replication.BANK
    assert read(OUT/'protocol.json')['targets']=={k:target(k)for k in TASKS}
    data=read(OUT/'sessions.json')
    assert sorted(data,key=lambda k:data[k]['started'])==ORDER+replication.ORDER
    grades,cohorts=v.report(data)
    assert grades==read(OUT/'grades.json')and cohorts==read(OUT/'comparison.json')
    assert learning.build(data,grades)==read(OUT/'development.json')
    repeat=read(OUT/'repeat.json')
    assert sorted(repeat['grades'],key=lambda r:r['id'])==sorted([v.grade(r)for r in repeat['repeats'].values()],key=lambda r:r['id'])
    details=calculate(data,repeat['repeats']);assert details==read(OUT/'verified.json')
    print('Verified',details['stats'])
if __name__=='__main__':
    if sys.argv[1:] == ['assemble']:save(OUT/'verified.json',assemble())
    audit()
