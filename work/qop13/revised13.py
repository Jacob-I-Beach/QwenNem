from paths13 import *
import test13 as t,screen13 as s,grade13 as g,contextlib
stock=t.stock
def design():
    return freeze(OUT/'screen-revision.json',dict(after=sha(OUT/'screen-plan.json'),basis='The initial adaptive run fell back twice, missing headroom after resizing, once on the long continuation and once at 32K. All six initial switch events and both skips retained. Repeat all four conditions from fresh profiles with one new binary. Keep earlier size, check and selection criteria. Add two short controls for a simulated margin rejection and a deliberately forced retry. Both are outside the score.',
        policy='Budget the measured scratch delta plus the requested memory reserve plus 64 MiB. Check available memory after shrinking. Shrink once more by measured shortfall plus 96 MiB if necessary. Fall back to small if still short. Restore only within available memory and the original ceiling. Do not let a transitory small budget become a permanent ceiling.',
        binary=sha(H/'flex.exe'),patch=sha(OUT/'flex.patch'),runner=sha(H/'revised13.py'),judge=sha(H/'grade13.py'),old=sha(OUT/'phase.patch'),conditions=s.SCREEN))
original=t.settings
def settings(key):
    exe,chunk,small=original('dynamic'if key=='retry'else key)
    return (H/'flex.exe'if exe==H/'phase.exe'else exe,chunk,small)
def attach():
    t.settings=settings
def get(group):
    root=H/'measured'/group
    q=g.receipt(group)
    measures=g.assess(q)
    save(OUT/(group+'.json'),q)
    return q,measures
def start():
    print('Revision',design(),flush=True);attach()
    q,first=get('screen')
    assert sum(x['outcome']=='fallback'for x in first)==2
    pilot,_=get('pilot')
    data=t.b.documents()
    with stock.reserve('revised')as root:
        for kind in [*s.CONTROL,'retry','recover']:
            folder=root/(('control-'+kind)if kind in s.CONTROL else kind)
            if kind=='retry':os.environ['RS_PHASE_TEST_RETRY']='1'
            else:os.environ.pop('RS_PHASE_TEST_RETRY',None)
            with t.serve(folder,kind,kind in s.CONTROL)as z:
                if kind in s.CONTROL:assert z['config']['slots']==512
                t.primer(z);x,y,_=t.longpair(z,data,4096)
                assert x['recall']and y['bridge']
            stats=t.phases(folder);save(folder/'phases.json',stats)
            print('Check',kind,[x['event']for x in stats],flush=True)
            if kind=='retry':assert [v['event']for v in stats]==['setup','keep','retry','in','out','keep']
            if kind=='recover':assert any(z['event']=='skip'and z['reason']=='postcheck'for z in stats)
        for kind in s.SCREEN:
            folder=root/kind
            with t.serve(folder,kind)as z:
                t.drill(z,data)
                for i in (1,2):t.longpair(z,data,32768,i)
            events=t.phases(folder)
            save(folder/'phases.json',events)
            print(kind,[(x['event'],x.get('slots'),x.get('total_ms'))for x in events],flush=True)
    revised,rows=get('revised')
    results=g.screen(revised)
    save(OUT/'screen-results.json',results)
    print('Screen',results['selected'],results['table'],flush=True)
if __name__=='__main__':start()
