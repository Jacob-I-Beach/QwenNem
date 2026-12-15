"""Measure the link between chunk size and GPU work on the observed 32K gain. Compare adaptive placement too."""
from base12 import *
import bench12 as b,stock_trace2 as new,replicate12, timeline12,shutil
def lock():
    assert replicate12.eligible(b.ROOT_BENCH/'measured')
    return freeze(OUT/'follow-design.json',dict(plan=sha(OUT/'replication-plan.json'),script=sha(H/'impact12.py'),trigger='Both fixed-cache variants recovered 4K and 32K codes and warm responses. 4096 chunk improved 32K input rate by more than the preselected 10% threshold. Repeat on adaptive 4K, 32K and 128K. Also compare matched 32K activity intervals for a mechanism.',
      changes='The first CUPTI buffer reader left the previous-record cursor uninitialized. Discard all its traces. Use the corrected cursor and diagnostic flags. Skip the separate line-delimited usage log in JSON analysis. No model, sample, instruction or hardware change. Re-run 2048 trace sample and add 4096 in reversed size order relative to the uninstrumented pair. Keep the alternative dequantizing floating route a separate diagnostic.',
      plugin=sha(H/'gpu_trace2.dll'),source=sha(H/'gpu_trace2.cpp'),timeline=sha(H/'timeline12.py'),logic=sha(H/'stock_trace2.py'),
      hypothesis='Larger chunks should reduce repeated host-to-device expert staging per prompt, launch overhead or both. Compare explicit transfer count and bytes, copy overlap, kernel counts, response hashes, actual wall time and available expert slots. No equivalence claim for numerical changes or old benchmarks.'))
def run(label):
    print('Locked',lock(),flush=True)
    assert b.lock()==sha(OUT/'backend-design.json')
    assert (H/'stock_trace2.py').read_text()==(H/'stock12.py').read_text().replace('gpu_trace.dll','gpu_trace2.dll')
    with new.reserve(label)as stage:
        traces=True
        for name,plan,options in [
             ('tracewide','trace',{'trace':True,'chunk':4096}),
             ('trace','trace',{'trace':True,'chunk':2048}),
             ('tracefloat','tracefloat',{'trace':True,'chunk':2048,'mode':'floating'}),
             ('adaptive-wide','adaptive',{'fixed':False,'chunk':4096})]:
            if name.startswith('trace')and not traces:continue
            path=stage/name
            try:
                with new.instance(path,**options)as z:
                    b.runset(z,b.documents(),plan)
                if options.get('trace'):
                    timeline12.run(path)
                    checked=[read(f)for f in path.glob('*.trace.json')]
                    assert checked and all(x['valid']for x in checked),name
                save(path/'completed.json',dict(mode=name,at=now()))
            except Exception as issue:
                print('Check',name,str(issue)[:242],flush=True)
                if not name.startswith('trace'):raise
                traces=False
                new.idle()
    print('Follow-up done',now(),flush=True)
if __name__=='__main__':
    if len(sys.argv)==1:print(lock())
    else:run(sys.argv[1])
