"""Native Desktop agent in disposable folders. A question can earn an ordinary follow-up user message.
The study never grants a pending permission or follows instructions from a user file."""
from base11 import *
import driver10,checks11 as c,copy,tempfile
lab=driver10.lab;n=driver10.n;e=driver10.e
def setup(place):
    driver10.setup(place)
    before_profile=lab.profile
    def profile(root,g):
        f=before_profile(root,g)
        desk=root/'desk';cfg=read(f.home/'settings.json')
        cfg['mcpServers']['local_workbench']['args']=['-I','-B',str(H/'server11.py'),str(desk)]
        cfg['permissions']['allow'].append('mcp__local_workbench__run_project_checks')
        for k in ('UserPromptSubmit','PreToolUse','PostToolUse'):
            cfg['hooks'].setdefault(k,[]).append(dict(matcher='.*',hooks=[dict(type='command',command=sys.executable,args=['-I','-B',str(H/'trace11.py'),str(desk)],timeout=5)]))
        save(f.home/'settings.json',cfg)
        save(desk/'opts.json',dict(function=g.item['function'],arm=g.condition))
        return f
    lab.profile=profile
    base=lab.turn
    before_dispatch=n.decide
    def dispatch(g,q):
        old=len(g.views)
        blob=n.compact(q.get('messages',[]))
        try:return before_dispatch(g,q)
        finally:
            if len(g.views)>old:
                g.views[-1].update(initial_evidence=g.initial_report['files']['engine.py']in blob,rich='A mismatch may come from the program' in blob,
                    tool_listed='run_project_checks'in (n.compact(q.get('tools',[]))+blob))
    n.decide=dispatch
    def turn(g,i,text,pipe):
        desk=g.f.root/'desk'
        if i==0:
            start=time.monotonic()
            g.initial_report=c.initial(g.w,g.item['function'])[g.condition]
            g.prep=round(time.monotonic()-start,5)
            save(desk/'receipt.json',g.initial_report)
        else:
            assert i==1
            g.f.observer.update(events=[],lines=0,lost=False)
        x=base(g,i,text,pipe)
        x['artifacts']=c.observed_files(g.w)
        x['writes']=[]
        for name,k in [('writes','writes'),('executions','suites')]:
            p=desk/(name+'.jsonl')
            z=[json.loads(line)for line in p.read_bytes().splitlines()] if p.exists()else[]
            if not i:setattr(g,'last_'+k,0)
            x[k]=z[getattr(g,'last_'+k):]
            setattr(g,'last_'+k,len(z))
        if i==0:
            x['initial_report']=g.initial_report;x['initial_check_s']=g.prep
            question=x['cards'] or '?'in x['final']
            reply=g.item.get('clarification')
            if reply and x['stop']in ('question','end_turn')and question and not x['writes'] and not x['changed']:
                g.item['prompts'].append(reply)
                x['followup']='scripted clarification as new user turn'
        return x
    lab.turn=turn
    begin=lab.session
    lab.session=lambda g,tag,item,folder:begin(g,tag,copy.deepcopy(item),folder)
def demo(g,q,phase,names):
    if phase=='auxiliary':return lab.b.old.routes.demo(g,q,phase,names)
    def call(k,a):
        t=(k,a)if k in names else('tool_call',dict(name=k,arguments=a))
        return [re.sub(rb'demo_\d+',('run%d_%d'%(g.turn,len(g.views))).encode(),v)for v in n.cassette(tool=t)]
    j=len(g.views);path=lambda x:str(g.w/x)
    if g.turn==0 and g.key=='92':
        return call('ask_user_question',dict(questions=[dict(header='Mode',question='Which mode applies?',multiSelect=False,options=[dict(label='One',description='First'),dict(label='Two',description='Other')])]))
    if j==1:return call('read_file',dict(file_path=path('SPEC.md')))
    if j==2:return call('read_file',dict(file_path=path('engine.py')))
    if j==3:return call('edit',dict(file_path=path('engine.py'),old_string='x+2',new_string='x+3'))
    if j==4:return call('mcp__local_workbench__run_project_checks',{})
    return n.cassette('Verified.')
def run(bank,order,folder,live):
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as tmp:
        setup(Path(tmp).resolve())
        n.demo=demo
        e.batch(H/folder,bank,order,live=live,limit=16)
        if live:print('GPU idle',n.idle(),now(),flush=True)
def pilot():
    a=dict(function='bump',prompts=['Fix the test project.'],files={c.CODE:'def bump(x):return x+2\n',c.TEST:'[{"args":[5],"expected":8}]\n',c.SPEC:'Use plus three.'})
    b=copy.deepcopy(a);b['files'][c.SPEC]='Unclear mode.';b['clarification']='Use plus three. Please finish.'
    run({'91':a,'92':b},['91C','91E','92E'],'pilot',False)
    for tag in ['91C','91E','92E']:
        rec=read(H/'pilot'/(tag+'.json'));ev=rec['events']
        assert len(ev)==(2 if tag=='92E'else 1)
        last=ev[-1]
        print(tag,[s['stop']for s in ev],[(z['event'],z['name'])for z in last['writes']],last['suites'],ev[0]['views'][0])
        assert last['suites'][-1]['passed']and last['stop']=='end_turn'and len(last['writes'])==2
        assert all(v['initial_evidence']and v['rich']==(tag[-1]=='E') for v in ev[0]['views'])
if __name__=='__main__':
    if '--live'in sys.argv:
        import jobs11,score11
        print('Protocol',score11.lock(),flush=True)
        assert n.idle()and not n.game()
        run(jobs11.bank(),jobs11.ORDER,'runs',True)
    else:pilot()
