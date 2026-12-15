"""Paired new-project runs through a dedicated instance of the real Qwen Code Desktop app."""
from collections import defaultdict
from contextlib import contextmanager
import gzip
import importlib.util
import json
import os
from pathlib import Path
import random
import socket
import subprocess
import sys
import time
import requests

# The dedicated native controller puts its own app methods first on sys.path.
from study import HERE,ROOT,OUT,APP,SOURCE,environment,engine_options,get,put,sha,gpu_slot
from common import LAB,LIVE,PORT,UPSTREAM
from agent_loop import attempt

def ordered_cases():
    lock=get(OUT/"candidate-lock.json")
    assert sha(OUT/"candidate/mixer.q8")==lock["candidate_sha256"]
    assert sha(HERE/"holdout/seal.json")==lock["holdout_seal_sha256"]
    rows=get(HERE/"holdout/public.json")
    if isinstance(rows,dict):rows=rows["cases"]
    families=defaultdict(list);rng=random.Random(349267)
    for r in rows:families[r["domain"]].append(r)
    assert len(rows)==8 and all(len(a)==2 for a in families.values())
    left=[];right=[]
    for name in sorted(families):
        x=sorted(families[name],key=lambda a:a["id"]);rng.shuffle(x);left.append(x[0]);right.append(x[1])
    rng.shuffle(left);rng.shuffle(right)
    return left,right

@contextmanager
def serving(name,index):
    d=HERE/"evaluation"/f"backend-{index}-{name}";d.mkdir(parents=True,exist_ok=True)
    manifest=OUT/"candidate/binding.json" if name=="candidate" else HERE/"initial/zero.json"
    e=environment(manifest);e["STRATA_EXPERT_MB"]="1600"
    exe=ROOT/"outputs/Qwen4-backend-study/runtime/rustingstrata-research.exe"
    mcp=d/"mcp.json";put(mcp,{"mcpServers":{}});(d/"slots").mkdir(exist_ok=True)
    cmd=[str(exe),"serve",*engine_options(),"--mtp","1","--cache-ram","0","--addr","127.0.0.1:18187","--alias","qwen4-local",
         "--models-dir",str(SOURCE.parent),"--mcp",str(mcp),"--slot-save-path",str(d/"slots"),"--usage-log",str(d/"usage.jsonl")]
    with socket.socket() as test:test.bind(("127.0.0.1",18187))
    with (d/"stdout.log").open("wb") as out,(d/"stderr.log").open("wb") as err:
        proc=subprocess.Popen(cmd,env=e,cwd=d,stdout=out,stderr=err,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            until=time.monotonic()+200
            while time.monotonic()<until:
                if proc.poll() is not None:raise RuntimeError((d/"stderr.log").read_text(errors="replace")[-1300:])
                try:
                    models=requests.get(UPSTREAM+"/v1/models",timeout=3).json()["data"]
                    if models and models[0]["meta"]["n_ctx"]==135168:break
                except (requests.RequestException,KeyError,IndexError,ValueError):pass
                time.sleep(.4)
            else:raise RuntimeError("The dedicated model did not become ready")
            warm=requests.post(UPSTREAM+"/v1/chat/completions",json={"model":"qwen4-local",
                "messages":[{"role":"user","content":"Reply READY."}],"temperature":0,"max_tokens":5,
                "reasoning_effort":"none","chat_template_kwargs":{"enable_thinking":False}},timeout=210)
            warm.raise_for_status()
            logs=(d/"stderr.log").read_text(errors="replace").splitlines()
            assert any("research tensor overlay: 1 validated" in l for l in logs)
            mem=[l for l in logs if "GPU memory:" in l];assert mem
            put(d/"identity.json",{"arm":name,"socket":UPSTREAM,"pid":proc.pid,"native_sha256":sha(exe),
                "binding_sha256":sha(manifest),"weight_sha256":sha(manifest.parent/get(manifest)["source"]),"ctx":135168,"memory":mem[-1]})
            yield
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=20)
                except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)

def call(messages,cap,limit):
    sess=requests.Session();sess.trust_env=False
    cleared=sess.post(UPSTREAM+"/slots/0?action=erase",json={},timeout=15);cleared.raise_for_status()
    body={"model":"qwen4-local","messages":messages,"stream":True,"stream_options":{"include_usage":True},
          "temperature":0,"seed":731204,"max_tokens":cap,"reasoning_effort":"none","thinking_budget":0,
          "chat_template_kwargs":{"enable_thinking":False}}
    start=time.perf_counter();answer=[];usage={};timings={};end=None;first=None
    with sess.post(UPSTREAM+"/v1/chat/completions",json=body,stream=True,timeout=(10,limit+3)) as rsp:
        rsp.raise_for_status()
        for line in rsp.iter_lines(chunk_size=256):
            if time.perf_counter()-start>=limit: end="time_limit";break
            if not line.startswith(b"data:"):continue
            raw=line[5:].strip()
            if raw==b"[DONE]":break
            data=json.loads(raw);usage.update(data.get("usage") or {});timings.update(data.get("timings") or {})
            for c in data.get("choices",[]):
                s=(c.get("delta") or {}).get("content") or ""
                if s and first is None:first=time.perf_counter()-start
                if s:answer.append(s)
                end=c.get("finish_reason") or end
    sess.close()
    return {"reply":"".join(answer),"ended":end=="stop","finish":end,"elapsed_s":round(time.perf_counter()-start,3),
            "first_visible_s":first,"usage":usage,"timings":timings}

