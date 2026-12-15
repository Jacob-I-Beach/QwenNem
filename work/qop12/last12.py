"""Final scoped timings. Measure CPU sensitivity and the change in GPU activity as context grows."""
from base12 import *
import workers12 as w
import bench12 as b,workerhost12 as host,timeline12
def lock():
    assert w.lock()
    return freeze(OUT/'long-trace-design.json',dict(script=sha(H/'last12.py'),after='In the 4K and 32K fixed-slot traces, input attention grows faster than explicitly staged bytes. The width change reduced 32K traffic substantially. Measure one full 131072-token cold read with the 4096-token chunk and 512 fixed slots, using a 1-token timing probe. Compare the activity mix with shorter probes on the same fixed settings. No full task grading for this one-token probe. First measure the previously specified CPU thread comparison. All inference isolated.'))
def run():
    assert (H/'measure/confirm/adaptive-wide/completed.json').exists()
    print('Design',lock(),flush=True)
    with host.reserve('mechanism')as stage:
        for name,n,fixed in w.JOBS:
            host.WORKERS=n;p=stage/name
            with host.instance(p,trace=True,chunk=2048,fixed=fixed)as z:
                for i in range(3):
                    text=b.LONG if i else 'Write the names of all days of the week in order. Output nothing else.'
                    b.query(z,'generate'+str(i)if i else'primer',[dict(role='user',content=text)],256 if i else 12,index=i+1,mark=bool(i))
            timeline12.run(p)
            assert all(read(p/('generate'+str(i)+'.trace.json'))['valid']for i in (1,2))
            save(p/'completed.json',dict(mode=name,at=now()))
        host.WORKERS=8
        p=stage/'longtrace'
        with host.instance(p,trace=True,chunk=4096,fixed=True)as z:
            b.query(z,'primer',[dict(role='user',content='Write the names of all days of the week in order. Output nothing else.')],12,index=1)
            data=b.documents()
            x=b.query(z,'one131072-1',b.full(data[131072]),1,index=2)
            assert x['prompt_tokens']==131072
        timeline12.run(p)
        assert read(p/'one131072-1.trace.json')['valid']
        save(p/'completed.json',dict(mode='longtrace',at=now()))
    print('Study stopped and stock service restored',now(),flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(lock())
