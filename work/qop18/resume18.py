"""Compare the recorded placement and all counters exactly while retaining wall-clock differences separately."""
from paths18 import *
import scale18 as sc
lab=sc.lab
def validate(tag):
    a=read(OUT/(tag[:3]+'.json'))
    b=read(OUT/(tag+'.json'))
    assert b['binary']==sha(sc.ALT)and b['profile']==a['profile']
    ta=a['meta'][1].pop('micros');tb=b['meta'][1].pop('micros')
    assert a['meta']==b['meta'] and ta>=0 and tb>=0
    return [ta,tb]
def run():
    assert sc.plan()==sha(OUT/'scale-plan.json')
    assert sc.summary('cal1')['original_equal']==12
    freeze(OUT/'scale-amendment.json',dict(file=sha(H/'resume18.py'),before=sha(OUT/'cal1.json'),timers=validate('cal1'),
       reason='The first run finished. Validation compared two elapsed microsecond readings as if they were part of the expert membership. Preserve both times, require every other field to match, retain the first 12 results including controls. No changes to interventions, selection or scoring.'))
    sc.install()
    with lab.st.reserve('scale')as root:
        for tag in sc.SCHEDULE:
            if not (OUT/(tag+'.json')).exists():
                def popen(*a,**kw):
                    kw['env']['Q18_ROUND']=tag[-1]
                    return sc.subprocess.Popen(*a,**kw)
                lab.subprocess=sc.types.SimpleNamespace(Popen=popen,DEVNULL=sc.subprocess.DEVNULL,CREATE_NO_WINDOW=sc.subprocess.CREATE_NO_WINDOW,TimeoutExpired=sc.subprocess.TimeoutExpired,STDOUT=sc.subprocess.STDOUT)
                lab.probe(root/tag,sc.items(tag),sc.probe18.sets()[tag[:3]][0])
            print(tag,validate(tag),sc.summary(tag),flush=True)
    sc.analyze()
if __name__=='__main__':run()
