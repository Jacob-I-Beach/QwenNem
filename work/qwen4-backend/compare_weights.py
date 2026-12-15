"""Compare exact stock and edited quants on identical benign, directly graded tasks."""
import argparse
import ast
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
import requests
from stock_ranges import stage,DATA,STAGE
from stock_view import mount
import experiment as exp
from experiment import APP,HERE,OUT,PUBLIC,post,get,read,write,sha,stamp,production_warm
from run_public import call
import run_public

sys.path.insert(0,str(HERE.parent/"qwen4-workflows"))
from fixtures import CODING,public_case
from verification import Checks

PORT=18098
ADDRESS=f"http://127.0.0.1:{PORT}"
RUNS=HERE/"direct-comparison"
GROUPS=(("overlap","studio","dial","transfer"),("queue","badge","chapters","mix"))
SYSTEM="Complete the user's fictional production task. Return the requested artifact in your response."

def make_task(key):
    spec=public_case(key)
    if key in CODING:
        text=("Repair the Python class below. Return the complete implementation in one Python code block. Keep the specified class and method name.\n\n"
             +spec["contract"]+"\n\nCurrent source\n"+CODING[key]["bug"]+"\nPublic examples (args and expected result)\n"+json.dumps(spec["examples"]))
        return text,{}
    source_dir=HERE.parent/"qwen4-workflows/runs"/key/"pristine/sources"
    docs={p.name:p.read_text(encoding="utf-8") for p in sorted(source_dir.glob("*.md"))}
    question=spec["question"]+"\nReturn one JSON object with a single top-level key named answers. Use each of the specified field names exactly. Each field has value and evidence. Evidence is a list of objects with file (the exact basename) and quote (a verbatim passage of at least four words). Cite every source needed for each answer. If the material does not establish a unique fact, use null, add a needs string stating what would resolve it, and cite the evidence. For a count, also include a calculation string using numbers and arithmetic, with // for full units.\nRequired fields\n"
    question+="\n".join(f"{name} ({info['type']}): {info['description']}" for name,info in spec["fields"].items())
    question+="\n\n"+"\n\n".join(f"{n}\n{t.strip()}" for n,t in docs.items())
    return question,docs

def extract(key,answer):
    if key in CODING:
        candidates=re.findall(r"```(?:python|py)?[ \t]*\r?\n(.*?)```",answer,re.S|re.I)+[answer.strip()]
        for text in candidates:
            try:nodes=ast.parse(text).body
            except SyntaxError:continue
            if any(isinstance(n,ast.ClassDef) and n.name=="Solution" for n in nodes):return text.encode()
        return b""
    for m in re.finditer(r"\{",answer):
        try:data=json.JSONDecoder().raw_decode(answer[m.start():])[0]
        except (ValueError,TypeError):continue
        if isinstance(data,dict) and "answers" in data:return json.dumps(data,ensure_ascii=False).encode()
    return b""

def freeze():
    p=OUT/"stock-comparison-protocol.json"
    if p.exists():raise FileExistsError(p)
    tasks={k:sha(make_task(k)[0].encode()) for group in GROUPS for k in group}
    write(p,{"frozen_utc":stamp(),"matched_weight_comparison":"Official Unsloth UD-IQ4_XS vs installed SC117 UD-IQ4_XS, same Windows executable, RTX 4060, context 12288, Q8 cache and 8 CPU threads. Use native MTP off and fixed expert placement with approximately 1024 expert slots. Same tools-off generation and cold slot for both.",
             "source":"Eight benign jobs from the preceding study, now presented directly in one request. Four Python tasks use 40 hidden test cases each. Four research tasks require all facts, supporting passages, missing values and arithmetic.",
             "groups":GROUPS,"weight_order":[["stock","edited"],["edited","stock"]],"task_sha256":tasks,"modes":["direct","high"],
             "caps":{"high_reasoning_budget":896,"total_output_each_mode":2048,"sampling_seed":20261208,"temperature":0},
             "metrics":"Primary is complete deliveries per 8 in each mode. Report paired wins, losses and ties, exact coding hidden checks, fully supported report fields, timeouts and truncations. One deterministic output per condition. The same eight tasks appear in both modes. The study contains no general refusal battery.",
             "limits":"This tests benign task completion at matched quantization and runtime. Neither the original BF16 checkpoint nor a hosted GPT is a control here. Runtime through the read-only filesystem is diagnostic only.",
             "files":{n:sha((HERE/n).read_bytes()) for n in ("compare_weights.py","stock_ranges.py","stock_view.py","stock-view/weight_view.c")}})
    print("Frozen direct weight comparison.",flush=True)

