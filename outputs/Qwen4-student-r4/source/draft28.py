"""Secondary two-by-two replay of the actual two-block failure. Placement and draft depth vary separately."""
from base28 import *
import benchmark28 as b
import draft_instance28 as drv
r=b.rt
def plan():
    return freeze(OUT/'draft-plan.json',dict(source=sha(H/'draft28.py'),instance=sha(H/'draft_instance28.py'),initial=sha(OUT/'results.json'),
       inputs=['04','07','26','30'],variant='upper',schedule=[['numbers',1],['story',0],['story',1],['numbers',0]],
       purpose='Exploratory. The CLI did not reproduce the short termination on Amber Table. Repeat with the HTTP chat interface at both draft depths and both fixed preloads. 04 is the case of interest, followed by three exposed acquisition failures. Same 963 slots and request bytes. No change to the daily server flags.'))
def run():
    plan();reg=read(OUT/'draft-plan.json');bank=read(OUT/'test-inputs.json')['subjects']
    jobs=[(bank[k],'lookup')for k in reg['inputs']]
    standard=r.st.instance;original=r.srv.config
    with r.st.reserve('draft')as temp:
        try:
            for arm,n in reg['schedule']:
                name=arm+str(n);f=OUT/f'draft/{name}.json'
                if f.exists():continue
                def new(*a,**kw):
                    assert kw['mtp']==1
                    return drv.experiment(*a,**dict(kw,mtp=n))
                r.st.instance=new
                r.srv.config=lambda tag:original(arm)if tag=='numbers'else original(tag)
                result=b.run_one(temp/name,'upper',jobs)
                result['config']['arm']=arm
                assert result['config']['policy']==original(arm)
                save(f,result);print(name,[(v['id'],v['answer'][:18],v['exact'])for v in result['rows']],flush=True)
        finally:
            r.st.instance=standard
            r.srv.config=original
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
