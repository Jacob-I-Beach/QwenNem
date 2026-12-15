"""Direct stock-versus-edited comparison using read-only, shape-checked native tensor bindings."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import time
import requests
import experiment as exp
from experiment import HERE,OUT,APP,PUBLIC,sha,stamp,read,write,post,get,production_warm
from compare_weights import GROUPS,SYSTEM,make_task,one,Checks
from stock_ranges import stage,DATA,STAGE
from weight_audit import Header,MIB,changed_candidate
import run_public

RUNS=HERE/"native-matched-runs"
APORT=18098
ADDR=f"http://127.0.0.1:{APORT}"
RUNTIME=OUT/"runtime"
EXE=RUNTIME/"rustingstrata-research.exe"
def file_digest(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def manifests(first,data,index):
    with first.open("rb") as f:header=Header(f.read(24*MIB))
    rows=[tuple(map(int,l.split())) for l in index.read_text().splitlines()]
    lookup={header.start+off:(name,ty,dims) for name,(off,ty,dims) in header.tensors.items() if changed_candidate(name)}
    assert set(lookup)=={a for a,_,_ in rows} and len(lookup)==78
    RUNS.mkdir(exist_ok=True)
    paths={}
    for model,source in (("stock",data),("edited",first)):
        bindings={}
        for a,b,p in rows:
            name,ty,dims=lookup[a]
            bindings[name]={"offset":p if model=="stock" else a,"span":b-a,"dims":dims,"ty":ty}
        path=RUNS/(model+"-bindings.json")
        write(path,{"format":"same-layout-gguf-v1","source":str(source.resolve()),"tensors":bindings})
        paths[model]=path
    return paths

def freeze():
    dest=OUT/"native-loader-protocol.json"
    assert not dest.exists() and not RUNS.exists()
    main=read(OUT/"stock-comparison-protocol.json");sources={n:sha((HERE/n).read_bytes()) for n in ("native_compare.py","strata-research/src/gguf.rs")}
    assert {k:sha(make_task(k)[0].encode()) for group in GROUPS for k in group}==main["task_sha256"]
    write(dest,{"frozen_utc":stamp(),"source_commit":"b53d6db13f420be53b160add1aae7c4763d2f278","changes":"Independent native research build of RustingStrata 1.8.0 for Windows. One optional model-loader extension checks tensor names, dimensions, quantized types and byte bounds before binding the tensors to a local read-only mapped file. No numerical kernels or chat templates were changed. Both models use the same binary and apply 78 bindings. The edited control points to its original offsets. The stock control points to the verified original tensor ranges.",
                "reason":"Neither preliminary virtual-filesystem attempt produced a scored response. A regular NTFS control at the same CUDA settings answered correctly both with an explicit table shard and automatic shard discovery. Use direct regular-file mappings for both checkpoint arms.",
                "same_protocol":"Preserve the original eight tasks, graders, two thinking modes, 32 primary responses, block order and output caps. Before scoring, test incorrect shape and out-of-bounds manifests, and compare a fixed prompt on the released executable with the new build's identity binding. Include a 64-token repeat control across loads for each model. Performance through this separate executable is diagnostic only.",
                "source_sha256":sources})

def arguments(exe,first,folder,manifest):
    rt=APP/"runtime";folder.mkdir(parents=True,exist_ok=True)
    mcp=folder/"mcp.json";write(mcp,{"mcpServers":{}})
    slots=folder/"slots";slots.mkdir(exist_ok=True)
    env=dict(os.environ,STRATA_NO_UPDATE_CHECK="1",STRATA_NVRTC=str(rt/"nvrtc64_130_0.dll"),PATH=str(rt)+os.pathsep+os.environ.get("PATH",""))
    if manifest is not None:env["STRATA_TENSOR_OVERLAY_MANIFEST"]=str(manifest)
    else:env.pop("STRATA_TENSOR_OVERLAY_MANIFEST",None)
    cmd=[str(exe),"serve","--gpu","--backend","cuda","--model",str(first),"--models-dir",str(first.parent),
         "--addr",f"127.0.0.1:{APORT}","--ctx","12288","--kv","q8","--threads","8","--mtp","0","--fixed-experts",
         "--chunk","1024","--vram-margin","512","--cache-ram","0","--think","false","--alias","qwen4-local",
         "--mcp",str(mcp),"--slot-save-path",str(slots),"--usage-log",str(folder/"usage.json")]
    return cmd,env

def control_prompt():
    post(ADDR,"/slots/0?action=erase",{})
    c=run_public.call([{"role":"system","content":SYSTEM},{"role":"user","content":"Write the first twelve triangular numbers in rows, with the index before each number. Begin with index 1."}],False,cap=64,budget=0)
    return {"answer":c["answer"],"sha256":sha(c["answer"].encode()),"tokens":c["usage"]["completion_tokens"]}

@contextmanager
def engine(exe,first,folder,manifest):
    with socket.socket() as sock:sock.bind(("127.0.0.1",APORT))
    args,env=arguments(exe,first,folder,manifest)
    logfile=folder/"stderr.log"
    with logfile.open("wb") as err,(folder/"stdout.log").open("wb") as out:
        p=subprocess.Popen(args,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            start=time.monotonic()
            while time.monotonic()-start<180:
                if p.poll() is not None:raise RuntimeError(f"Native model startup exit {p.returncode}: "+logfile.read_text(errors="replace")[-600:])
                try:
                    if get(ADDR,"/health",3).get("status")=="ok" and get(ADDR,"/v1/models",3)["data"][0]["meta"]["n_ctx"]==12288:break
                except (requests.RequestException,ValueError,IndexError,KeyError):pass
                time.sleep(.7)
            else:raise RuntimeError("Native model failed to become ready: "+logfile.read_text(errors="replace")[-600:])
            if manifest is not None:assert "research tensor overlay: 78 validated bindings" in logfile.read_text(encoding="utf8",errors="replace")
            exp.LAB=ADDR;run_public.BASE=ADDR
            state,_,ok=exp.set_slots(1024);assert ok
            trace=[state["expert_slots"]]
            for _ in range(12):
                delta=state["expert_slots"]-1024
                if not delta:break
                reserve=max(0,round(state["reserve_mib"]+delta*state["expert_cache_full_mib"]/state["expert_slots_full"]))
                state=post(ADDR,"/v1/vram",{"reserve_mib":reserve},60);trace.append(state["expert_slots"])
            assert abs(state["expert_slots"]-1024)<=20
            write(folder/"engine.json",{"startup_s":time.monotonic()-start,"slots":state,"slot_attempts":trace,
                 "model":get(ADDR,"/v1/models")["data"][0],"manifest":manifest.name if manifest else None})
            write(folder/"repeat-control.json",control_prompt())
            yield
        finally:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=20)
                except subprocess.TimeoutExpired:p.kill();p.wait(timeout=8)

def rejection(first,manifest,kind):
    spec=read(manifest);record=next(iter(spec["tensors"].values()))
    if kind=="shape":record["dims"][0]+=1
    elif kind=="bounds":record["offset"]=first.stat().st_size+2**24
    else:raise ValueError("Unknown control")
    path=RUNS/(kind+"-invalid.json");write(path,spec)
    folder=RUNS/("preflight-"+kind);args,env=arguments(EXE,first,folder,path)
    with (folder/"stderr.log").open("wb") as f:
        pr=subprocess.Popen(args,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=f,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline=time.monotonic()+28;found=False
            expected="overlay shape or type differs" if kind=="shape" else "overlay range outside source"
            while time.monotonic()<deadline:
                if expected in (folder/"stderr.log").read_text(encoding="utf8",errors="replace"):found=True;break
                if pr.poll() is not None:break
                time.sleep(.3)
            assert found or expected in (folder/"stderr.log").read_text(encoding="utf8",errors="replace"),"Invalid binding was not rejected at startup"
        finally:
            if pr.poll() is None:pr.terminate();pr.wait(timeout=12)
    return True

def work():
    note=read(OUT/"native-loader-protocol.json")
    assert note["source_sha256"]=={n:sha((HERE/n).read_bytes()) for n in note["source_sha256"]}
    published=read(OUT/"stock-comparison-protocol.json")
    first,second,data,index=stage();bindings=manifests(first,data,index)
    assert EXE.is_file()
    exp.LAB=ADDR;run_public.BASE=ADDR;grader=Checks()
    trials=[];controls={}
    assert get(PUBLIC,"/health").get("waiting",0)==0
    try:
        assert post(PUBLIC,"/api/unload",{},240)["success"]
        for kind in ("shape","bounds"):controls["rejected_"+kind]=rejection(first,bindings["edited"],kind)
        for name,exe,manifest in (("released",APP/"runtime/rustingstrata.exe",None),("identity",EXE,bindings["edited"])):
            folder=RUNS/("preflight-"+name)
            with engine(exe,first,folder,manifest):pass
            controls[name]=read(folder/"repeat-control.json")
        controls["same_canary"]=controls["released"]["sha256"]==controls["identity"]["sha256"]
        print("Native controls",controls["rejected_shape"],controls["rejected_bounds"],"identity text matches release",controls["same_canary"],flush=True)
        write(OUT/"native-loader-controls.json",{"controls":controls,"executable_sha256":file_digest(EXE),
             "original_executable_sha256":file_digest(APP/"runtime/rustingstrata.exe"),"source_commit":note["source_commit"],"stock_view":read(OUT/"stock-view-verification.json")})
        for no,group in enumerate(GROUPS):
            for model in published["weight_order"][no]:
                folder=RUNS/f"{no+1}-{model}"
                if all((folder/f"{k}-{m}.json").is_file() for k in group for m in ("direct","high")):
                    trials.extend(read(folder/f"{k}-{m}.json") for k in group for m in ("direct","high"));continue
                with engine(EXE,first,folder,bindings[model]):
                    for ix,k in enumerate(group):
                        modes=("direct","high") if (ix+no)%2==0 else ("high","direct")
                        trials.extend(one(k,m,model,folder,published,grader) for m in modes)
        assert len(trials)==32
        write(OUT/"stock-comparison-results.json",{"platform":"Native Windows CUDA research build of RustingStrata 1.8.0, same physical RTX 4060",
             "executable_sha256":file_digest(EXE),"runs":trials,"completed_utc":stamp()})
    finally:
        write(OUT/"stock-comparison-restoration.json",production_warm())
    if DATA.resolve().parent==STAGE.resolve() and DATA.stat().st_size==read(OUT/"weight-audit.json")["comparison_ranges_bytes"]:
        DATA.unlink()
        print("Released the temporary stock range cache.",flush=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--freeze",action="store_true")
    if parser.parse_args().freeze:freeze()
    else:work()
