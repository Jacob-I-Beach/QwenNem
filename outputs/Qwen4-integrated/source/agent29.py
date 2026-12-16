"""Counterbalanced, real native Desktop backend. No writes outside throwaway projects or private experiment logs."""
from base29 import *
import runtime28 as r,desktop19 as d,analysis19
import policy29 as policy
r.st.ROOT_BENCH=RUN
def setup(outer):
    d.install(outer)
    old=d.lab.profile;gen=d.n.generate
    def profile(root,g):
        plus=mapping(g.ticket[-1])[1]
        g.condition='I'if plus else'B'
        x=old(root,g)
        file=x.home/'settings.json';cfg=read(file)
        work=cfg['mcpServers']['local_workbench']
        assert Path(work['args'][2]).name=='service10.py'
        work['args'][2]=str(H/'desk29.py')
        db=root/'desk/index.json'
        cat=read(db);assert cat==g.item.get('catalog',{})and 'mode'not in cat
        save(db,dict(cat,intervention='reader'if plus else''))
        if plus:
            with (x.home/'QWEN.md').open('a',encoding='utf8')as f:f.write('\n\n'+policy.GUIDE+'\n')
        else:
            cfg['permissions']['allow']=[t for t in cfg['permissions']['allow']if 'check_saved_function'not in t]
            for group in cfg['hooks']['PreToolUse']:
                group['hooks']=[i for i in group['hooks']if 'queue_hook.py'not in str(i)]
            cfg['hooks']['PreToolUse']=[v for v in cfg['hooks']['PreToolUse']if v['hooks']]
        assert 'test_scope.py'not in str(cfg) and 'scope.py'in str(cfg)
        assert ('hook15.py'in str(cfg))==plus
        assert ('queue_hook.py'in str(cfg))==plus
        save(file,cfg)
        return x
    d.lab.profile=profile
    def generate(g,q,phase):
        if phase!='ordinary':return gen(g,q,phase)
        view=g.views[-1];plus=mapping(g.ticket[-1])[1]
        user=g.case['prompt']
        if g.mid and g.mid.get('observed'):user=g.item['mid']['text']
        opts=dict(effort='xhigh',intent='standard',menu=[t['function']['name'].split('__')[-1] for t in q.get('tools',[]) if 'function'in t],cue='')
        b=q
        if plus:b,opts=policy.arrange(q,user,g.views[:-1])
        assert ('check_saved_function'in opts['menu'])==plus
        view['policy']=dict(opts,retry=False,input=digest(enc(q)),sent=digest(enc(b)),guide=policy.GUIDE[:65] in str(b['messages']))
        packet=gen(g,b,phase)
        if plus and policy.retry_ok(g,packet,d.lab.clock(g)) and b['reasoning_effort']=='xhigh':
            view['policy']['retry']=True
            alt=gen(g,policy.fallback(b),'read-retry')
            if alt[2]and(alt[3]!='tool_calls'or not all(n.split('__')[-1]in policy.READ for n in d.lab.action_names(alt[0]))):return packet
            return alt
        return packet
    d.n.generate=generate
def smoke():
    projects={'95':dict(prompts=['What does my memo say?'],files={'memo.txt':'Probe found.'})}
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as folder:
        setup(Path(folder).resolve())
        tags=['95A','95B','95C'];dest=H/'smoke'
        d.drv.e.batch(dest,projects,tags,False,limit=16)
    ev=[read(dest/(tag+'.json'))['events'][0]for tag in tags]
    assert all(x['stop']=='end_turn'and x['final']=='Probe found.'and not x['changed']and 'Probe found.'in str(x['trace'][:-1])for x in ev)
    assert ev[0]['calls'][0]['sha256']==ev[1]['calls'][0]['sha256']!=ev[2]['calls'][0]['sha256']
    print([(v['views'][0]['policy']['guide'],v['views'][0]['policy']['menu']) for v in ev][:1])
    assert [v['views'][0]['policy']['guide']for v in ev]==[False,False,True]
    print('Smoke OK',now())
if __name__=='__main__':smoke()
