from base9 import *
import grade8,copy
def time_line(t):
    out=[];j=0;steps=grade8.calls(t)
    for i,(v,d)in enumerate(zip(t['views'],t['decisions'],strict=True)):
        if d['attempted']:
            what={'answer':'returned an answer','defer':'asked for more evidence','no saved label':'missing saved-source label','missing URL':'missing link'}.get(d.get('reason'),d.get('reason','interrupted'))
            out.append(f"{d['at']:.1f}s · Answer step {what}.")
        a=v.get('actions',[])
        for name in a:
            nm=name.split('__')[-1];detail=''
            if j<len(steps):
                c=steps[j]
                if nm in ('read_file','read_source'):detail=c.get('path')or c['args'].get('url','')
                if nm=='search_sources':detail=c['args'].get('query','')
                if nm=='ask_user_question':detail='question card'
                if c['error']:detail+=' (cancelled)'
            j+=1
            out.append(f"{v['at_release']:.1f}s · {nm.replace('_',' ')} {detail}".strip())
    for p in t['channel']['permissions']:
        if p['tool']!='ask_user_question':out.append(f"{p['at']:.1f}s · Waiting for permission to use {p['tool'].split('__')[-1]}.")
    if not out:out.append('The agent used no tools.')
    return out
def build():
    doc=read(OUT/'protocol.json');sessions=read(OUT/'sessions.json')
    jobs={k:dict(title=x['title'],prompt=x['prompts'][0],target=doc['targets'][int(k)-1])for k,x in doc['jobs'].items()}
    rows=read(OUT/'grades.json')
    for k,r in rows.items():r['timeline']=time_line(sessions[k]['events'][0])
    data=dict(jobs=jobs,rows=rows,pairs=read(OUT/'results.json')['paired'],notes=read(OUT/'review.json')['notes'])
    text=enc(data).decode().replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return (H/'board.html').read_text(encoding='utf8').replace('__DATA__',text)
if __name__=='__main__':(OUT/'explorer.html').write_text(build(),encoding='utf8')
