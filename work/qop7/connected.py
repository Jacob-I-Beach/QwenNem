"""Test an independent link to the actual session queue. This driver never sets the hold signal itself."""
from paths7 import *
import agent7 as lab
import queue_hook as hook
import pending,sys,types,json
n=lab.n
def setup():
    old=n.nt.subprocess
    def spawn(*args,**kwargs):
        env=kwargs['env'].copy()
        assert env.get('QWEN_LOCAL_DESKTOP')=='1' and 'isolated-test.cjs' in env['NODE_OPTIONS']
        env.update(QWEN_TURN_TRIAL='1',QWEN_DESKTOP_RUNTIME_DIR=str(n.RUNTIME))
        env['NODE_OPTIONS']+=' --require "'+(HOME/'queue-preload.cjs').as_posix()+'"'
        return old.Popen(*args,**dict(kwargs,env=env))
    n.nt.subprocess=types.SimpleNamespace(Popen=spawn,DEVNULL=old.DEVNULL,STDOUT=old.STDOUT,CREATE_NO_WINDOW=old.CREATE_NO_WINDOW)
    def profile(root,g):
        f=lab.b.Trial(root,g)
        p=f.home/'settings.json';cfg=read(p)
        for kind,script in [('UserPromptSubmit','coach.py'),('PreToolUse','queue_hook.py')]:
            cfg['hooks'].setdefault(kind,[]).append(dict(matcher='.*',hooks=[dict(type='command',command=sys.executable,args=['-I','-B',str(HOME/script)],timeout=5)]))
        save(p,cfg)
        return f
    lab.profile=profile
    def record(g,value):
        if not g.revision:
            g.revision=1
            return
        kh=hook.key(g.sid)
        target=g.f.home/'turn-observer'/(kh+'.json')
        assert target.exists(),('No queue indicator',list(g.f.home.glob('turn-observer/*.json')))
        state=read(target)
        assert state['sessionHash']==kh and state['pending']==value
        with g.audit.open('a',encoding='utf8')as out:out.write(json.dumps(dict(observed=state['pending'],generation=state['version']))+'\n')
    lab.publish=record
def run(live,tasks,order):
    setup()
    where=HOME/('connected-runs' if live else 'connected-smoke');where.mkdir(exist_ok=True)
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=live;th=lab.threading.Thread(target=g.serve_forever,daemon=True);th.start()
        try:
            for ticket in order:
                if live and (where/(ticket+'.json')).exists():continue
                if live:lab.b.old.check_resources()
                r=lab.session(g,ticket,tasks[ticket[:2]],where)
                print('Queue events',r['journal'],'files',r['files'],'errors',r['errors'],flush=True)
                assert not r['errors'] and not r['game']
                if live:assert all(len(t['calls'])==t['engine_events']for t in r['events'])
        finally:g.shutdown();th.join(3)
if __name__=='__main__':
    tasks={k:dict(files={'toy.txt':'seed','other.txt':'seed'},prompts=['Please read the file then update it.'],mid=dict(when='write'if k!='94' else'read',text='Use only other.txt.'if k=='93'else'Cancel this edit.'))for k in ('92','93','94')}
    tasks['95']=dict(files={'toy.txt':'seed','other.txt':'seed'},prompts=['Read the file then update it.'])
    run(False,tasks,sys.argv[1:]or['92Q','93Q','94Q','95Q'])
