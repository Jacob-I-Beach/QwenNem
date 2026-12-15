"""Three-way CUDA memory allocation experiment. All measured inference uses a dedicated loopback server."""
import argparse
from contextlib import contextmanager
from datetime import datetime,timezone
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import statistics
import subprocess
import sys
import time
import requests
from packets import SYSTEM,SEEDS,SPEED,tok,generate,grade,save,compact_json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
APP=ROOT/"outputs/Qwen4-local"
OUT=ROOT/"outputs/Qwen4-backend-study"
PACKETS=HERE/"packets"
RUNS=HERE/"runs"
PUBLIC="http://127.0.0.1:8097"
LAB="http://127.0.0.1:18097"
from run_public import call
import run_public

def stamp():return datetime.now(timezone.utc).isoformat()
def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+".new")
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    tmp.replace(path)
def read(path):return json.loads(path.read_text(encoding="utf-8"))
def sha(data):return hashlib.sha256(data).hexdigest()
def http():
    s=requests.Session();s.trust_env=False;return s
def post(base,route,body,timeout=30):
    with http() as s:
        r=s.post(base+route,json=body,timeout=timeout);r.raise_for_status();return r.json()
def get(base,route,timeout=6):
    with http() as s:
        r=s.get(base+route,timeout=timeout);r.raise_for_status();return r.json()
def ready(base,seconds=210,process=None):
    limit=time.monotonic()+seconds
    while time.monotonic()<limit:
        if process is not None and process.poll() is not None:raise RuntimeError(f"Engine exited {process.returncode} during initialization")
        try:
            if get(base,"/health",3).get("status")=="ok" and get(base,"/v1/models",3)["data"][0]["meta"]["n_ctx"]==135168:return
        except (requests.RequestException,ValueError,IndexError,KeyError):pass
        time.sleep(1)
    raise RuntimeError("Model startup timed out")

def freeze():
    path=OUT/"protocol.json"
    if path.exists():raise FileExistsError(path)
    sample="Check the projection schedule."
    response=post(PUBLIC,"/v1/chat/completions",{"model":"qwen4-local","messages":[{"role":"system","content":SYSTEM},{"role":"user","content":sample}],
                  "temperature":0,"seed":20261208,"reasoning_effort":"high","chat_template_kwargs":{"enable_thinking":True},"thinking_budget":1408,"max_tokens":1},90)
    overhead=response["usage"]["prompt_tokens"]-len(tok.encode_ordinary(sample))
    all_hash={}
    for seed in SEEDS:
        v=generate(seed,overhead)
        assert grade(json.dumps(v["gold"]),v["gold"])["strict"]==3 and grade("{}",v["gold"])["fields"]==0
        check=json.loads(json.dumps(v["gold"]));check[next(iter(check))]["sources"].pop()
        assert grade(json.dumps(check),v["gold"])["strict"]==2
        all_hash[str(seed)]=save(seed,v,PACKETS)
    protocol={"frozen_utc":stamp(),"checkpoint":"SC117/Qwen4-35B-A3B-abliterated-UD-GGUF at adc42b50ad912f36717a5c8836bd1922a18caac7; UD-IQ4_XS",
       "question":"On an 8 GiB RTX 4060, what happens if the memory saved by Q4 attention state is used for more MoE expert slots?",
       "contexts":"135168 allocated, 131072 actual chat input tokens in both long packets. Short controls contain every relevant and conflicting source without the filler.",
       "packet_hashes":all_hash,"chat_overhead":overhead,"tasks":"Two new film ledgers, three multi-hop decisions and five scored fields each, plus three fixed-length decode prompts per profile per block.",
       "arms":{"A":"Q8 at a fixed expert-slot target derived from 90% of Q8 capacity, rounded down to 64 slots.",
               "B":"Q4 with the same expert-slot target as A.",
               "C":"Q4 with the A slot target plus the Q8 to Q4 KV memory saving divided by measured MiB per expert slot, rounded down, bounded by available slots."},
       "matching":"Control target using the engine's lend-VRAM interface. Allow up to 16 slots or 2%, whichever is larger. Record actual slots and cache bytes per run. Retain all attempts and exclude any miss from matched claims.",
       "order":[["A","B","C"],["C","B","A"]],"seeds":list(SEEDS),"task_order":"Same within each seed. Reverse the order of the three decode-only prompts in block two.",
       "settings":{"cuda":True,"context":135168,"threads":8,"chunk":2048,"mtp":1,"vram_margin":512,"parked_cache_mib":0,"fixed_expert_placement":True,
                   "temperature":0,"sampling_seed":20261208,"short_decode_tokens":144,"long_max_output":2304,"long_thinking_budget":1408,"thinking":"off for timing probes, high for ledger decisions"},
       "controlled":"Start a fresh engine for each arm and seed. Use the same checkpoint, prompt bytes, model placement rule, and GPU. Erase the conversation slot before every timed request. Static expert placement limits variation from an inherited expert profile. Log actual input tokens, cached tokens and completion length.",
       "metrics":"Primary quality is complete titles and exact supporting record sets at full length. Secondary measures are the 30 individual fields, short-control accuracy, engine prefill time, first generated token, first visible answer, decode tokens/sec, fixed-length decode speed, expert hit rate and MiB allocated. Three correlated titles per packet and two packets yield no general significance claim.",
       "decision":"Keep Q8 for everyday use unless the Q4 reinvestment arm loses no correct full-context title in either seed, improves cold time to the first generated token by at least 10% on both, and improves or holds fixed-length decode within 5%. Any promotion also requires an additional comparison under the usual adaptive expert placement.",
       "source_hashes":{n:sha((HERE/n).read_bytes()) for n in ("packets.py","experiment.py")}}
    write(path,protocol)
    print("Frozen two independent packets at 131072 expected tokens; overhead",overhead,flush=True)

