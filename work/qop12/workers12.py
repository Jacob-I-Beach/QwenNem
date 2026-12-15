"""Expose synchronization sensitivity with unchanged weights and fixed expert slots. No system or boot setting changes."""
from base12 import *
import bench12 as b,workerhost12 as host,timeline12
JOBS=[('threads4',4,True),('threads8',8,True),('threads12',12,True),('normal8',8,False)]
def lock():
    src=(H/'stock_trace2.py').read_text()
    assert (H/'workerhost12.py').read_text()==src.replace("'--threads','8'","'--threads',str(WORKERS)").replace('threads=8','threads=WORKERS')+'\nWORKERS=8\n'
    return freeze(OUT/'worker-design.json',dict(script=sha(H/'workers12.py'),host=sha(H/'workerhost12.py'),settings=JOBS,source=sha(H/'gpu_trace2.cpp'),
        after='The initial 512-slot 2048 trace spent over half the generation window in moe_combine, a kernel which can wait on CPU results. This is not a direct count of stalled instructions.',
        prediction='If coordination with CPU experts contributes, changing CPU worker count with the same GPU work should change time per combine and throughput. Run one primer and two 256-token counting slices per process. Screen 4, 8 and 12 workers under 512 fixed slots. Also measure adaptive 8 as a distinct reference. Compare output hashes, traced event counts, cache hits, CPU core equivalents and heat. This is one low-entropy task with high draft acceptance. No everyday setting change.'))
def run(label):
    print(lock(),flush=True)
    with host.reserve(label)as stage:
        for key,n,fixed in JOBS:
            host.WORKERS=n
            p=stage/key
            with host.instance(p,trace=True,chunk=2048,fixed=fixed)as z:
                for idx in range(3):
                    q=b.LONG if idx else 'Write the names of all days of the week in order. Output nothing else.'
                    b.query(z,'generate'+str(idx)if idx else 'primer',[dict(role='user',content=q)],256 if idx else 12,index=idx+1,mark=bool(idx))
            timeline12.run(p)
            for f in ('generate1.trace.json','generate2.trace.json'):assert read(p/f)['valid']
            save(p/'completed.json',dict(mode=key,at=now()))
if __name__=='__main__':
    if len(sys.argv)==1:print(lock())
    else:run(sys.argv[1])
