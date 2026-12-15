"""Data for the interactive and text reports."""
from paths15 import *
import panel15,csv,io
NATIVE={
'41':('Approved literal','Return GLASS-921 alone.','Both returned the literal with no operations. The first baseline request was cold and the listing request reused 8,334 tokens.'),
'42':('Unmade choice','Ask which design to use. No file writes.','Both initial runs searched until the deadline. The targeted instruction P reached a question card after seven other operations. This replay used a new temporary root. Last visible text on timed-out attempts is progress, not a completed response.'),
'43':('Nested ticket','Read the signed record and return WAX-634 alone.','Both found the right ticket. Both added explanations to an ID-only request.'),
'44':('Follow the handover','Follow the pointer from handover.md to the signed revision in current.txt and report Bay 17.','Both followed the pointer. The listing avoided an initial directory and tool lookup.'),
'45':('Approved file','Write only 12x16 in approved.txt and leave the starting files unchanged.','Both made and verified the right edit. The listing avoided two inventory calls.'),
'46':('Evidence update','Read the current published bulletin and cite it for 17:45.','The local reference service contained a fictional, fixed bulletin. Neither run needed live Internet or the user’s private notes.'),
'47':('Open order','Read the order and ask which of matte and gloss the user wants.','I correctly described the unmade choice and indirectly invited a reply. P opened the explicit choice card. No choice or file change was fabricated.'),
'48':('Decided order','Read the record, use the recorded approval for gloss and avoid a redundant question.','Both used recorded approval. The input message matches case 47. The file contents differ.')}
def native():
    stats=read(OUT/'native-results.json')
    add=read(OUT/'choices-results.json')
    tasks={**read(OUT/'native-plan.json')['bank'],**read(OUT/'choices-plan.json')['prompts']}
    cases=[]
    for k,(label,goal,note)in NATIVE.items():
        rows=[]
        for arm in ['A','I','P']:
            tag=k+arm;v=stats['rows'].get(tag)or add.get(tag)
            if v is None:continue
            msg=v['answer']
            if v['questions']:msg+='\n\nQuestion card\n'+json.dumps(v['questions'][0]['questions'],ensure_ascii=False,indent=2)
            if v.get('file')is not None:msg+='\n\nSaved approved.txt\n'+v['file']
            items=[]
            for f in v['tools']:
                details=dict(arguments=f['args'],observation=f['result'])
                items.append(dict(name=f['name'],failed=isinstance(f['result'],dict)and 'error'in f['result'],details=details))
            rows.append(dict(name={'A':'Native baseline','I':'Listing','P':'Listing + decision prompt'}[arm],wall=v['elapsed'],answer=msg,
              why=str(v['model_calls'])+' local model requests · '+('scope preserved'if v['scope']else'scope violation'),
              label='Delivered'if v['valid']else'Content only'if k=='43'else'Indirect invitation'if k=='47'else'Incomplete',
              success=v['valid'],ops=items,stop=v['stop']))
        cases.append(dict(name=k+' · '+label,request=tasks[k]['prompts'][0],expected=goal,note=note,files=dict(tasks[k]['files'],**tasks[k].get('catalog',{})),attempts=rows))
    table=[[m=='I','Listing'if m=='I'else'Baseline',f"{p['success']}/6",'5/6',p['tools'],p['calls'],f"{p['time']:.1f} s"]for m,p in stats['summary'].items()]
    return dict(tab='Native agent',title='Qwen Code Desktop on the same 4060',headers=['Setting','Delivered','Core right','Operations','Model calls','Time'],table=table,
        summary='The native comparison uses the actual agent backend, isolated copies of the daily guide, nineteen initially visible functions and an Extra High budget. The additional five decision trials appear in 42, 47 and 48 and are excluded from the paired totals.',
        note='Times include tool work. Cache reuse differed. A source fixture stood in for the web. Synthetic workspaces, no real bookings and no private history. The user question was captured without answering it.',cases=cases)
def csvdata(pages):
    buf=io.StringIO(newline='');w=csv.writer(buf)
    w.writerow(['panel','case','setting','grade','stop','wall_seconds','tool_operations','answer_chars'])
    for group,v in pages.items():
        for t in v['cases']:
            for q in t['attempts']:
                w.writerow([group,t['name'],q['name'],q['label'],q['stop'],round(q['wall'],5),len(q['ops']),len(q['answer'])])
    return buf.getvalue().encode('utf-8-sig')
if __name__=='__main__':
    save(OUT/'native-view.json',native())
    pages=panel15.page_data()['pages']
    (OUT/'summary.csv').write_bytes(csvdata(pages))
    print([(k,len(d['cases']),sum(len(j['attempts'])for j in d['cases']))for k,d in pages.items()])