def memory_line(path):
    log=path.read_text(encoding="utf8",errors="replace")
    match=re.search(r"GPU memory: ([\d.]+) MB for weights and state \(KV ([\d.]+) MB for (\d+) tokens, prefill ([\d.]+) MB\), (\d+) of (\d+) experts on the GPU in ([\d.]+) MB",log)
    if not match:raise ValueError("Engine did not report its actual memory layout: "+log[:900])
    keys=("weights_and_state_mib","kv_mib","context","prefill_mib","initial_slots","experts","initial_expert_mib")
    return dict(zip(keys,map(float,match.groups())))

@contextmanager
def engine(kv,folder,static=True):
    folder.mkdir(parents=True,exist_ok=True)
    runtime=APP/"runtime"
    model=next((APP/"models").glob("*00001-of-00002.gguf"))
    with socket.socket() as probe:probe.bind(("127.0.0.1",18097))
    mcp=folder/"mcp.json";write(mcp,{"mcpServers":{}})
    slot_dir=folder/"slots";slot_dir.mkdir(exist_ok=True)
    cmd=[str(runtime/"rustingstrata.exe"),"serve","--gpu","--backend","cuda","--model",str(model),"--models-dir",str(model.parent),
         "--addr","127.0.0.1:18097","--ctx","135168","--cache-ram","0","--kv",kv,"--threads","8","--chunk","2048","--mtp","1",
         "--vram-margin","512","--think","false","--alias","qwen4-local","--mcp",str(mcp),"--usage-log",str(folder/"usage.json"),
         "--slot-save-path",str(slot_dir)]
    if static:cmd+=["--fixed-experts"]
    env=dict(os.environ,STRATA_NO_UPDATE_CHECK="1",STRATA_NVRTC=str(runtime/"nvrtc64_130_0.dll"))
    env["PATH"]=str(runtime)+os.pathsep+env.get("PATH","")
    with (folder/"stdout.log").open("wb") as so,(folder/"stderr.log").open("wb") as se:
        process=subprocess.Popen(cmd,env=env,cwd=folder,stdin=subprocess.DEVNULL,stdout=so,stderr=se,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            ready(LAB,210,process)
            yield memory_line(folder/"stderr.log")
        finally:
            if process.poll() is None:
                process.terminate()
                try:process.wait(timeout=20)
                except subprocess.TimeoutExpired:process.kill();process.wait(timeout=10)

def set_slots(target):
    state=post(LAB,"/v1/vram",{})
    attempts=[state]
    if state.get("mapped"):raise RuntimeError("Backend maps experts directly and cannot match slot budgets")
    tol=max(16,round(.02*target))
    for _ in range(8):
        delta=state["expert_slots"]-target
        if abs(delta)<=tol:break
        average=state["expert_cache_full_mib"]/max(1,state["expert_slots_full"])
        reserve=max(0,round(state["vram_free_mib"]+delta*average))
        state=post(LAB,"/v1/vram",{"reserve_mib":reserve},60);attempts.append(state)
    return state,attempts,abs(state["expert_slots"]-target)<=tol

def clean():
    return post(LAB,"/slots/0?action=erase",{})

def request(folder,task,text,on,cap,budget,gold=None):
    clean()
    path=folder/"stderr.log";offset=path.stat().st_size
    before=stamp()
    data=call([{"role":"system","content":SYSTEM},{"role":"user","content":text}],on,cap=cap,budget=budget)
    with path.open("rb") as file:
        file.seek(offset);lines=file.read().decode("utf8","replace")
    found=re.findall(r"expert hit rate ([\d.]+)%",lines);draft=re.findall(r"MTP drafts accepted (\d+)/(\d+)",lines)
    data.update(start_utc=before,workload=task,prompt_sha256=sha(text.encode()),expert_hit_percent=float(found[-1]) if found else None,
                draft_accepted_total=list(map(int,draft[-1])) if draft else None)
    if gold is not None:data["grade"]=grade(data["answer"],gold)
    assert data["usage"]["prompt_tokens"] and data["usage"]["completion_tokens"]
    if task=="long":assert data["usage"]["prompt_tokens"]==131072,data["usage"]
    if data["timings"].get("cache_n",0)!=0:raise RuntimeError(f"Unexpected prompt reuse in cold {task}: "+str(data["timings"]))
    write(folder/(task+".json"),data)
    print(folder.name,task,"input",data["usage"]["prompt_tokens"],"decode",round(data["timings"]["predicted_per_second"],1),"titles",(data.get("grade") or {}).get("strict"),"seconds",round(data["wall_s"]),flush=True)
    return data

def run_arm(arm,seed,d,protocol):
    folder=RUNS/f"{seed}-{arm}"
    if (folder/"result.json").is_file():return read(folder/"result.json")
    kv="q8" if arm=="A" else "q4"
    with engine(kv,folder) as base:
        full=post(LAB,"/v1/vram",{})
        if "baseline_target" not in d:
            assert arm=="A"
            d.update(baseline_target=int(.90*full["expert_slots_full"])//64*64,baseline_kv=base["kv_mib"])
        target=d["baseline_target"]
        if arm=="C":
            if "reinvest_target" not in d:
                avg=full["expert_cache_full_mib"]/full["expert_slots_full"]
                d["reinvest_target"]=min(full["expert_slots_full"],target+int((d["baseline_kv"]-base["kv_mib"])/avg))
            target=d["reinvest_target"]
        write(RUNS/"targets.json",d)
        actual,attempts,matches=set_slots(target)
        info={"arm":arm,"seed":seed,"kv":kv,"target_slots":target,"actual":actual,"attempts":attempts,
              "within_tolerance":matches,"allocation":base,"cold_start":stamp(),"natural_full":full}
        write(folder/"settings.json",info)
        if not matches:raise RuntimeError(f"Expert-slot target missed: {target}, observed {actual['expert_slots']}")
        tasks=list(SPEED) if seed==SEEDS[0] else list(reversed(SPEED))
        samples=[]
        for t in tasks:samples.append(request(folder,t,SPEED[t],False,144,0))
        key=read(PACKETS/f"{seed}-key.json")
        for t in ("short","long"):
            text=gzip.decompress((PACKETS/f"{seed}-{t}.txt.gz").read_bytes()).decode()
            assert sha(text.encode())==protocol["packet_hashes"][str(seed)][t]
            samples.append(request(folder,t,text,True,2304,1408,key))
        info["samples"]=samples
        write(folder/"result.json",info)
    return info

def production_warm():
    info=post(PUBLIC,"/v1/chat/completions",{"model":"qwen4-local","messages":[{"role":"user","content":"Reply with READY."}],
              "temperature":0,"max_tokens":8,"reasoning_effort":"none","chat_template_kwargs":{"enable_thinking":False}},240)
    ready(PUBLIC)
    tools=get(PUBLIC,"/api/mcp")
    return {"restored_utc":stamp(),"model":get(PUBLIC,"/v1/models")["data"][0],"health":get(PUBLIC,"/health"),
            "returned_text":info["choices"][0]["message"]["content"],"mcp_servers":[x["name"] for x in tools["servers"]]}

def run():
    protocol=read(OUT/"protocol.json")
    actual={n:sha((HERE/n).read_bytes()) for n in protocol["source_hashes"]}
    if actual!=protocol["source_hashes"]:
        fix=read(OUT/"startup-adjustment.json")
        assert fix["before"]==protocol["source_hashes"] and fix["after"]==actual
    run_public.BASE=LAB
    RUNS.mkdir(exist_ok=True)
    state=read(RUNS/"targets.json") if (RUNS/"targets.json").is_file() else {}
    working=get(PUBLIC,"/health")
    assert working.get("status")=="ok" and not working.get("waiting",0)
    completed=[]
    try:
        unloaded=post(PUBLIC,"/api/unload",{},180)
        if not unloaded.get("success"):raise RuntimeError(f"Unable to release the production GPU: {unloaded}")
        for seed,order in zip(SEEDS,protocol["order"]):
            for arm in order:completed.append(run_arm(arm,seed,state,protocol))
        write(OUT/"backend-results.json",{"targets":state,"runs":completed,"completed_utc":stamp()})
    finally:
        write(OUT/"restoration.json",production_warm())
        print("Restored standard server, model and tools.",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--freeze",action="store_true")
    if parser.parse_args().freeze:freeze()
    else:run()
