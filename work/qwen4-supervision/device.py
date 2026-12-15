"""Exclusive temporary access to the 4060 using the existing reversible runtime."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from curriculum import APP,HERE,OUT,ROOT,put,sha
R1=HERE.parent/"qwen4-weight-transfer"
sys.path.insert(0,str(R1))
import study
PORT=18287
URL=f"http://127.0.0.1:{PORT}"
ENGINE=ROOT/"outputs/Qwen4-backend-study/runtime/rustingstrata-research.exe"
@contextmanager
def lease(label):
    deadline=time.monotonic()+240
    while time.monotonic()<deadline:
        stats=study.readurl(study.PUBLIC+"/api/stats");h=study.readurl(study.PUBLIC+"/health")
        if not stats.get("busy") and not h.get("waiting"):break
        time.sleep(1)
    else:raise RuntimeError("The daily model is serving an active request.")
    with study.gpu_slot("supervision-"+label):yield

@contextmanager
def server(arm,tag):
    d=HERE/"servers"/tag;d.mkdir(parents=True,exist_ok=True);(d/"slots").mkdir(exist_ok=True)
    binding=HERE/"original/binding.json" if arm=="unchanged" else OUT/arm/"binding.json"
    manifest=json.loads(binding.read_text(encoding="utf8"));tensor=binding.parent/manifest["source"]
    lock=json.loads((OUT/"candidates-lock.json").read_text(encoding="utf8"))
    assert sha(tensor)==lock["weight_sha256"][arm]
    env=study.environment(binding);env["STRATA_EXPERT_MB"]="1600";mcp=d/"mcp.json";put(mcp,{"mcpServers":{}})
    args=[str(ENGINE),"serve",*study.engine_options(),"--mtp","1","--max-body","64","--cache-ram","0","--addr",f"127.0.0.1:{PORT}",
          "--alias","qwen4-local","--models-dir",str(study.SOURCE.parent),"--mcp",str(mcp),"--slot-save-path",str(d/"slots"),"--usage-log",str(d/"usage.jsonl")]
    with socket.socket() as s:s.bind(("127.0.0.1",PORT))
    with (d/"engine.log").open("wb") as log:
        proc=subprocess.Popen(args,cwd=d,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            end=time.monotonic()+160
            while time.monotonic()<end:
                if proc.poll() is not None:raise RuntimeError((d/"engine.log").read_text(errors="replace")[-980:])
                try:
                    if study.readurl(URL+"/v1/models")["data"][0]["id"]=="qwen4-local":break
                except Exception:pass
                time.sleep(.4)
            else:raise TimeoutError("Weight candidate did not load in time.")
            warm=study.post(URL+"/v1/chat/completions",{"model":"qwen4-local","messages":[{"role":"user","content":"Reply READY."}],"max_tokens":5,"temperature":0,
                               "reasoning_effort":"none","chat_template_kwargs":{"enable_thinking":False}},180)
            assert warm["choices"] and "research tensor overlay: 1 validated" in (d/"engine.log").read_text(errors="replace")
            put(d/"receipt.json",{"arm":arm,"pid":proc.pid,"weight_sha256":sha(tensor),"renderer_sha256":sha(ENGINE),"runtime":"CUDA",
                "ctx":study.readurl(URL+"/v1/models")["data"][0]["meta"]["n_ctx"]})
            yield
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=15)
                except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)
