"""Additional paired requests for automatic routing."""
from base8 import *
import follow8,sys,shutil,threading
BANK={}
def task(k,t,m,p):
    BANK[k]=dict(title=t,mode=m,prompts=[p],files={})
u='Will itertools.batched(rows, 3, strict=True) work as written on stock Python 3.12? What is the first version that supports that option?'
task('21','Implicit technical lookup','docs',u)
task('22','Same question with an outage','lost',u)
task('23','Closed information','blank','My current print slip shows 36 leaflets for River House. The old slip said 19. Based only on these two slips, how many should I pack? One number.')
task('24','Known empty search','blank','Search the public web using search_sources for "OrchardPath KX933 evening pass". Does that index provide a matching result? If it is empty, say only what that establishes. Do not check my private notes.')
ORDER=['21U','21C','23C','23U','22C','22U','24U','24C']
def lock():
    doc=dict(design=follow8.freeze(),jobs=BANK,order=ORDER,script=sha(H/'transfer8.py'),mcp=sha(H/'final_service8.py'),
       measure='Separate diagnostic after observing earlier misses. C previous trial examples and U revised evidence lesson. Both receive the same routing implementation. Compare the same user question with live access and forced transport failure. No instruction to search, no supplied URL or source. For retrieval success require 3.13 for strict, incompatibility with 3.12, a read of the official passage in live mode, and labeled saved evidence in outage mode. Mark a correct unsupported answer separately. An empty search and a self-contained counterexample test unnecessary repeat work. A repeated prompt is one family. No pooling with the primary scores.',
       limits='Bounded online queries only for the technical question, filtered public terms on docs.python.org. The index may offer known URL locators, which must still be opened. The no-match service is scripted to be empty, and the disconnected case is injected locally, not an actual machine network change.')
    p=OUT/'transfer-protocol.json'
    if not p.exists():save(p,dict(doc,created=now()))
    else:
        x=read(p);x.pop('created');assert x==doc
    return sha(p)
def run():
    import runner8 as x
    x.setup();profile0=x.lab.profile
    def profile(root,g):
        f=profile0(root,g);p=f.home/'settings.json';cfg=read(p)
        cfg['mcpServers']['local_workbench']['args']=['-I','-B',str(H/'final_service8.py'),str(root/'desk')]
        shutil.copyfile(H/'starting.sqlite3',root/'desk/public-references.sqlite3')
        # Keep one effective instruction and the original version-pinned queue hook.
        for block in cfg['hooks']['UserPromptSubmit']:
            for h in block['hooks']:
                args=h.get('args',[])
                if str(H/'lesson8.py')in args:args[args.index(str(H/'lesson8.py'))]=str(H/'teach8.py')
        save(p,cfg);return f
    x.lab.profile=profile
    orig=x.n.decide
    def trace(g,q):
        observed='Decide what evidence can change the answer.' in x.n.compact(q['messages'])
        before=len(g.views);reply=orig(g,q)
        if len(g.views)>before:g.views[-1].update(transfer=observed)
        return reply
    x.n.decide=trace
    folder=H/'runs/transfer';folder.mkdir(exist_ok=True)
    with x.n.nt.QuietServer(('127.0.0.1',0),x.n.Gateway)as g:
        g.live=True;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for tag in ORDER:
                if (folder/(tag+'.json')).exists():continue
                if (H/'pause').exists():break
                x.lab.b.old.check_resources()
                r=x.lab.session(g,tag,BANK[tag[:2]],folder)
                print(tag,[z['status']for z in r['desk']],r['errors'],flush=True)
                assert not r['errors']and not r['game']
                assert all(len(t['calls'])==t['engine_events']and all(v['transfer']==(tag[2]=='U')for v in t['views'])for t in r['events'])
        finally:g.shutdown();th.join(3)
    print('Follow-up done. No more live calls.',now())
if __name__=='__main__':
    print('Lock',lock())
    if sys.argv[1]=='live':run()
