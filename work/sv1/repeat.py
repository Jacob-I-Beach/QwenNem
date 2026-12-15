"""Paired retry if an installed skill was blocked. Neither primary result is overwritten."""
from run import *
from scope import decision
class WithSkills(nt.Daemon):
    def __init__(self,root,g,arm):
        super().__init__(root,g,arm)
        path=self.home/'settings.json'
        cfg=load(path)
        first=cfg['hooks']['PreToolUse'][0]['hooks'][0]['args']
        assert first[-2]==str(PRIOR/'test_scope.py');first[-2]=str(HERE/'scope.py')
        save(path,cfg)
nt.Daemon=WithSkills

class SkillCheck(Gateway):
    def scripted(self,q,tools):
        if not q['stream']:
            assert not self.server.live and list(tools)==['respond_in_schema']
            assert q['tools'][0]['function']['parameters']==load(HERE/'test-schema.json')
            assert 'source-check' in str(q['messages'])
            # This classifier stub is only for the scripted call to our local text fixture.
            c={'type':'function','id':'test_schema','function':{'name':'respond_in_schema','arguments':'{"shouldBlock":false}'}}
            return self.respond(json.dumps({'model':'qwen4-local','choices':[{'index':0,'message':{'role':'assistant','tool_calls':[c]},'finish_reason':'tool_calls'}]}).encode())
        if any(m['role']=='tool' for m in q['messages']):
            d={'role':'assistant','content':('Received skill.' if 'Identify the product variant' in str(q['messages']) else 'Skill unavailable.')};stop='stop'
        else:
            c={'index':0,'id':'test_633','type':'function','function':{'name':'skill','arguments':'{"skill":"source-check","args":"Check the linked records."}'}}
            d={'role':'assistant','tool_calls':[c]};stop='tool_calls'
        msg=''.join('data: '+json.dumps(dict(id='fake',created=1,model='qwen4-local',object='chat.completion.chunk',choices=[dict(index=0,delta=f,finish_reason=s)]))+'\n\n' for f,s in [(d,None),(dict(),stop)])+'data: [DONE]\n\n'
        self.respond(msg.encode(),'text/event-stream')
def affected():
    todo=[]
    for i in range(1,11,2):
        pair=[load(HERE/'receipts'/(key(j)+'.json')) for j in [i,i+1]]
        if any(e.get('name')=='skill' and e['event']=='tool' and 'Choose an operation within this synthetic project' in str(e.get('value')) for r in pair for e in r['trace']):
            todo.extend([i,i+1])
    return todo

def instrument(live):
    assert load(DEST/'protocol.json')==protocol()
    assert not decision({'tool_name':'skill','tool_input':{'skill':'source-check'}},HERE/'active.txt')
    assert decision({'tool_name':'skill','tool_input':{'skill':'other'}},HERE/'active.txt')
    assert decision({'tool_name':'run_shell_command'},HERE/'active.txt')
    p=dict(reason="An isolation rule in the first pair rejected a normal source-check skill invocation. Replay BOTH sides of every pair affected by a skill denial. Keep all other initial trials. Retain originals as diagnostics. This is an exploratory repair comparison, not an independent test.",
           rule='Replay both conditional variants together if either has a skill denial. Preserve original order. Same limits, prompts and tools. The only change in setup is allowing both existing local text-only skills through the scope hook and absolute reads of their two copied SKILL.md files.',
           hashes={p.name:sha(p.read_bytes()) for p in [HERE/'scope.py',HERE/'repeat.py',DEST/'protocol.json',DAILY/'skills/source-check/SKILL.md',DAILY/'skills/scoped-file-work/SKILL.md']})
    p['permissions']='The real model classifier still operates on live requests. No daily permissions changed.'
    config=DEST/'skill-retest-v4.json'
    if config.exists():assert p==load(config)
    elif not live:save(config,p)
    else:raise ValueError("Run skill test before GPU")
    indices=affected() if live else [1]
    if live:print('Affected trial numbers:',indices,flush=True)
    with nt.QuietServer(('127.0.0.1',0),SkillCheck) as g:
        g.live=live;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for i in indices:
                ident='c%02d'%i if live else 'skill-test-v4'
                if live and (HERE/'receipts'/(ident+'.json')).exists():continue
                if live:
                    from fork import wait_idle
                    wait_idle()
                r=run_one(g,protocol()['trials'][i-1],ident)
                if not live:
                    print(r['final'],flush=True)
                    assert r['final']=='Received skill.'
                else:
                    assert not any(e.get('name')=='skill' and e['event']=='tool' and 'Choose an operation within this synthetic project' in str(e.get('value')) for e in r['trace'])
        finally:g.shutdown();th.join(3)
    log('Skill retest finished',live)
if __name__=='__main__':instrument('live' in sys.argv)
