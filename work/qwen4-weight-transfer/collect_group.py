import sys
from study import HERE,capture,gpu_slot
group=sys.argv[1]
with gpu_slot("capture-"+group):
    print(capture(HERE/"prepared"/(group+".jsonl"),HERE/"captures"/group,positions=20),flush=True)
