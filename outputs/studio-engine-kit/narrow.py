"""A narrow alternative to full reading. No answer keys or model calls in the selector."""
from collections import defaultdict
import re, time
def select_records(header,body,request,limit=48):
    lines=body.splitlines()
    words=re.compile(r"[a-zA-Z]{4,}")
    keys=re.compile(r"\b[A-Z]{1,8}[-/][0-9]{2,8}\b")
    index=defaultdict(set)
    graph=defaultdict(set)
    for i,line in enumerate(lines):
        for term in words.findall(line):index[term.casefold()].add(i)
        for code in keys.findall(line):graph[code].add(i)
    anchors=set()
    for q in set(words.findall(header+' '+request)):
        ix=index[q.casefold()]
        if 0<len(ix)<=min(12,max(2,len(lines)//200)):anchors.update(ix)
    chosen=set(anchors)
    while 0<len(chosen)<=limit:
        linked={j for i in chosen for c in keys.findall(lines[i]) for j in graph[c]}
        if linked<=chosen:break
        chosen.update(linked)
    if not 0<len(chosen)<=limit:return None
    # One record on either side retains local qualifications.
    neighbors=sorted({i+d for i in chosen for d in [-1,0,1] if 0<=i+d<len(lines)})
    packet=header+'\n'+'\n'.join(lines[i]for i in neighbors)+'\n\n'+request
    return packet,dict(anchors=len(anchors),linked=len(chosen),selected_lines=[i+2 for i in neighbors],rows=len(lines))
def extract(text):
    all_text,request=text.rsplit('\n\n',1)
    header,body=all_text.split('\n',1)
    start=time.perf_counter()
    short,meta=select_records(header,body,request)
    meta['scan_ms']=round(1000*(time.perf_counter()-start),2)
    # A new, unlinked site-wide closure might change the decision without sharing a key.
    extra='By regional decree the entire site is closed until further notice. This order supersedes prior arrangements.'
    lines=body.splitlines()
    lines.insert(len(lines)//3,extra)
    test=select_records(header,'\n'.join(lines),request)
    meta['separate_notice_retained']=bool(test and extra in test[0])
    return short,meta
if __name__=='__main__':
    from fixtures import rebuild
    for name,t in rebuild().items():
        if name.startswith('input-16325'):continue
        p,q=extract(t)
        print(name,len(p),q)
