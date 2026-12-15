"""Second independent pair, prompted by observed diagnostic timeout. No substituted grades."""
from paths7 import *
from tasks7 import TASKS
def freeze():
    d=dict(reason='The ordinary edit followed by advice test reached a 90 s deadline on a pending skill. Run the original two conditions in reverse order with fresh sessions and exactly the same rules, leaving original results intact.',order=['05T','05A'],source=sha(HOME/'repeat.py'),primary=sha(OUT/'protocol.json'))
    dest=OUT/'repeat-lock.json'
    if not dest.exists():save(dest,dict(d,created=now()))
    else:
        x=read(dest);x.pop('created');assert x==d
    return d
def run():
    import agent7 as lab
    n=lab.n
    folder=HOME/'repeat';folder.mkdir(exist_ok=True)
    with n.nt.QuietServer(('127.0.0.1',0),n.Gateway)as g:
        g.live=True;thread=lab.threading.Thread(target=g.serve_forever,daemon=True);thread.start()
        try:
            for tag in freeze()['order']:
                if (folder/(tag+'.json')).exists():continue
                lab.b.old.check_resources()
                r=lab.session(g,tag,TASKS['05'],folder)
                assert not r['errors']and not r['game']
        finally:g.shutdown();thread.join(2)
    print('All live inference complete.',now(),flush=True)
if __name__=='__main__':
    import sys
    print(freeze(),flush=True)
    if sys.argv[1]=='live':run()
