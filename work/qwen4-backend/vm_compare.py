"""Run the two equal-precision weight conditions in one WSL distro, using only its loopback socket."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request
import hashlib

PORT=18098
URL=f"http://127.0.0.1:{PORT}"
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def stamp():return time.time()
def save(p,v):
    temp=p.with_suffix(".new");temp.write_text(json.dumps(v,ensure_ascii=False)+"\n",encoding="utf-8");temp.replace(p)
def http(route,body=None,timeout=40):
    req=urllib.request.Request(URL+route,data=json.dumps(body).encode() if body is not None else None,headers={"Content-Type":"application/json"})
    with opener.open(req,timeout=timeout) as r:return json.load(r)
def ask(history,on,cap,budget):
    payload={"model":"qwen4-local","messages":history,"temperature":0,"seed":20261208,"reasoning_effort":"high" if on else "none",
             "chat_template_kwargs":{"enable_thinking":on},"max_tokens":cap,"stream":True,"stream_options":{"include_usage":True}}
    if on:payload["thinking_budget"]=budget
    start=time.monotonic();events=[];usage={};timings={};reason=0;first=None;visible=None;finish=None
    req=urllib.request.Request(URL+"/v1/chat/completions",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with opener.open(req,timeout=1800) as r:
        for line in r:
            if not line.startswith(b"data:"):continue
            raw=line[5:].strip()
            if raw==b"[DONE]":break
            e=json.loads(raw)
            if "error" in e:raise RuntimeError(e["error"])
            usage.update(e.get("usage") or {});timings.update(e.get("timings") or {})
            for ch in e.get("choices",[]):
                b=ch.get("delta") or {};v=b.get("content") or "";rs=b.get("reasoning_content") or ""
                if (v.strip() or rs.strip()) and first is None:first=time.monotonic()-start
                if v.strip() and visible is None:visible=time.monotonic()-start
                if v:events.append(v)
                reason+=len(rs);finish=ch.get("finish_reason") or finish
    return {"answer":"".join(events),"usage":usage,"timings":timings,"reasoning_characters":reason,"finish":finish,"tools":[],
            "first_generated_s":first,"first_answer_s":visible,"wall_s":round(time.monotonic()-start,3)}

def placement(target):
    s=http("/v1/vram",{});assert not s.get("mapped")
    trace=[s["expert_slots"]]
    for i in range(18):
        delta=s["expert_slots"]-target
        if not delta:break
        intercept=s["vram_free_mib"] if i==0 else s["reserve_mib"]
        reserve=max(0,round(intercept+delta*s["expert_cache_full_mib"]/s["expert_slots_full"]))
        s=http("/v1/vram",{"reserve_mib":reserve},80);trace.append(s["expert_slots"])
    if abs(s["expert_slots"]-target)>20:raise RuntimeError("Expert placement outside prespecified tolerance: "+str(trace))
    return s,trace

@contextmanager
def server(first,second,engine,nvrtc,folder):
    folder.mkdir(parents=True,exist_ok=True);slot=folder/"slots";slot.mkdir(exist_ok=True)
    mcp=folder/"mcp.json";save(mcp,{"mcpServers":{}})
    env=os.environ.copy()
    for key,sub in (("XDG_CACHE_HOME","cache"),("XDG_CONFIG_HOME","config"),("XDG_DATA_HOME","appdata"),("CUDA_CACHE_PATH","cuda-cache")):
        dest=folder.parent/sub;dest.mkdir(exist_ok=True);env[key]=str(dest)
    env.update(STRATA_NVRTC=str(nvrtc),STRATA_NO_UPDATE_CHECK="1",LD_LIBRARY_PATH=str(engine.parent)+":/usr/lib/wsl/lib:"+env.get("LD_LIBRARY_PATH",""))
    args=[str(engine),"serve","--gpu","--backend","cuda","--model",str(first),"--ple",str(second),"--models-dir",str(second.parent),
          "--addr",f"127.0.0.1:{PORT}","--ctx","12288","--kv","q8","--threads","8","--mtp","0","--fixed-experts","--chunk","1024",
          "--vram-margin","512","--cache-ram","0","--think","false","--alias","qwen4-local","--mcp",str(mcp),"--slot-save-path",str(slot),
          "--usage-log",str(folder/"usage.json")]
    path=folder/"stderr.log"
    with path.open("wb") as log,(folder/"stdout.log").open("wb") as out:
        p=subprocess.Popen(args,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=log)
        try:
            start=time.monotonic()
            while time.monotonic()-start<900:
                if p.poll() is not None:raise RuntimeError(f"Linux engine exit {p.returncode}: "+path.read_text(errors="replace")[-1650:])
                try:
                    if http("/health",timeout=3).get("status")=="ok" and http("/v1/models",timeout=3)["data"][0]["meta"]["n_ctx"]==12288:break
                except (OSError,ValueError,KeyError,IndexError):pass
                time.sleep(1)
            else:raise TimeoutError("Linux CUDA engine did not finish loading the public weight view")
            slots,trace=placement(1024)
            save(folder/"engine.json",{"startup_s":time.monotonic()-start,"slots":slots,"slot_attempts":trace,"model":http("/v1/models")["data"][0]})
            yield
        finally:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=15)
                except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)

def check_bytes(view,first,second,data,index):
    rows=[tuple(map(int,l.split())) for l in index.read_text().splitlines()]
    stock=view/"Control-00001-of-00002.gguf";edited=view/"Edited-00001-of-00002.gguf"
    assert stock.stat().st_size==edited.stat().st_size==first.stat().st_size
    assert (view/"Control-00002-of-00002.gguf").stat().st_size==second.stat().st_size
    with first.open("rb") as original,data.open("rb") as patch,stock.open("rb") as a,edited.open("rb") as b:
        for start,end,_ in rows:
            for pos in (start-1,start,(start+end)//2,end-1,end):
                if pos>=first.stat().st_size:continue
                original.seek(pos);reference=original.read(1);b.seek(pos);assert b.read(1)==reference
                block=next(((x,p) for x,y,p in rows if x<=pos<y),None)
                if block:
                    x,p=block;patch.seek(p+pos-x);reference=patch.read(1)
                a.seek(pos);assert a.read(1)==reference

def main():
    view,first,second,data,index,engine,nvrtc,input_path,outdir=map(Path,sys.argv[1:])
    tasks=json.loads(input_path.read_text(encoding="utf-8"));system=tasks["system"]
    check_bytes(view,first,second,data,index)
    print("Linux reader verified both models at each stock tensor boundary.",flush=True)
    for group_no,group in enumerate(tasks["groups"]):
        for weight in tasks["weight_order"][group_no]:
            folder=outdir/f"{group_no+1}-{weight}";name="Control" if weight=="stock" else "Edited"
            if all((folder/f"{k}-{m}.json").is_file() for k in group for m in ("direct","high")):continue
            print("Loading Linux CUDA",group_no+1,weight,flush=True)
            with server(view/(name+"-00001-of-00002.gguf"),second,engine,nvrtc,folder):
                http("/slots/0?action=erase",{})
                c=ask([{"role":"system","content":system},{"role":"user","content":"Write the first twelve triangular numbers in rows, with the index before each number. Begin with index 1."}],False,64,0)
                save(folder/"repeat-control.json",{"answer":c["answer"],"sha256":hashlib.sha256(c["answer"].encode()).hexdigest(),"tokens":c["usage"]["completion_tokens"]})
                print("Canary",weight,round(c["wall_s"],1),"seconds",flush=True)
                for ix,k in enumerate(group):
                    modes=("direct","high") if (ix+group_no)%2==0 else ("high","direct")
                    for mode in modes:
                        dest=folder/f"{k}-{mode}.json"
                        if dest.is_file():continue
                        http("/slots/0?action=erase",{})
                        r=ask([{"role":"system","content":system},{"role":"user","content":tasks["inputs"][k]}],mode=="high",2048,896)
                        assert r["timings"].get("cache_n",0)==0 and r["usage"]["completion_tokens"]>0
                        r.update(task=k,mode=mode,weight=weight,timestamp=stamp())
                        save(dest,r)
                        print(weight,mode,k,r["usage"]["completion_tokens"],"tokens",round(r["wall_s"],1),"seconds",flush=True)
if __name__=="__main__":main()
