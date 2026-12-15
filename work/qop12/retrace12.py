"""Retry activity capture with the CUPTI cursor initialized. Never change the original benchmark records."""
from base12 import *
import stock12 as base,stock_trace2 as new,bench12 as b,timeline12
def run(name):
    assert (H/'stock_trace2.py').read_text()==(H/'stock12.py').read_text().replace('gpu_trace.dll','gpu_trace2.dll')
    assert b.lock()==sha(OUT/'backend-design.json')
    invalid={}
    for f in (base.ROOT_BENCH/'measured'/'trace').glob('*.trace.json'):
        r=read(f);invalid[f.name]=r['valid']
    assert invalid and not any(invalid.values())
    freeze(OUT/'trace-revision.json',dict(first_attempt=invalid,script=sha(H/'retrace12.py'),plugin=sha(H/'gpu_trace2.dll'),source=sha(H/'gpu_trace2.cpp'),
      reason='The first collector did not initialize the previous-record cursor required by cuptiActivityGetNextRecord. It returned empty buffers with error flags. Exclude them. The updated reader initializes the cursor and checks every buffer. Analysis skips the independent line-delimited usage log. Same release executable, request hashes and fixed expert capacity. Additional uninstrumented checks separate profiler overhead.'))
    b.instance=new.instance
    with new.reserve(name)as stage:
        for mode in ['trace','tracefloat']:
            b.launch(stage,mode)
            f=stage/mode;timeline12.run(f)
            files=list(f.glob('*.trace.json'))
            assert files and all(read(p)['valid']for p in files),mode
if __name__=='__main__':run(sys.argv[1])
