"""Release only this study's supplementary worker if the ordinary service becomes busy."""
import json
from pathlib import Path
import re
import time
import psutil
from curriculum import HERE,ROOT,put
from device import ENGINE,R1,study

def main():
    lease=R1/"gpu-owner.lock"
    if not lease.exists():return
    label=lease.read_text().strip();matched=re.fullmatch(r"(\d+) supervision-scope-(unchanged|final|decision)",label)
    if not matched:raise RuntimeError("The GPU lease is not this optional replay worker.")
    parent=psutil.Process(int(matched[1]))
    args=parent.cmdline()
    if not any((Path(parent.cwd())/a).resolve()==(HERE/"rehearse.py").resolve() for a in args if a.lower().endswith("rehearse.py")):
        raise RuntimeError("Unexpected owner identity.")
    # Only this experiment's Python process is paused; the daily backend and Desktop are separate.
    parent.suspend()
    try:
        if lease.read_text().strip()!=label:raise RuntimeError("Lease changed before shutdown.")
        kids=parent.children(recursive=True);nodes=[];homes=set()
        for proc in kids:
            try:
                env=proc.environ();home=Path(env.get("QWEN_HOME","")).resolve()
                owned_home=(home.name=="profile" and home.parent.parent==(ROOT/"work/qwen4-paired-projects").resolve()
                            and home.parent.name.startswith("owned-pair-"))
                if Path(proc.exe()).resolve()==ENGINE.resolve() or owned_home:
                    nodes.append(proc)
                    if owned_home:homes.add(str(home.parent))
            except (psutil.Error,OSError):pass
        for proc in nodes:
            try:proc.terminate()
            except psutil.Error:pass
        psutil.wait_procs(nodes,timeout=5)
        parent.terminate();parent.wait(timeout=8)
        if lease.exists() and lease.read_text().strip()==label:lease.unlink()
        put(HERE/"supplementary-conflict.json",{"at":time.time(),"arm":matched[2],"owner":int(matched[1]),
            "owned_processes_released":len(nodes),"temporary_fixture_dirs":sorted(homes),"ordinary_model_interrupted":False,
            "why":"Regular and research inference were both busy with both CUDA engines resident. This supplementary block is invalid."})
    finally:
        try:
            if parent.is_running():parent.resume()
        except psutil.Error:pass
if __name__=="__main__":main()
