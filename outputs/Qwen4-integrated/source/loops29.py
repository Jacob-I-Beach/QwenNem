"""Follow-up only. The primary integrated stack, grades, and weights stay fixed."""
from agent29 import *
def maybe(moves):
    return len(moves)>=4 and set(moves)<=policy.READ and all(n in moves[:-2]for n in moves[-2:])
def repeat(moves,observations):
    if not maybe(moves)or len(observations)<len(moves):return False
    pairs=list(zip(moves,observations[-len(moves):]))
    return all(v[1].strip() and v in pairs[:-2]for v in pairs[-2:])
def identify(row):
    for turn in row['events']:
        moves=[]
        for v in turn['views']:
            p=v.get('policy',{})
            if p.get('effort')=='direct'and maybe(moves):return True
            moves.extend(q.split('__')[-1]for q in v.get('actions',[]))
    return False
def plan():
    assert repeat(['read_file','search_notes','search_notes','search_notes','search_notes'],['a','none','none','none','none'])
    assert not repeat(['read_file']*4,['a','b','c','d'])
    assert repeat(['search_sources','read_source','compute_check','search_sources','read_source'],['a','b','c','a','b'])
    assert not repeat(['write_file','read_file']*2,['a','b','a','b'])
    return pin(OUT/'followup-plan.json',dict(instrument=sha(H/'loops29.py'),primary=sha(OUT/'protocol.json'),seen=['03','23','13'],
        question='Exploratory after seeing the first 11 integrated cases. Can extra reasoning after repeated observations rescue lost work? Test on every integrated session eligible from action history. Record actual triggers and identical-prefix controls, including successful sessions. Explicitly separate the initial examples from the remaining groups. No change to the main scores.',
        intervention='For a direct turn with at least four known read-only tool operations, check whether the last two operations and corresponding results both appeared earlier in this turn. Only then switch to Extra High for the rest of the turn. Keep the tools, evidence, prompt cues, deadline and permissions. No score or case ID reaches the switch.'))
def install():
    original=policy.arrange
    def next_call(q,user,previous):
        b,o=original(q,user,previous)
        past=[v.get('policy',{}).get('restart')for v in previous]
        acts=[k.split('__')[-1]for v in previous for k in v.get('actions',[])]
        if o['effort']=='direct'and (any(past)or repeat(acts,policy.earlier.observations(q))):
            o.update(restart=True,effort='xhigh',basis=['repeated read-only results'])
            b.update(reasoning_effort='xhigh',thinking_budget=q['thinking_budget'])
            b['chat_template_kwargs']['enable_thinking']=True
        return b,o
    policy.arrange=next_call
def run():
    plan()
    candidates=[k for g in read(OUT/'protocol.json')['groups']for k in g['ids']if identify(read(F/(k+'C.json')))]
    print('Candidates',candidates,flush=True)
    pin(OUT/'followup-ids.json',candidates)
    if not candidates:return
    jobs=read(OUT/'projects.json');dest=H/'response'
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp:
        setup(Path(tmp).resolve());install()
        with r.st.reserve('follow')as root:
            with r.use(root/'check','r4',split=True)as z:
                d.ACTIVE.clear();d.ACTIVE.update(z)
                d.drv.e.batch(dest,jobs,[k+'C'for k in candidates],True,limit=18)
                r.st.idle()
            data=r.srv.inspect(root/'check')
            ledger=[v['engine']for k in candidates for e in read(dest/(k+'C.json'))['events']for v in e['calls']]
            assert ledger==data['usage']
            save(H/'follow-record.json',data)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan(),now())
