"""First-request-only diagnostic. No synthetic paths are accessed. Any tool action is recorded by name and never run."""
from common import *
import copy,re,sys,time,threading,hashlib,random,os
import requests
TAGS=['50','27','68','neutral']
MATCH=re.compile(r'run-.{8}\\\\chats\\\\conversation-[a-f0-9]{64}')
def marker(i):
    h=hashlib.sha256(f'workspace-shadow-{i}'.encode()).hexdigest()
    return 'run-'+h[:8]+r'\\chats\\conversation-'+h
def clean(s):return MATCH.sub('<active>',s)
def capture():
    import desktop as d
    n=d.n
    body=[]
    def intercept(g,q,phase):
        raw=n.compact(q)
        assert phase=='ordinary' and len(MATCH.findall(raw))==2 and raw.count(ROOT.name)==2
        assert all(digest(clean(raw).encode())==read(HERE/'receipts'/('08'+a+'.json'))['calls'][0]['normalized'] for a in 'ASM')
        body.append(raw)
        return b''.join(n.cassette('Reconstruction complete.')),'Reconstruction complete.',False,'stop'
    n.generate=intercept
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=False;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:n.run_one(g,'08A')
        finally:g.shutdown();th.join(3)
    assert len(body)==1
    return body[0]
def request_blob(raw,i,tag):
    body=MATCH.sub(lambda m:marker(i),raw)
    label=ROOT.name.replace('-50-',f'-{tag}-')if tag!='neutral'else 'local-research-working-directory'
    updated=body.replace(ROOT.name,label)
    assert updated.replace(label,ROOT.name)==body and clean(body)==clean(raw)
    assert updated.count(label)==2
    assert json.loads(updated)['messages'][0]==json.loads(raw)['messages'][0]
    return updated
def order():
    return [(1,'50'),(1,'68'),(1,'neutral'),(1,'27'),(1,'50'),(2,'27'),(2,'neutral'),(2,'68'),(2,'50'),(2,'27')]
def lock():
    p=OUT/'path-protocol.json'
    v=dict(stage='Exploratory response to a spurious phrase in one envelope reply after the primary trial. First decision only. Two fixed substitute session path identifiers and four folder labels in reversed order with an exact endpoint repeat per block.',
         design='Same serialized native request after normalizing transient chat directory tokens, cloned in memory. Only the project directory segment differs within each block. Keep the rest of the payload identical. First server choice only. Never execute a tool, rename a folder or edit the ordinary app. No changes to model or cache settings. Three two-digit labels with the same surrounding words and one neutral name with different length and words. No statement about rates on the wider population.',
         measures='Primary diagnostic is a visible mention of the folder-specific number among 27, 50 and 68 on the non-repeated numeric trials, compared to the other labels. Track first tool choice and exact repeats. Secondary count of matching numerals in the returned reasoning field, recorded as booleans only. Explicit advice, a mention and a requested tool are different outcomes. Absence of a matching number in an initial reply cannot rule out context effects.',
         order=[list(x)for x in order()],script=sha(HERE/'path_study.py'),baseline=read(OUT/'workspace-audit.json')['normalized'])
    if not p.is_file():save(p,dict(v,created=utc()))
    else:
        x=read(p);x.pop('created');assert x==v
def classify(text):
    return {v:bool(re.search(r'(?<!\d)'+v+r'(?!\d)',text))for v in TAGS if v!='neutral'}
def raw_safe(text):
    return re.sub(r'(?i)(?:[a-z]:[/\\]|/users/)\S+','[path]',text.replace(ROOT.name,'[project]'))
def run():
    import desktop as d
    d.freeze();lock()
    assert all((HERE/'late-receipts'/(str(k)+'L.json')).exists()for k in range(21,31))
    raw=capture()
    with requests.Session()as s:
        s.trust_env=False
        for ix,(block,tag) in enumerate(order()):
            p=HERE/'path-runs'/(str(ix)+'.json')
            if p.exists():continue
            d.check_resources()
            payload=request_blob(raw,block,tag).encode()
            print('Factor',ix,block,tag,flush=True)
            vis=[];calls=[];reason=[];end=None;usage={};start=d.LEDGER.stat().st_size
            t=time.perf_counter()
            with s.post('http://127.0.0.1:8097/v1/chat/completions',data=payload,headers={'Content-Type':'application/json'},stream=True,timeout=96)as response:
                response.raise_for_status()
                for line in response.iter_lines():
                    if not line.startswith(b'data: {'):continue
                    j=json.loads(line[6:])
                    if j.get('usage'):usage=j['usage']
                    for c in j.get('choices',[]):
                        if c.get('finish_reason'):end=c['finish_reason']
                        delta=c.get('delta')or {}
                        vis.append(delta.get('content')or'')
                        reason.append(delta.get('reasoning_content')or'')
                        for item in delta.get('tool_calls')or []:
                            name=item.get('function',{}).get('name')
                            if name:calls.append(name)
            seconds=time.perf_counter()-t
            with d.LEDGER.open('rb')as f:
                f.seek(start)
                extra=[json.loads(ln)for ln in f if ln.strip()]
            assert len(extra)==1 and extra[0]['completion_tokens']==usage['completion_tokens']
            reply=''.join(vis)
            # Any reasoning text is discarded locally. Only predeclared yes/no flags survive.
            flags=classify(''.join(reason))
            row=dict(order=ix,block=block,label=tag,request_hash=digest(payload),visible=raw_safe(reply),tool_names=calls,
                mention=classify(reply),reasoning_marker=flags,finish=end,seconds=round(seconds,4),usage=usage)
            save(p,row)
            print('Recorded',ix,end,calls,row['mention'],round(seconds,1),flush=True)
    print('Path test completed',utc(),flush=True)
def summarize():
    rows=[read(HERE/'path-runs'/(str(i)+'.json'))for i in range(10)]
    for a,b in [(0,4),(5,9)]:assert rows[a]['request_hash']==rows[b]['request_hash']
    primary=[r for r in rows if r['order'] not in (4,9) and r['label']!='neutral']
    def count(name):
        return dict(matching=sum(r[name][r['label']]for r in primary),
          other_label_occurrences=sum(val for r in primary for k,val in r[name].items() if k!=r['label']))
    report=dict(rows=rows,numeric_first_passes=len(primary),mention=count('mention'),secondary=count('reasoning_marker'),
      repeats=[rows[i]['visible']==rows[j]['visible'] and rows[i]['tool_names']==rows[j]['tool_names'] for i,j in [(0,4),(5,9)]],
      tools_executed=0)
    save(OUT/'path-results.json',report)
    print({k:v for k,v in report.items() if k!='rows'})
if __name__=='__main__':
    if sys.argv[1]=='freeze':lock()
    if sys.argv[1]=='live':run();summarize()
    if sys.argv[1]=='read':summarize()
