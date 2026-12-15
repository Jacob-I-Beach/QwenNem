from install10 import *
import events9 as e
n=e.n;lab=e.lab
NAME='mcp__local_workbench__check_saved_function'
def prepare(profile):
    n.nt.BASE=profile/'trial-profile'
    e.runner8.connected.HOME=profile
    e.runner8.connected.setup();e.attach()
    def instance(root,g):
        f=lab.b.Trial(root,g)
        cfg=read(f.home/'settings.json')
        base=cfg_at(profile)
        cfg['hooks']['PreToolUse']=[cfg['hooks']['PreToolUse'][0]]+[block for block in base['hooks']['PreToolUse']if 'image_routing.py'not in str(block)]
        cfg['hooks']['UserPromptSubmit']=[dict(block,hooks=[h for h in block['hooks']if 'image_routing.py'not in str(h)])for block in base['hooks']['UserPromptSubmit']]
        assert sum('scope10.py'in str(v)for v in cfg['hooks']['UserPromptSubmit'])==1
        assert sum('scope10.py'in str(v)for v in cfg['hooks']['PreToolUse'])==1
        cfg['mcpServers']['local_workbench']['args']=['-I','-B',str(profile/PLUGIN)]
        assert NAME not in cfg['permissions']['allow']
        shutil.copyfile(ROOT/'work/qop8/starting.sqlite3',f.home/'public-references.sqlite3')
        save(f.home/'settings.json',cfg)
        return f
    lab.profile=instance
    def demo(g,q,phase,names):
        if phase=='auxiliary':return lab.b.old.routes.demo(g,q,phase,names)
        no=len(g.views);p=str(g.w/'sample.py')
        def call(k,a):
            t=(k,a)if k in names else ('tool_call',dict(name=k,arguments=a))
            return [re.sub(rb'demo_\d+',('test_'+str(no)).encode(),v)for v in n.cassette(tool=t)]
        if no==1:return call('read_file',dict(file_path=p))
        if no in (2,4):return call(NAME,dict(path='sample.py',function='bump',cases=[dict(args=[4],expected=7)]))
        if no==3:return call('edit',dict(file_path=p,old_string='x+2',new_string='x+3'))
        if no==5:return call('mcp__local_workbench__read_source',dict(url='https://science.nasa.gov/mars/facts/',focus='orbital period Earth days',offline_only=True))
        return n.cassette('Completed the scripted checks.')
    n.demo=demo
def native(profile):
    import grade8
    folder=H/('test-installed'if profile==TRIAL else'test-stage')
    prepare(profile)
    e.batch(folder,{'92':dict(files={'sample.py':'def bump(x):\n    return x+2\n'},prompts=['Please fix bump to add three and verify.'])},['92C'],False,15)
    t=read(folder/'92C.json')['events'][0]
    steps=grade8.calls(t)
    print('actions',[(z['name'],z['error'][:90],z['output'][:76])for z in steps])
    checks=[grade8.result(z) for z in steps if z['name']=='check_saved_function']
    assert t['stop']=='end_turn' and [z.get('passed')for z in checks]==[False,True]
    assert checks[1]['source_sha256']==t['after']['sample.py']and checks[0]['source_sha256']==t['before']['sample.py']
    assert grade8.result(steps[-1])['status']=='snapshot'
    return dict(native_tool_ok=True,offline_source=True,checks_before_after=[False,True],auxiliary=sum(c['phase']=='auxiliary'for c in t['calls']))
def controls(profile):
    with tempfile.TemporaryDirectory() as d:
        home=Path(d);workspace=home/'unit';workspace.mkdir()
        env=dict(os.environ,QWEN_HOME=str(home),QWEN_TURN_TRIAL='1',QWEN_RESEARCH_OFFLINE='1')
        script=[sys.executable,'-I','-B',str(profile/PLUGIN)]
        def run(data,enabled='1',hook=False):
            payload=b'\n'.join(enc(obj)for obj in data)+b'\n'
            proc=subprocess.run([*script,*(['--hook']if hook else[])],input=payload,capture_output=True,check=True,env=dict(env,QWEN_TURN_TRIAL=enabled),timeout=30)
            return [json.loads(x)for x in proc.stdout.splitlines()if x.strip()]
        def rpc(a):return dict(jsonrpc='2.0',id=2,method='tools/call',params=dict(name='check_saved_function',arguments=a))
        req=dict(jsonrpc='2.0',id=1,method='tools/list')
        catalog=lambda flag:{z['name']for z in run([req],flag)[0]['result']['tools']}
        old=catalog('0');assert len(old)==5 and catalog('1')==old|{'check_saved_function'}
        (workspace/'calc.py').write_text('def adjust(q):return sum(q)\n',encoding='utf8')
        a=dict(path='calc.py',function='adjust',cases=[dict(args=[[3,9]],expected=12,iterator=True)])
        ev=dict(hook_event_name='PreToolUse',tool_name=NAME,tool_input=a,cwd=str(workspace))
        assert run([ev],'0',True)==[{}]
        def bind(a):return run([dict(ev,tool_input=a)],'1',True)[0]['hookSpecificOutput']['updatedInput']
        x=bind(a)
        checks=[rpc(a),rpc(dict(x,function='different')),rpc(x),rpc(x),rpc(bind(dict(a,path='../calc.py'))),rpc(bind(dict(a,path=str(workspace/'calc.py'))))]
        ret=run(checks)
        assert [u['result']['isError']for u in ret]==[True,True,False,True,True,True]
        assert json.loads(ret[2]['result']['content'][0]['text'])['passed']
        return dict(guide_only_preserved=True,missing_receipt=True,altered_request=True,valid=True,reuse_rejected=True,traversal_rejected=True,absolute_rejected=True)
if __name__=='__main__':
    where=TRIAL if sys.argv[1]=='installed'else STAGE
    check(where)
    val=controls(where)
    res=native(where)
    evidence=dict(passed=True,manifest=sha(where/MAN),controls=val,**res,
        limits='Scripted agent and scripted auxiliary replies, synthetic code in an isolated profile. Real transient workspace receipts, before and after checks, file edits and offline source retrieval. Original permission configuration in opt-in profile. Actual classifier decisions may still require user approval. No use of ordinary chats.')
    save(OUT/('installed-check.json'if where==TRIAL else'stage-check.json'),evidence)
    print('Verified',sys.argv[1])
