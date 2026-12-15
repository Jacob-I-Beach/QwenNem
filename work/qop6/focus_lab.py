"""Native optional self-routing test. Annotation from the same deployed student is charged to the live turn."""
from base import *
import sys,threading,hashlib,json
import focus
def hook(cfg,script,exe,record=None):
    spec={'type':'command','command':str(exe),'args':['-I','-B',str(script)]+(['--fixture',str(record)]if record else []),'timeout':13}
    target=cfg.setdefault('hooks',{}).setdefault('UserPromptSubmit',[])
    item={'matcher':'.*','hooks':[spec]}
    if item not in target:target.append(item)
    return cfg
def freeze():
    file=OUT/'focus-lock.json'
    checks=0
    for label in focus.HINT:
        assert bool(focus.hint(label))==(label!='other')
        if focus.hint(label):assert sorted(focus.hint(label)['hookSpecificOutput'])==['additionalContext','hookEventName']
        checks+=1
    for x in ('','  ',None,'x'*2601,'data:image/png,foo','data:video/fake;base64,abc','<attachment>'):
        assert focus.request({'hook_event_name':'UserPromptSubmit','submitted_prompt':x})is None
        checks+=1
    for item in ({'hook_event_name':'Stop','submitted_prompt':'one'},{'hook_event_name':'UserPromptSubmit','submitted_prompt':'one','source':{'session_id':'child'}}):
        assert focus.request(item)is None;checks+=1
    assert not focus.hint('change the world')
    assert focus.request({'hook_event_name':'UserPromptSubmit','submitted_prompt':'A'})=='A'
    checks+=2
    d=dict(sha256=sha(HERE/'focus.py'),driver=sha(HERE/'focus_lab.py'),control_assertions=checks,labels=focus.HINT,system=focus.SYSTEM,
      design='Exploratory follow-up conceived after observing the first part of the primary trial. Freeze behavior before authoring new tasks. Compare ordinary native calls with a local UserPromptSubmit hook giving the same model only the user request and a short menu. Feed only a fixed advisory sentence to the ordinary full Desktop agent. No grammar on the primary answer, no tools removed, no additional authority. The menu cannot execute an operation. No extra state hook in either arm. Count the extra inference in time and tokens. Fixed order counterbalance by pair. Decline default promotion without clear benefit and separate replication.')
    if not file.exists():save(file,dict(d,created=utc()))
    else:
        x=read(file);x.pop('created');assert x==d
    return sha(file)
def play(tasks,ids):
    import bridge as b
    n=b.n;oldsave=n.save
    folder=HERE/'focus-receipts';folder.mkdir(exist_ok=True)
    n.JOBS=tasks
    def save_trial(p,d):
        oldsave(folder/p.name if p.parent==HERE/'receipts'else p,d)
    class Study(b.Trial):
        def __init__(self,root,g):
            arm=g.arm
            g.arm='A'
            try:super().__init__(root,g)
            finally:g.arm=arm
            g.focus_receipt=root/'intent.json'
            if arm=='F':
                f=self.home/'settings.json';cfg=read(f)
                save(f,hook(cfg,HERE/'focus.py',sys.executable,g.focus_receipt))
    def receive(g,q):
        if 'classification'in g.flags:return b.dispatch(g,q)
        if g.arm=='F':
            if g.focus_receipt.exists():
                result=read(g.focus_receipt)
                expected=hashlib.sha256(json.dumps(focus.payload(g.case['prompt']),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
                assert result['request_sha256']==expected
                label=result['label']
                g.flags['classification']=dict(label=label,seconds=result['seconds'],hint_present=bool(focus.HINT.get(label)) and focus.HEADER in n.compact(q['messages']))
                g.calls.append({'phase':'request_reader','effort':'none','usage':result['usage'],'sha256':expected,'duration':result['seconds']})
            else:g.flags['classification']={'label':'unavailable','hint_present':False}
        else:g.flags['classification']={'label':'control','hint_present':False}
        return b.dispatch(g,q)
    n.save=save_trial;n.Study=Study;n.decide=receive
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=True;th=threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for key in ids:
                dest=folder/(key+'.json')
                if dest.exists():continue
                if (HERE/'pause').exists():break
                b.old.check_resources();n.run_one(g,key)
                x=read(dest)
                n.log('Extra role check',key,x['flags'].get('classification'),x['errors'])
                assert not x['errors'] and x['engine_events_in_interval']==len(x['calls'])and not x['game_seen']
                assert all(v['neutral'] and not v['guidance'] and not v['records']for v in x['flags']['model_view'])
        finally:g.shutdown();th.join(3)
    print('End of focus probe',utc(),flush=True)
if __name__=='__main__':print(freeze())
