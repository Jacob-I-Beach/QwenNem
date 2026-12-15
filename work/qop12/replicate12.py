"""Preserve real adaptive placement tradeoffs on a longer-context repeat."""
from base12 import *
import bench12 as b
def eligible(where):
    baseline=read(where/'matched/cold32768-1.json');t=read(where/'wide/cold32768-1.json')
    return (t['input_rate']>=1.1*baseline['input_rate']and t['config']['slots']==baseline['config']['slots']and
      all(read(where/'wide'/('cold'+v+'.json'))['recall']and read(where/'wide'/('warm'+v+'.json'))['bridge']for v in ('4096-1','32768-1','4096-2')))
def run():
    path=b.ROOT_BENCH/'measured'
    assert eligible(path)
    assert sha(b.EXE)==read(OUT/'protocol.json')['engine']
    freeze(OUT/'adaptive-repeat.json',dict(plan=sha(OUT/'replication-plan.json'),script=sha(H/'replicate12.py'),fixed_criterion=True,
          method='Same input, stream, startup warm-up and duration definitions as adaptive with chunk 2048. Release uses its ordinary expert placement, so extra batch scratch can cost cache slots. No fixed slot intervention.'))
    with b.reserve('confirm')as stage:
        with b.instance(stage/'adaptive-wide',fixed=False,chunk=4096)as z:b.runset(z,b.documents(),'adaptive')
if __name__=='__main__':run()