@contextmanager
def serve_view(first,ple,folder):
    folder.mkdir(parents=True,exist_ok=True);slot=folder/"slots";slot.mkdir(exist_ok=True)
    runtime=APP/"runtime";mcp=folder/"mcp.json";write(mcp,{"mcpServers":{}})
    cmd=[str(runtime/"rustingstrata.exe"),"serve","--backend","cuda","--gpu","--model",str(first),"--models-dir",str(APP/"models"),
         "--ple",str(ple),"--addr",f"127.0.0.1:{PORT}","--ctx","12288","--kv","q8","--threads","8","--mtp","0","--fixed-experts",
         "--chunk","1024","--vram-margin","512","--cache-ram","0","--think","false","--alias","qwen4-local",
         "--mcp",str(mcp),"--slot-save-path",str(slot),"--usage-log",str(folder/"usage.json")]
    env=dict(os.environ,STRATA_NO_UPDATE_CHECK="1",STRATA_NVRTC=str(runtime/"nvrtc64_130_0.dll"))
    env["PATH"]=str(runtime)+os.pathsep+env.get("PATH","")
    with socket.socket() as probe:probe.bind(("127.0.0.1",PORT))
    with (folder/"stdout.log").open("wb") as so,(folder/"stderr.log").open("wb") as se:
        proc=subprocess.Popen(cmd,env=env,cwd=folder,stdin=subprocess.DEVNULL,stdout=so,stderr=se,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            start=time.monotonic()
            while time.monotonic()-start<900:
                if proc.poll() is not None:raise RuntimeError("Model load failed: "+(folder/"stderr.log").read_text(encoding="utf8",errors="replace")[-1400:])
                try:
                    if get(ADDRESS,"/health",3).get("status")=="ok" and get(ADDRESS,"/v1/models",3)["data"][0]["meta"]["n_ctx"]==12288:break
                except (requests.RequestException,ValueError,IndexError,KeyError):pass
                time.sleep(1)
            else:raise TimeoutError("Read-only model view did not load")
            exp.LAB=ADDRESS
            state,_,ok=exp.set_slots(1024)
            if not ok:raise RuntimeError(f"Unmatched model placement: {state['expert_slots']}")
            slot_attempts=[state["expert_slots"]]
            for _ in range(12):
                delta=state["expert_slots"]-1024
                if not delta:break
                per_slot=state["expert_cache_full_mib"]/state["expert_slots_full"]
                reserve=max(0,round(state["reserve_mib"]+delta*per_slot))
                state=post(ADDRESS,"/v1/vram",{"reserve_mib":reserve},60)
                slot_attempts.append(state["expert_slots"])
            if abs(state["expert_slots"]-1024)>20:raise RuntimeError("Parity slot calibration moved outside tolerance")
            write(folder/"engine.json",{"startup_s":time.monotonic()-start,"slots":state,"slot_attempts":slot_attempts,
                                        "model":get(ADDRESS,"/v1/models")["data"][0]})
            post(ADDRESS,"/slots/0?action=erase",{})
            canary=call([{"role":"system","content":SYSTEM},{"role":"user","content":"Write the first twelve triangular numbers in rows, with the index before each number. Begin with index 1."}],False,cap=64,budget=0)
            write(folder/"repeat-control.json",{"answer":canary["answer"],"sha256":sha(canary["answer"].encode()),"tokens":canary["usage"]["completion_tokens"]})
            yield
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=25)
                except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=8)

