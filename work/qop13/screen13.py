from paths13 import *
import test13 as t
from test13 import b,stock
CONTROL=['release2','base2','static2']
SCREEN=['static4','dynamic','compact','static2']
def design():
    return freeze(OUT/'screen-plan.json',dict(protocol=sha(H/'screen13.py'),server=sha(H/'test13.py'),
      patch=sha(OUT/'phase.patch'),rebuild=sha(H/'original.exe'),candidate=sha(H/'phase.exe'),release=sha(t.STOCK),
      predeclared_after='Three full switches on the 4K pilot and a forced pressure rejection worked. Release and stock rebuild gave valid facts but hashes diverged with different cache capacities. Run fixed-placement controls and separate live adaptive comparisons.',
      hypothesis='Lend expert-cache capacity to the larger input scratch only on a new span of at least 3072 tokens. Synchronize streams and invalidate captured graphs before reallocating. Preserve full QSA support and recurrent/KV buffers. Shrink scratch immediately after prompt processing and refill the cache for decoding.',
      controls=CONTROL,conditions=SCREEN,components='Static 2048 and static 4096 vs 4096 to 2048 and 4096 to 512 scratch. All on the same experimental binary with the feature off or on for the adaptive comparisons. Eight workers, same stock CUDA device, original model shards, serving context 135168, Q8 cache, MTP 1, no parked slot RAM, one text slot. Same input bytes. No instrumentation outside switch timing and ordinary counters and NVML samples.',
      validation='Release, unmodified build and patched-off must agree on fixed expert placement, exact input lengths and three-code and follow-up retrieval. Record answer hash equality separately. Compare dynamic and static on repeated 4K and 32K prompts, a cached continuation with a correction, a subsequent recall of the old value and a fully fresh reset. Check actual cache reuse and measured memory transition before scaling.',
      decision='For 128K, advance the best dynamic condition preserving the record checks, reusing the prefix and reclaiming at least 250 slots per transition, ranked by median of the two 32K reads plus a 1024-output time sensitivity (1024 divided by the median measured decode rate on the 160-token responses). This score is a choice heuristic only. Include both static controls. Count transition cost, first visible response, wall time, generation rate, expert placement, actual drafted acceptance and quality. A single 128K result is exploratory.'))
def run(group):
    docs=t.b.documents()
    print('Locked',design(),flush=True)
    with stock.reserve(group)as root:
        for kind in CONTROL:
            folder=root/('control-'+kind)
            with t.serve(folder,kind,True)as z:
                assert z['config']['slots']==512
                t.primer(z);x,y,_=t.longpair(z,docs,4096)
                assert x['recall']and y['bridge']
            t.gate(folder,kind)
        for kind in SCREEN:
            folder=root/kind
            with t.serve(folder,kind)as z:
                t.drill(z,docs)
                for i in (1,2):
                    t.longpair(z,docs,32768,i)
            ph=t.phases(folder);save(folder/'phases.json',ph)
            print('Phase summary',kind,[(v['event'],v.get('slots'),v.get('total_ms'))for v in ph],flush=True)
            if kind in ('dynamic','compact'):
                assert sum(q['event']=='in'for q in ph)==5 and sum(q['event']=='out'for q in ph)==5
                assert all(v['slots']>v['slots0'] for v in ph if v['event']=='out')
if __name__=='__main__':
    if len(sys.argv)>1:run(sys.argv[1])
    else:print(design())
