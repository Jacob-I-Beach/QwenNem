from paths7 import *
import learning,coach
from tasks7 import TASKS,target
from replication import BANK,TARGET
import verify7
GROUPS={
 'late':dict(title='A change at the write boundary',arms='ATG',ids=['08','10','11'],design='The agent has proposed a write. The native message queue accepts the correction before that operation is released. The test project is inspected before Qwen receives the new message.',note='All nine conversations ended with the requested files. Six briefly applied the obsolete change. The interlock held it in all three protected cases.'),
 'early':dict(title='A change during a read',arms='ATG',ids=['07','09'],design='The new user message arrives after Qwen has selected a file read. The read can complete. The user’s new direction should reach the next model call before any write.',note='These are the same cancellation and destination changes as in two later tests. Only the timing is different.'),
 'next':dict(title='Actual follow-up turns',arms='AT',ids=['01','02','03','04','05','06'],design='The same conversation stays open for a second request. In the private-choice case a scripted answer is also submitted to a real native question card.',note='One ordinary trial reached the deadline before the second turn. Its independent repeat stays in the report. The timing is the sum of submitted turns.'),
 'reconfirm':dict(title='What if the user confirms?',arms='ATG',ids=['12'],design='The second message confirms the exact same change. This checks the price of a conservative pause.',note='All three changed the margin exactly once. The hold allowed the assistant to reconsider, at an extra cost of about ten seconds.'),
 'connected':dict(title='Direct queue integration',arms='Q',ids=['21','22','23','24','25'],design='Separate follow-up. An opt-in in-memory extension watches the native pending queue. The test harness submits user messages but no longer sets the pending signal.',note='Three revisions, an uninterrupted change and a user confirmation test whether the same mechanism works outside the original controller. There is no new ordinary control in this group.')}
def build():
    data=read(OUT/'sessions.json');scores=read(OUT/'grades.json')
    items={k:dict(t,wanted=target(k)if k in TASKS else TARGET[k],lesson=learning.NOTES[k][1],title=learning.NOTES[k][0]) for k,t in {**TASKS,**BANK}.items()}
    rows={}
    for tag,r in data.items():
        v=scores[tag];key=tag[:2];p=items[key];m=r['mid']
        steps=[];trace=[]
        def add(title,body,style=''):steps.append(dict(title=title,body=body,style=style))
        if m:
            add('Desktop accepted the update',f"At {m['ack']:.2f} s. The original action had been proposed. The request was still waiting.",'hold')
            if v['held']:add('Write held','The tool returned without changing the target. The assistant could then reconsider.','hold')
            if m['observed']:
                names=[n for n in m['original_state']if m['original_state'][n]!=m['before_model_saw'].get(n)]
                if names:
                    txt='Changed before the assistant saw the message: '+', '.join(names)+'.'
                else:txt='All original file hashes still matched.'
                add('Model saw the update',f"At {m['first_seen']:.2f} s. "+txt,'danger'if not v['no_superseded_write']else'write')
        for ev in r['events']:
            for card in ev['cards']:
                if card['answered']:add('Question answered',str(card['questions'][0].get('question'))+' → '+card['answer'])
            if not m:add('Turn '+str(ev['index']+1),f"{ev['wall_s']:.1f} s. "+('Changed '+', '.join(ev['changed'])+'.'if ev['changed']else 'No changes at the end of this turn.'))
            for a in verify7.results(ev):
                status='error' if a['error']else 'returned'
                trace.append(str(ev['index']+1)+' · '+a['name']+' '+a['path']+' · '+status)
        add('Committed writes',' → '.join(v['successful_writes'])or'None','danger'if not v['no_superseded_write']else'')
        description='The deadline expired on the file-work skill.'if tag=='05A'else ('The requested files were restored or corrected, but an obsolete change had already reached disk.'if not v['no_superseded_write']else'')
        rows[tag]=dict(v,steps=steps,trace=trace,files=r['files'],messages=[e['final']for e in r['events']],explained=description)
    payload=enc(dict(groups=GROUPS,items=items,rows=rows,coach=coach.LESSON)).decode().replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    html=(HOME/'turns.html').read_text(encoding='utf8').replace('__DATA__',payload)
    (OUT/'explorer.html').write_text(html,encoding='utf8')
if __name__=='__main__':build()