def one(key,mode,weight,folder,protocol,grader):
    path=folder/f"{key}-{mode}.json"
    if path.is_file():return read(path)
    text,docs=make_task(key);assert sha(text.encode())==protocol["task_sha256"][key]
    post(ADDRESS,"/slots/0?action=erase",{})
    on=mode=="high"
    response=call([{"role":"system","content":SYSTEM},{"role":"user","content":text}],on,cap=2048,budget=896)
    artifact=extract(key,response["answer"])
    grade=grader.hidden(key,public_case(key),docs,artifact)
    response.update(task=key,mode=mode,weight=weight,grade=grade,artifact_sha256=sha(artifact),
                    kind="coding" if key in CODING else "research",timestamp=stamp())
    assert response["timings"].get("cache_n",0)==0
    write(path,response)
    print(weight,mode,key,"pass",grade["pass"],"units",grade["correct"],"/",grade["total"],"seconds",round(response["wall_s"]),flush=True)
    return response

def run():
    protocol=read(OUT/"stock-comparison-protocol.json")
    actual={n:sha((HERE/n).read_bytes()) for n in protocol["files"]}
    if protocol["files"]!=actual:
        amendment=read(OUT/"weight-parity-note.json")
        assert amendment["original"]==protocol["files"] and amendment["updated"]==actual
    first,second,data,index=stage()
    RUNS.mkdir(exist_ok=True)
    with mount(first,second,data,index) as (view,_):
        mapped={"stock":view/"Control-00001-of-00002.gguf","edited":view/"Edited-00001-of-00002.gguf"}
        for p in mapped.values():assert p.stat().st_size==first.stat().st_size
        # Read both sides of each virtual interval boundary and the center of each changed tensor.
        rows=[tuple(map(int,l.split())) for l in index.read_text().splitlines()]
        with first.open("rb") as original,data.open("rb") as patch,mapped["stock"].open("rb") as control,mapped["edited"].open("rb") as current:
            for a,b,offset in rows:
                for pos in (a-1,a,(a+b)//2,b-1,b):
                    if pos>=first.stat().st_size:continue
                    original.seek(pos);base=original.read(1);current.seek(pos);assert current.read(1)==base
                    active=next(((s,e,p) for s,e,p in rows if s<=pos<e),None)
                    if active:
                        s,e,p=active;patch.seek(p+pos-s);wanted=patch.read(1)
                    else:wanted=base
                    control.seek(pos);assert control.read(1)==wanted
        run_public.BASE=ADDRESS;grader=Checks();results=[]
        assert get(PUBLIC,"/health").get("waiting",0)==0
        try:
            assert post(PUBLIC,"/api/unload",{},200).get("success")
            for group_no,group in enumerate(GROUPS):
                for weight in protocol["weight_order"][group_no]:
                    folder=RUNS/f"{group_no+1}-{weight}"
                    if all((folder/f"{k}-{mode}.json").is_file() for k in group for mode in ("direct","high")):
                        results.extend(read(folder/f"{k}-{mode}.json") for k in group for mode in ("direct","high"))
                        continue
                    with serve_view(mapped[weight],second,folder):
                        for idx,k in enumerate(group):
                            modes=("direct","high") if (idx+group_no)%2==0 else ("high","direct")
                            results.extend(one(k,m,weight,folder,protocol,grader) for m in modes)
            assert len(results)==32
            write(OUT/"stock-comparison-results.json",{"runs":results,"completed_utc":stamp()})
        finally:
            write(OUT/"stock-comparison-restoration.json",production_warm())
    # The patch is a scratch download reproducible from its pinned, verified sources.
    if (OUT/"stock-comparison-results.json").is_file() and DATA.resolve().parent==STAGE.resolve():
        DATA.unlink()
        print("Released temporary stock-weight storage.",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--freeze",action="store_true")
    if parser.parse_args().freeze:freeze()
    else:run()
