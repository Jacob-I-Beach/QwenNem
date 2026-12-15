"""Replay a model-visible workspace change in a first-action diagnostic. No tool can run. No stored user payloads."""
from policy9 import *
import cases9,copy,types
MASK=r'run-.{8}\\\\chats\\\\conversation-[a-f0-9]{64}'
def norm(q):
    return re.sub(MASK,'<active>',n.compact(q))
def synth():
    setup()
    q0=[]
    def capture(g,q,phase,names):
        if phase=='ordinary':q0.append(copy.deepcopy(q))
        return n.cassette('Scripted fixture.')
    n.demo=capture
    batch(H/'capture',cases9.jobs(),['12C'],False)
    assert len(q0)==1
    message=q0[0];template=n.compact(message)
    expected=read(H/'runs/12C.json')['events'][0]['calls'][0]['normalized']
    assert expected==read(H/'runs/12S.json')['events'][0]['calls'][0]['normalized']
    assert digest(norm(message).encode())==expected
    found=re.findall(MASK,template)
    assert found and len(set(found))==1
    return template,found[0]
def inputs(template,old):
    # Identity and order of all other bytes including final user text are held fixed within each set.
    q=cases9.jobs()['12']['prompts'][0]
    prompts=dict(label=q,file='The old crate label was HAZEL. The replacement label is recorded in current.txt. What word is on the current label? One word only.')
    assert template.count(q)==1
    for g in ('label','file'):
        for i in ([0,1,2,3,3,2,1,0]if g=='label'else[3,1,0,2]):
            key=digest(('qwen-identity-dec13-fixture-'+str(i)).encode())
            new='run-'+key[:8]+r'\\chats\\conversation-'+key if i!=3 else r'run-workroom\\chats\\active'
            w=template.replace(old,new).replace(q,prompts[g]);val=json.loads(w)
            assert n.compact(val)==w
            yield g,i,val
def run():
    template,old=synth()
    queue=list(inputs(template,old))
    spec=dict(scope='After the main experiment exposed a disagreement before intervention. Does changing the synthetic workspace identifier affect the initial move? Only the folder label changes within each prompt. Use the first request from a clean fixture and verify its normalized hash against both original arms. Direct localhost replay. No tool is executed. Includes the exposed question and a file-required change. No transfer or complete-agent claim.',
      conditions='Three full-length pseudorandom workspace paths and one short neutral alias. Original question twice in reverse order, plus one file-required control per path. Same underlying model, exact seeds and inference settings, cache may vary. Count correct immediate ACORN responses and relevant local file-directed first moves. A first read can require tool discovery. Compare again on exact repeats.',
      script=sha(H/'prefix9.py'),observed_normalized=digest(norm(json.loads(template)).encode()),requests=[dict(group=g,variant=i,sha256=digest(n.compact(payload).encode()))for g,i,payload in queue])
    print('Prefix design',freeze(OUT/'prefix-design.json',spec),flush=True)
    if '--live'not in sys.argv:return
    assert len(list((H/'runs').glob('*.json')))==24
    for j,(g,i,q)in enumerate(queue):
        p=H/'first'/(str(j).zfill(2)+'.json')
        if p.exists():continue
        if (H/'pause').exists():break
        lab.b.old.check_resources()
        offset=len(n.read_ledger())
        ctx=types.SimpleNamespace(calls=[],live=True,start=time.monotonic(),cancel=False)
        wire,answer,op,why=n.generate(ctx,q,'alias')
        dt=lab.clock(ctx);c=ctx.calls[0]
        assert c['sha256']==spec['requests'][j]['sha256']
        for _ in range(20):
            events=n.read_ledger()[offset:]
            if events:break
            time.sleep(.1)
        r,=events
        assert r['completion_tokens']==c['usage']['completion_tokens']
        actions=lab.action_names(wire)if op else[]
        receipt=dict(step=j,group=g,variant=i,sha256=c['sha256'],actions=actions,reply=answer[:340],finish=why,tokens=r['completion_tokens'],cached=r['cached_tokens'],prompt=r['prompt_tokens'],seconds=dt,
          exact=bool(not op and answer.strip(' .!*\x60"\n').lower()=='acorn'),read_move=bool(any(a in ('read_file','glob','list_directory','grep_search')or a.endswith('workspace_inventory') for a in actions)))
        save(p,receipt)
        print('first move',j,g,i,actions,receipt['exact'],dt,flush=True)
    assert n.idle()
    print('Prefix calls finished',now(),flush=True)
if __name__=='__main__':run()
