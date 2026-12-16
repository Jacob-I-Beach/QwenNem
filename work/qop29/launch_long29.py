"""Compare JSON values, treating the planning module's tuples as the arrays they serialize to."""
import long29
from base29 import *
def canonical_pin(path,contents):
    return pin(path,json.loads(enc(contents)))
if __name__=='__main__':
    long29.pin=canonical_pin
    assert sha(H/'long29.py')==read(OUT/'long-plan.json')['code']
    print(long29.plan())
    if '--live'in sys.argv:long29.go()