def long_probe(arm):
    spec=importlib.util.spec_from_file_location("old_context_fixture",APP/"benchmark_128k.py")
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    text=gzip.decompress((APP/"benchmark-input-128k.txt.gz").read_bytes()).decode()
    result=call([{"role":"system","content":module.SYSTEM},{"role":"user","content":text}],320,650)
    result["input_sha256"]=sha(APP/"benchmark-input-128k.txt.gz")
    actual=result["reply"];positions=[actual.find(a) for a in module.ANSWERS]
    result["three_codes_in_requested_order"]=all(i>=0 for i in positions) and positions==sorted(positions)
    result["codes_found"]=sum(i>=0 for i in positions)
    assert result["usage"].get("prompt_tokens")==131072,result["usage"]
    put(HERE/"evaluation"/f"long-{arm}.json",result)

def main_job(api):
    left,right=ordered_cases()
    blocks=[("base",left),("candidate",right+left),("base",right)]
    all_cases=[*left,*right]
    plan={"candidate":get(OUT/"candidate-lock.json")["candidate_sha256"],"seal":sha(HERE/"holdout/seal.json"),
          "blocks":[[a,[c["id"] for c in cs]] for a,cs in blocks],"raw":4,"native_per_arm":8,"seed":731204,
          "raw_limit_s":90,"native_limit_s":90,"high_thinking_cap":768,"configured_context":135168,"expert_mebibytes":1600,
          "grants":"Public checker results and ordinary workspace tools in the app; no tools or project files in the raw condition."}
    if (HERE/"evaluation-plan.json").exists():assert get(HERE/"evaluation-plan.json")==plan
    else:put(HERE/"evaluation-plan.json",plan)
    with gpu_slot("project-transfer"):
        for idx,(arm,cases) in enumerate(blocks):
            todo=[c for c in cases if not (HERE/"evaluation"/arm/(c["id"]+"-agent.json")).exists()
                  or c["self_contained"] and not (HERE/"evaluation"/arm/(c["id"]+"-raw.json")).exists()]
            want_long=not (HERE/"evaluation"/("long-"+arm+".json")).exists() and idx in (0,1)
            if not todo and not want_long:continue
            with serving(arm,idx):
                for c in todo:
                    directory=HERE/"evaluation"/arm;directory.mkdir(parents=True,exist_ok=True)
                    if c["self_contained"] and not (directory/(c["id"]+"-raw.json")).exists():
                        raw=call([{"role":"user","content":c["prompt"]}],1024,90);raw["id"]=c["id"]
                        put(directory/(c["id"]+"-raw.json"),raw)
                    dest=directory/(c["id"]+"-agent.json")
                    if dest.exists():continue
                    # Unique request identity for each infrastructure retry.
                    label=f"{arm}-{c['id']}-{time.time_ns()}"
                    r=attempt(api,c,"H1",label,90)
                    work=[v for v in r["wire"] if v["event"]=="request" and "read_file" in v["tool_names"]]
                    if not work or not all(v["enabled"] and v["budget"]==768 and "mcp__verifier__check" in v["tool_names"] for v in work):
                        put(directory/(label+"-invalid.json"),r)
                        raise RuntimeError("Native agent treatment did not match the sealed configuration")
                    if not r["receipt_session"] or not r["terminal"]:raise RuntimeError("Missing native session receipt")
                    assert r["initial_files"]==c["files"]
                    r["weight_arm"]=arm;r["id"]=c["id"];r["reply"]=r["answer"];r["ended"]=r["end_turn_in_time"]
                    r["files"]={"before":r["initial_files"],"after":r["cutoff_files"],"changed":r["changed"]}
                    put(dest,r)
                    print("Transfer session",arm,c["id"],r["terminal"]["stopReason"],round(r["elapsed_s"],2),flush=True)
                if want_long:
                    print("Starting native context retention",arm,flush=True);long_probe(arm)
    return {"native_sessions":sum((HERE/"evaluation"/a/(c["id"]+"-agent.json")).is_file() for a in ("base","candidate") for c in all_cases),
            "raw_remaining":sum(not (HERE/"evaluation"/a/(c["id"]+"-raw.json")).is_file() for a in ("base","candidate") for c in all_cases if c["self_contained"])}
