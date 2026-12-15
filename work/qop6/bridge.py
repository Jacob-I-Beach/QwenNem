"""Run the pinned native Windows agent in a fresh temporary profile and neutral workspace path."""
from base import *
import sys,tempfile,types,threading,time,re
from adapter import install_in_copy
import role
sys.path.insert(0,str(HERE.parent/'qop5'))
import desktop as old
n=old.n
sys.path.insert(0,str(HERE))
n.HERE=HERE
n.tempfile=types.SimpleNamespace(TemporaryDirectory=lambda **kw:tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True))

class Trial(n.Study):
    def __init__(self,root,g):
        super().__init__(root,g)
        f=self.home/'settings.json'
        config=install_in_copy(read(f),HERE/'role.py',g.arm)
        save(f,config)
n.Study=Trial

def dispatch(g,q):
    assert q['model']=='qwen4-local'
    tools=[x['function']['name']for x in q.get('tools',[])if 'function'in x]
    if 'mcp__local_workbench__read_source'not in tools:return n.generate(g,q,'auxiliary')[0]
    if q.get('reasoning_effort')=='none'and '[SUGGESTION MODE:'in str(q['messages'][-1]):
        g.flags['suggestions_suppressed']=True
        return b''.join(n.cassette(''))
    assert q.get('stream')and q.get('reasoning_effort')=='xhigh'and not q.get('grammar')
    blob=n.compact(q['messages'])
    chunks=[n.compact(m) for m in q['messages']]
    found=sum('Identify the outcome they want now.'in m for m in chunks)
    pattern='Local action record. '
    turns=[m for m in chunks if pattern in m]
    ev=dict(guidance=found,records=len(turns),neutral=ROOT.name not in blob,prior_tools=sum(m['role']=='tool'for m in q['messages']),
            write_notice='A change was acknowledged.'in blob,readback_notice='A read followed an acknowledged change'in blob,
            failed_notice='This operation has no confirmed result.'in blob,calc_notice='The calculation ran.'in blob,
            latest_user_present=g.case['prompt'] in '\n'.join(str(m)for m in q['messages']) or n.compact(g.case['prompt'])[1:-1]in blob)
    g.flags.setdefault('model_view',[]).append(ev)
    q.update(seed=607129,temperature=0,thinking_budget=896,max_tokens=1536,stream_options={'include_usage':True})
    q.setdefault('chat_template_kwargs',{})['enable_thinking']=True
    data,text,action,finish=n.generate(g,q,'ordinary')
    ev.update(action=action,finish=finish,answer_hash=digest(text.encode()))
    return data
n.decide=dispatch
def demo(g,q,phase,names):
    if 'respond_in_schema'in names:return old.routes.demo(g,q,phase,names)
    prev=[m for m in q['messages']if m['role']=='tool']
    p=str(g.mock_folder/'sample.ini')
    if not prev:return n.cassette(tool=('read_file',{'file_path':p}))
    if len(prev)==1:return n.cassette(tool=('edit',{'file_path':p,'old_string':'color=mint','new_string':'color=red'}))
    if len(prev)==2:return [b.replace(b'demo_9',b'demo_final_read')for b in n.cassette(tool=('read_file',{'file_path':p}))]
    return n.cassette('Sample color is red.')
n.demo=demo
def play(live,bank,order):
    n.JOBS=bank
    folder=HERE/('receipts'if live else 'smoke');folder.mkdir(exist_ok=True)
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=live
        th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for tag in order:
                if live:
                    if (folder/(tag+'.json')).is_file():continue
                    if (HERE/'pause').exists():break
                    old.check_resources()
                n.run_one(g,tag)
                r=read(folder/(tag+'.json'))
                states=r['flags'].get('model_view',[])
                n.log('Receipt',tag,'hooks',[(v['guidance'],v['records'])for v in states],'errors',r['errors'])
                assert not r['errors'],r['errors']
                if live:
                    assert r['engine_events_in_interval']==len(r['calls'])and not r['game_seen']
                else:
                    print('Scripted',states)
                    assert r['completed']and r['files_after']=={'sample.ini':'color=red\n'} and len(states)==4
                assert all(v['neutral']and v['latest_user_present']and bool(v['guidance'])==(g.arm!='A')for v in states)
                if tag[-1]!='E':assert not any(v['records']for v in states)
                if tag=='00E':assert states[-1]['write_notice']and states[-1]['readback_notice']
        finally:g.shutdown();th.join(4)
    n.log('Native sequence complete')
if __name__=='__main__':
    bank={'00':dict(prompt='Set color to red in sample.ini and verify.',files={'sample.ini':'color=mint\n'},notes={},docs={})}
    play(False,bank,['00E','00P','00A'])
