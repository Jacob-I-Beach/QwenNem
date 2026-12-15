"""Execute Python inside a resource-limited WASI guest, comparing answers in the host."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import re
import sys
import tempfile
import threading
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/"deps"))
import wasmtime as wt

PRELUDE="""from typing import *
from collections import Counter, defaultdict, deque
from functools import cache, lru_cache, reduce
from itertools import accumulate, combinations, permutations, product, pairwise
from heapq import heappush, heappop, heapify
from bisect import bisect_left, bisect_right
from math import inf, ceil, floor, gcd, lcm, isqrt
"""
GUEST="""import json,sys,io,contextlib
d=json.load(sys.stdin)
ns={'__name__':'solution'}
results=[]
try:
    with contextlib.redirect_stdout(io.StringIO()):
        exec(d['prelude']+'\\n'+d['code'],ns)
    for args in d['inputs']:
        try:
            if d.get('preserve_inputs'):
                before=json.dumps(args,sort_keys=True)
            with contextlib.redirect_stdout(io.StringIO()):
                value=getattr(ns['Solution'](),d['method'])(*args)
            if d.get('preserve_inputs') and json.dumps(args,sort_keys=True)!=before:
                results.append({'error':'input order or contents changed'})
                continue
            results.append({'value':value})
        except Exception as exc:
            results.append({'error':type(exc).__name__})
except Exception as exc:
    results=[{'error':type(exc).__name__}]*len(d['inputs'])
print('GRADED:'+json.dumps(results,separators=(',',':')))
"""

def codeblock(answer):
    blocks=re.findall(r"```(?:python3?|py)?[ \t]*\r?\n(.*?)```",answer,re.S|re.I)
    viable=[b for b in blocks if re.search(r"^class Solution\b",b,re.M)]
    if viable:return viable[-1].strip()
    if re.search(r"^class Solution\b",answer,re.M) and "```" not in answer:return answer.strip()
    return None

class Grader:
    def __init__(self):
        cfg=wt.Config();cfg.consume_fuel=True;cfg.epoch_interruption=True
        self.engine=wt.Engine(cfg)
        self.module=wt.Module.from_file(self.engine,str(HERE/"wasi/python.wasm"))
    def check(self,code,method,cases,include_feedback=False,preserve_inputs=False):
        if not code:return {"pass":False,"passed":0,"total":len(cases),"error":"No complete Python solution"}
        wasi=wt.WasiConfig()
        wasi.argv=["python","-B","-S","-c",GUEST]
        wasi.env=[("PYTHONHOME","/"),("PYTHONIOENCODING","utf-8"),("PYTHONHASHSEED","0")]
        wasi.preopen_dir(str(HERE/"wasi/lib"),"/lib",fs_mutable=False)
        capture=bytearray()
        def write(data):
            if len(capture)<150000:capture.extend(data[:150000-len(capture)])
            return len(data)
        wasi.stdout_custom=write
        wasi.stderr_custom=lambda b:len(b)
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            stdin=Path(tmp)/"request.json"
            stdin.write_text(json.dumps({"prelude":PRELUDE,"code":code,"method":method,"inputs":[c["args"] for c in cases],"preserve_inputs":preserve_inputs}),encoding="utf-8")
            wasi.stdin_file=str(stdin)
            store=wt.Store(self.engine)
            store.set_limits(memory_size=180*1024**2,instances=4,memories=3,tables=6)
            store.set_fuel(5_000_000_000)
            store.set_epoch_deadline(1)
            store.set_wasi(wasi)
            linker=wt.Linker(self.engine);linker.define_wasi()
            timer=threading.Timer(12,self.engine.increment_epoch);timer.daemon=True;timer.start()
            trap=""
            try:
                mod=linker.instantiate(store,self.module)
                mod.exports(store)["_start"](store)
            except wt.ExitTrap as e:
                if e.code!=0:trap=f"interpreter exited {e.code}"
            except Exception as e:
                trap=str(e).splitlines()[-1][:180]
            finally:
                timer.cancel();timer.join();store.close();linker.close()
        try:
            line=bytes(capture).decode().split("GRADED:")[-1]
            got=json.loads(line)
        except (UnicodeError,ValueError):
            return {"pass":False,"passed":0,"total":len(cases),"error":trap or "no guest output"}
        good=[isinstance(x,dict) and "value" in x and type(x["value"])==type(c["want"]) and x["value"]==c["want"] for x,c in zip(got,cases)]
        bad=next((i for i,ok in enumerate(good) if not ok),None)
        report={"pass":len(good)==len(cases) and all(good),"passed":sum(good),"total":len(cases),
                "first_failed_case":bad,"error":got[bad].get("error","wrong value") if bad is not None else trap}
        if include_feedback:
            report["examples"]=[{"input":cases[i]["args"],"expected":cases[i]["want"],"observed":got[i]}
                                for i,v in enumerate(good) if not v][:2]
        return report

if __name__=="__main__":
    g=Grader()
    rec=g.check("class Solution:\n def test(self, xs): return sum(xs)","test",[{"args":[[1,3]],"want":4}])
    print(rec,flush=True)
    assert rec["pass"]
