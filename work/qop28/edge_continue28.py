"""Continue the locked diagnostic without accumulating GPU/host caches across arms."""
from base28 import *
import edge28 as original,inspect,ctypes
def capacity():
    class Limits(ctypes.Structure):
        _fields_=[('size',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in ['physical','free','pages','remaining','virtual','space','extended']]
    x=Limits();x.size=ctypes.sizeof(x)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(x))
    return x.free,x.remaining
def process(tag):
    from depth28 import torch
    torch.cuda.set_per_process_memory_fraction(.86,device=0)
    expected=read(OUT/'edge-suffix.json')
    prior=read(OUT/'edge-plan.json')
    assert prior['source']==sha(H/'edge28.py')
    assert tag in ('r3','upper-rounded','r4-rounded')
    # Keep the numerical body exactly as registered. Replace loop bounds and output destination only.
    fn=inspect.getsource(original.replay)
    initial="for lab in ['r3','upper','r4','upper-rounded','r4-rounded']:"
    assert fn.count(initial)==1 and fn.count('part[k]={}')==1
    fn=fn.replace(initial,"for lab in [current]:")
    fn=fn.replace("                k=row['id'];seq=points[k]", """                if current=='r3'and i>=16:break
                k=row['id'];seq=points[k]""")
    fn=fn.replace('                part[k]={}',"""                if i%8==0 or i==159:monitor(i)
                part[k]={}""")
    fn=fn.replace("save(OUT/'edge-suffix.json',per)","finish(part)")
    status=[]
    def monitor(i):
        torch.cuda.synchronize()
        a,b=capacity();p=torch.cuda.memory_allocated();q=torch.cuda.memory_reserved()
        row=dict(i=i,host=a,headroom=b,allocated=p,reserved=q,elapsed=time.perf_counter()-start)
        status.append(row)
        save(RUN/('edge-'+tag)/'monitor.json',status)
        if i%32==0:print('Replay',tag,i,'GPU MiB',q//2**20,'free commit MiB',b//2**20,flush=True)
        if b<3*2**30 or a<1400*2**20:raise MemoryError('Host reserve')
        if q>6500*2**20:torch.cuda.empty_cache()
    def finish(data):
        if tag=='r3':
            assert len(data)==16
            assert all(expected['r3'][k]==v for k,v in data.items())
        else:
            assert len(data)==160 and list(data)==list(expected['r3'])
            assert tag not in expected or expected[tag]==data
        save(RUN/('edge-'+tag)/'verified.json',data)
        print('Verified',tag,len(data),flush=True)
    start=time.perf_counter()
    scope=dict(vars(original),current=tag,monitor=monitor,finish=finish)
    exec(compile(fn,'unchanged numerical replay','exec'),scope)
    scope['replay']()
def go():
    from device28 import invoke
    tags=['r3','upper-rounded','r4-rounded']
    prior=read(OUT/'edge-suffix.json')
    assert list(prior)[:3]==['r3','upper','r4']
    proof={}
    for tag in tags:
        root=RUN/('edge-'+tag)
        if not(root/'verified.json').exists():invoke('edge-'+tag,'edge_continue28.py',['--gpu',tag])
        data=read(root/'verified.json');m=read(root/'monitor.json')
        if tag=='r3':assert len(data)==16 and all(prior['r3'][k]==v for k,v in data.items())
        else:
            assert len(data)==160 and list(data)==list(prior['r3'])
            prior[tag]=data
        proof[tag]=dict(rows=len(data),checksum=sha(root/'verified.json'),samples=len(m),peak_reserved=max(v['reserved']for v in m))
    assert len(prior)==5
    save(OUT/'edge-suffix.json',prior)
    save(OUT/'edge-continuation.json',dict(proof=proof,parent=sha(H/'edge28.py'),source=sha(H/'edge_continue28.py'),
         note='The first job saved R3, upper and R4, then was stopped for host memory pressure. No partial rounded arm included. R3 repeat checks its first 16 rows exactly. Each rounded condition used an independent process with 86 percent PyTorch allocation cap and periodic allocator release.'))
if __name__=='__main__':
    if '--gpu'in sys.argv:process(sys.argv[-1])
    elif '--live'in sys.argv:go()
    else:print('Host free MiB',tuple(v//2**20 for v in capacity()))
