"""Separate development replay on the long-project error, using native voluntary function calls."""
from paths14 import *
import archive14 as arc,run14 as run,tools14 as tools
ORDER=['whole_tools','short_direct','short_tools','short_extra_tools']
def plan():
    picked=read(OUT/'screen-results.json')['chosen']
    ans=read(OUT/'archive.json')['conditions'][picked]['rows'][1]
    return freeze(OUT/'follow-plan.json',dict(policy=picked,script=sha(H/'follow14.py'),archive=sha(OUT/'archive.json'),initial=ans['reply_sha'],order=ORDER,
        purpose='Exploratory follow-up to the observed wrong totals. Replay the exact assistant list into the total question, then apply the original revision. The original first user prompt is unchanged in the long version, but the native tool schemas add tokens. Preserve 135168 positions. Stop before a likely overflow. No prompt asks to use a tool. The complete replay uses the same research build as the long memory test. Short versions include all six relevant entries, the same reply, and both extension records. They test reduced evidence, not a deployable selector.',
        conditions='One cold replay per condition, then same-slot continuation. Full optional direct, short direct with and without tools, short Extra High with tools. The previous long conversation without tools is a historical, unmatched control. The extra schemas and cache construction differ. Grade arithmetic separately from identifiers. No repairs to primary score.'))
def begin(name):
    picked=read(OUT/'screen-results.json')['chosen']
    ans=read(OUT/'archive.json')['conditions'][picked]['rows'][1]['answer']
    first,add=arc.texts(read(OUT/'archive-input.json'))
    if name!='whole_tools':
        first='\n'.join([arc.BASE,*arc.STAMPS,arc.ASK])
        add='\n'.join([arc.CHANGE,arc.DRAFT,arc.END])
    return [dict(role='system',content=arc.SYSTEM),dict(role='user',content=first),dict(role='assistant',content=ans)],add
def replay(z,name):
    msg,add=begin(name);access=name!='short_direct';extra=name=='short_extra_tools'
    z['call']('/slots/0?action=erase',{},timeout=60)
    meta=dict(id='ledger');start=time.perf_counter()
    turns=[];last=0
    for tag,prompt in [('sum',arc.ASK2),('revision',add)]:
        if last and name=='whole_tools' and last+2450+300>135168:break
        msg.append(dict(role='user',content=prompt))
        turn=dict(tag=tag,calls=[],events=[],answer='',status='limit')
        turns.append(turn);cost=0
        for i in range(3):
            if cost>=1200:break
            if i>0 and name=='whole_tools' and last+520>135168:break
            c=run.call(z,meta,name,msg,extra,access,1280-cost)
            last=c['input']+c['output']
            turn['calls'].append(c);cost+=c['output']
            assert last<=135168
            a=c['message'];msg.append(a)
            actions=a.get('tool_calls',[])
            if not actions:
                turn['answer']=a['content'];turn['status']=c['finish'];break
            assert access
            if len(actions)>4:break
            for act in actions:
                f=act['function'];args=f.get('arguments',{})
                if isinstance(args,str):
                    try:args=json.loads(args)
                    except json.JSONDecodeError:args=None
                ev=run.tool_event(meta,f['name'],args,None,'student')
                turn['events'].append(ev)
                msg.append(dict(role='tool',tool_call_id=act['id'],content=enc(ev['result']).decode()))
        print(name,tag,turn['status'],len(turn['events']),last,flush=True)
        if turn['status']!='stop':break
    return dict(turns=turns,wall=time.perf_counter()-start)
def live():
    import lab14 as l
    assert plan()==sha(OUT/'follow-plan.json')
    policy=read(OUT/'follow-plan.json')['policy'];res={}
    with l.stock.reserve('follow')as root:
        with l.server(root/'check',policy)as z:
            l.t.primer(z)
            for name in ORDER:
                res[name]=replay(z,name);save(root/'progress.json',res)
    save(OUT/'follow-replies.json',res);l.collect('follow')
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:print(plan())
