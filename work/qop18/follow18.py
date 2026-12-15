"""Preserve the ordinary Desktop group's start and restoration receipts during the separate diagnostic."""
from paths18 import *
import triage18 as tri,service18 as s
if __name__=='__main__':
    tri.lock()
    s.st.ROOT_BENCH=H/'runs/follow'
    tri.execute()
    d=tri.grade()
    save(OUT/'triage.json',d)
    print({k:[(v[m]['delivered'],v[m]['out'])for m in ('short','wide','thinking','desktop')]for k,v in d.items()})
