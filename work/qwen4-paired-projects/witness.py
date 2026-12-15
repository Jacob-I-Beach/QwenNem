"""Sample raw file bytes in the disposable projects and the desktop GPU out of band."""
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import time
from cases import HERE,ORDER

dest=HERE/"witness";dest.mkdir(exist_ok=True)
seen={};gpu=[];next_gpu=0
start=time.monotonic()
while time.monotonic()-start<3600:
    for p in HERE.glob("owned-pair-*"):
        try:
            spec=json.loads((p/"service/case.json").read_text(encoding="utf8"))
            project=Path((p/"service/active-root.txt").read_text(encoding="utf8")).resolve()
            if not project.is_relative_to((p/"chats").resolve()) or not project.is_dir():continue
            snapshot={f.relative_to(project).as_posix():sha256(f.read_bytes()).hexdigest() for f in project.rglob("*")
                      if f.is_file() and not any(t.startswith(".") for t in f.relative_to(project).parts) and f.stat().st_size<=1_000_000}
            key=spec["id"]
            if seen.get(key)!=snapshot:
                seen[key]=snapshot
                with (dest/(key+".jsonl")).open("a",encoding="utf8") as out:
                    out.write(json.dumps({"time":time.time(),"files":snapshot})+"\n")
        except (OSError,ValueError):pass
    if time.monotonic()>=next_gpu:
        q=subprocess.run(["nvidia-smi","--query-gpu=name,utilization.gpu,memory.used","--format=csv,noheader,nounits"],
                         capture_output=True,text=True,timeout=5,creationflags=subprocess.CREATE_NO_WINDOW)
        if q.returncode==0:
            row=q.stdout.strip().split(", ")
            if len(row)==3:
                with (dest/"gpu.jsonl").open("a",encoding="utf8") as out:
                    out.write(json.dumps({"at":time.time(),"gpu":row[0],"utilization":int(row[1]),"used_mib":int(row[2])})+"\n")
        next_gpu=time.monotonic()+3
    if all((HERE/("receipts/"+key+".json")).exists() for key in ORDER):break
    time.sleep(.20)
