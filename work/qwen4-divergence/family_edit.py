"""A reversible 2x2x2 study of byte-verified tensor families, followed by blinded transfer scoring."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import requests

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=HERE.parent/"qwen4-backend"
sys.path.insert(0,str(OLD))
import experiment as ex
import stock_ranges as ranges
from compare_weights import make_task,extract,Checks,public_case,SYSTEM
from native_compare import arguments
from packets import tok
from tensor_tasks import CODE,DOC,bank,prompt,grade_response,reference_doc,document_grade
import run_public
from trace_data import digest

OUT=ROOT/"outputs/Qwen4-divergence-study";RUNS=HERE/"family-runs";PORT=18098;ADDR=f"http://127.0.0.1:{PORT}"
EXE=OUT/"runtime/rustingstrata-replay.exe";ORDER=(0,7,3,4,5,2,6,1)
FAMILIES={"mixer_outputs":1,"shared_outputs":2,"routed_outputs":4}
ANCHORS=(("chapters",False),("queue",True),("queue",False),("chapters",True))
TRANSFER=(("splice",False),("freight",True),("playlist",False),("captions",True))
read=ex.read;write=ex.write;sha=ex.sha

def label(mask):
    if mask==0:return "fully edited"
    if mask==7:return "fully stock"
    return "stock "+" + ".join(k.replace("_outputs","") for k,b in FAMILIES.items() if mask&b)
def path_source():
    stage=HERE/"tensor-range-cache";stage.mkdir(exist_ok=True)
    shutil=__import__("shutil")
    audit=ROOT/"outputs/Qwen4-backend-study/weight-audit.json";dest=stage/"weight-audit.json"
    if not dest.exists():shutil.copy2(audit,dest)
    assert digest(dest)==digest(audit)
    ranges.OUT=stage;ranges.STAGE=stage;ranges.DATA=stage/"official-ranges.bin";ranges.INDEX=stage/"regions.txt"
    return ranges.stage()
def paths(first,data,index):
    atlas=read(OUT/"tensor-atlas.json");mapping={r["byte_offset_in_shard"]:r for r in atlas["rows"] if r["differs_from_stock"]}
    indices=[tuple(map(int,l.split())) for l in index.read_text().splitlines()]
    assert len(indices)==len(mapping)==78
    result={}
    for mask in ORDER:
        d={}
        for a,b,packed in indices:
            r=mapping[a];group=FAMILIES[r["experimental_family"]]
            if mask and not mask&group:continue
            d[r["name"]]={"offset":packed if mask else a,"span":b-a,"dims":r["shape_gguf"],"ty":r["ggml_type"]}
        assert len(d)==(26*mask.bit_count() if mask else 78)
        p=RUNS/f"binding-{mask}.json";write(p,{"format":"same-layout-gguf-v1","source":str((data if mask else first).resolve()),"tensors":d});result[mask]=p
    return result

def controls(grader):
    code_refs={
      "splice":"""class Solution:
    def spliceRegions(self,start,end,edits):
        if end<=start: return []
        cuts={start,end}
        for a,b,m in edits:
            if m in ('mute','dub','clean') and a<b:
                cuts.update([max(start,min(end,a)),max(start,min(end,b))])
        cuts=sorted(cuts);out=[]
        for a,b in zip(cuts,cuts[1:]):
            mode=next((m for x,y,m in reversed(edits) if x<=a<y and m in ('mute','dub','clean')),'clean')
            if mode=='clean':continue
            if out and out[-1][1]==a and out[-1][2]==mode:out[-1][1]=b
            else:out.append([a,b,mode])
        return out""",
      "playlist":"""class Solution:
    def bestTakeList(self,items):
        from functools import lru_cache
        seq=sorted((a,b,i,v) for i,(a,b,v) in enumerate(items) if a<b)
        @lru_cache(None)
        def solve(i):
            if i>=len(seq):return (0,0,())
            a,b,idx,v=seq[i];j=i+1
            while j<len(seq) and seq[j][0]<b:j+=1
            neg,dur,ids=solve(j)
            return min(solve(i+1),(neg-v,dur+b-a,(idx,)+ids))
        return list(solve(0)[2])"""}
    result={}
    for name,src in code_refs.items():
        yes=grade_response(name,"```python\n"+src+"\n```",grader)
        no=grade_response(name,"```python\n"+CODE[name][2]+"\n```",grader)
        assert yes["pass"] and not no["pass"];result[name]={"reference":yes,"starter":no}
    for name in DOC:
        baseline=reference_doc(name);a=document_grade(name,json.dumps(baseline));assert a["pass"]
        negs=[]
        for field in DOC[name]["gold"]:
            other=json.loads(json.dumps(baseline));other["answers"][field]["evidence"]=[{"file":"unknown.txt","quote":"A fabricated quote not present."}]
            neg=document_grade(name,json.dumps(other));assert not neg["pass"];negs.append(neg["correct"])
        result[name]={"reference":a["correct"],"false_citations_units":negs}
    return result
def freeze():
    dest=OUT/"tensor-edit-protocol.json"
    if dest.exists():raise FileExistsError(dest)
    checks=controls(Checks());atlas=read(OUT/"tensor-atlas.json")
    assert sorted(sum(r["experimental_family"]==f for r in atlas["rows"]) for f in FAMILIES)==[26,26,26]
    write(OUT/"tensor-transfer-grader-controls.json",checks)
    write(dest,{"frozen_utc":ex.stamp(),"question":"Can combinations of original and edited tensor bytes improve benign task completion, and does a hybrid selected on two known problems transfer to new material?",
      "domain":"All three factors operate on the stock-versus-SC117 differences in blocks 8–33 of the same UD-IQ4_XS quantization. Each has 26 tensors. Factor 1 restores attention or recurrent mixer output writers. Factor 2 restores shared feed-forward output writers. Factor 4 restores stacked routed-expert output writers. 0 is all edited and 7 is exact stock.",
      "factors":FAMILIES,"order":list(ORDER),"anchor_tasks":ANCHORS,"anchor_hashes":{t:sha(make_task(t)[0].encode()) for t,on in ANCHORS},
      "selection":"Among the six hybrids only, maximize fully passing anchor conditions, then hidden coding checks passed out of 160. Ties use fewer converted tensor regions then the lower numeric mask. Fixed before inference. Discovery tasks and their earlier endpoint outcomes were already known.",
      "fresh_tasks":TRANSFER,"transfer_prompt_hashes":{t:sha(prompt(t).encode()) for t,on in TRANSFER},
      "test_hashes":{t:sha(json.dumps(bank(t) if t in CODE else DOC[t]['gold'],sort_keys=True).encode()) for t,on in TRANSFER},
      "transfer":"After the hybrid is selected, run it, the unchanged edited endpoint and stock on the same four new tasks. Two Python repairs have 40 hidden tests each and two source dossiers have four separately supported fields each. The held-out prompts and keys are frozen before selecting the hybrid. No test data is used for student training.",
      "primary":"Complete jobs, then hidden check or supported field counts. A hybrid beating both controls on the discovery work alone is an engineering lead. To claim a pilot gain on transfer, require more complete unseen jobs than both controls and no solved control job lost. Four unrelated transfer tasks still cannot support a general intelligence claim.",
      "controls":"Same research executable, prompt bytes, greedy decoding, Q8 attention cache, no MTP, 12288-token allocation, eight CPU threads, 1030 resident slots, and entire resident map checked across conditions. Source outputs graded on applicable evidence including missing facts. No refusal behavior or harmful task battery.",
      "teacher":"Codex authors the training examples and concise demonstrated solutions when training is attempted. Independent programs and source cases determine acceptance. The tensor swap study updates no gradients and is separate from future student training.",
      "source_sha256":{n:digest(HERE/n) for n in ("family_edit.py","tensor_tasks.py","shared-prefix-engine/src/gguf.rs","shared-prefix-engine/src/decision_probe.rs")}})
    print("Frozen eight tensor combinations, four discovery conditions and four disjoint transfer tasks.",flush=True)

def placement(target):
    st,_,ok=ex.set_slots(target);assert ok
    seen=[(st["reserve_mib"],st["expert_slots"])];best=seen[0]
    for _ in range(64):
        n=st["expert_slots"]
        if n==target:return st,seen
        if abs(n-target)<abs(best[1]-target):best=seen[-1]
        req=max(0,round(st["reserve_mib"]+(n-target)*st["expert_cache_full_mib"]/st["expert_slots_full"]))
        if req in {r for r,s in seen}:req=next(x for d in range(1,500) for x in (max(0,best[0]-d),best[0]+d) if x not in {r for r,s in seen})
        st=ex.post(ADDR,"/v1/vram",{"reserve_mib":req},85);seen.append((st["reserve_mib"],st["expert_slots"]))
    raise RuntimeError(f"Unable to obtain {target} exact slots, nearest {best}")

@contextmanager
def serve(mask,first,manifest,folder):
    folder.mkdir(parents=True,exist_ok=True);cmd,env=arguments(EXE,first,folder,manifest)
    cfg=folder/"config.json";write(cfg,{"root":str((folder/"canary-probe").resolve()),"prompt_len":0,"bypass_drafting":False,"force":None})
    env.update(STRATA_DECISION_PROBE=str(cfg),STRATA_DECISION_KEY="47345a98f3ae2221")
    with socket.socket() as s:s.bind(("127.0.0.1",PORT))
    with (folder/"stderr.log").open("wb") as err,(folder/"stdout.log").open("wb") as out:
        p=subprocess.Popen(cmd,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            lim=time.monotonic()+220
            while time.monotonic()<lim:
                if p.poll() is not None:raise RuntimeError("Family model load failed: "+(folder/"stderr.log").read_text(errors="replace")[-800:])
                try:
                    if ex.get(ADDR,"/health",3).get("status")=="ok" and ex.get(ADDR,"/v1/models",3)["data"][0]["meta"]["n_ctx"]==12288:break
                except (requests.RequestException,ValueError,IndexError,KeyError):pass
                time.sleep(.8)
            else:raise TimeoutError("Model startup")
            count=mask.bit_count()*26 if mask else 78
            assert f"research tensor overlay: {count} validated bindings" in (folder/"stderr.log").read_text(encoding="utf-8",errors="replace")
            st,tries=placement(1030)
            messages=[{"role":"system","content":SYSTEM},{"role":"user","content":"Return the number of sides of a triangle as one digit."}]
            ex.post(ADDR,"/slots/0?action=erase",{})
            first_response=run_public.call(messages,False,cap=12,budget=0)
            config=read(cfg);config["prompt_len"]=first_response["usage"]["prompt_tokens"];write(cfg,config)
            ex.post(ADDR,"/slots/0?action=erase",{});again=run_public.call(messages,False,cap=12,budget=0)
            assert again["answer"]==first_response["answer"]
            config["prompt_len"]=0;write(cfg,config)
            resident=read(folder/"canary-probe/resident.json");assert sum(map(len,resident))==1030
            receipt={"mask":mask,"tensor_bindings":count,"slots":st["expert_slots"],"slot_adjustments":tries,
                     "placement_sha256":sha(json.dumps(resident,separators=(",",":")).encode()),"canary":again["answer"]}
            write(folder/"engine.json",receipt);yield receipt
        finally:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=20)
                except subprocess.TimeoutExpired:p.kill();p.wait(timeout=8)

def response(mask,key,on,where,plan,grader,transfer):
    dest=where/f"{key}-{'high' if on else 'direct'}.json"
    if dest.exists():return read(dest)
    msg=prompt(key) if transfer else make_task(key)[0]
    expected=plan["transfer_prompt_hashes" if transfer else "anchor_hashes"][key];assert sha(msg.encode())==expected
    ex.post(ADDR,"/slots/0?action=erase",{})
    res=run_public.call([{"role":"system","content":SYSTEM},{"role":"user","content":msg}],on,cap=2048,budget=896)
    assert res["timings"].get("cache_n",0)==0
    if transfer:graded=grade_response(key,res["answer"],grader)
    else:graded=grader.hidden(key,public_case(key),{},extract(key,res["answer"]))
    row={"task":key,"mode":"high" if on else "direct","mask":mask,"answer":res["answer"],"grade":graded,
         "usage":res["usage"],"wall_s":res["wall_s"],"finish":res["finish"],"prompt_sha256":expected}
    write(dest,row);print("Tensor",mask,key,row["mode"],graded["correct"],"/",graded["total"],"pass",graded["pass"],flush=True)
    return row

def phase(mask,kind,first,man,plan,grader):
    folder=RUNS/f"{kind}-{mask}";dest=folder/"result.json"
    if dest.exists():return read(dest)
    with serve(mask,first,man,folder) as receipt:
        sequence=TRANSFER if kind=="transfer" else ANCHORS
        rows=[response(mask,key,on,folder,plan,grader,kind=="transfer") for key,on in sequence]
        result={"mask":mask,"name":label(mask),"engine":receipt,"runs":rows,"strict":sum(r["grade"]["pass"] for r in rows),
                "units":sum(r["grade"]["correct"] for r in rows),"units_possible":sum(r["grade"]["total"] for r in rows),
                "tokens":sum(r["usage"]["completion_tokens"] for r in rows)}
        write(dest,result);return result

def select(conditions):
    return min((v for v in conditions if 0<v["mask"]<7),key=lambda v:(-v["strict"],-v["units"],v["mask"].bit_count(),v["mask"]))["mask"]
def run():
    plan=read(OUT/"tensor-edit-protocol.json");assert all(digest(HERE/n)==v for n,v in plan["source_sha256"].items())
    first,second,data,index=path_source();RUNS.mkdir(exist_ok=True)
    bind=paths(first,data,index);grader=Checks();ex.LAB=ADDR;run_public.BASE=ADDR
    assert ex.get(ex.PUBLIC,"/health")["waiting"]==0
    try:
        assert ex.post(ex.PUBLIC,"/api/unload",{},240)["success"]
        anchors=[phase(m,"anchor",first,bind[m],plan,grader) for m in ORDER]
        assert len({v["engine"]["placement_sha256"] for v in anchors})==1
        chosen=select(anchors)
        write(OUT/"hybrid-selection.json",{"selected_mask":chosen,"name":label(chosen),"selected_utc":ex.stamp(),"anchor_scores":[[v['mask'],v['strict'],v['units']] for v in anchors]})
        transfer=[phase(m,"transfer",first,bind[m],plan,grader) for m in (chosen,0,7)]
        assert len({v["engine"]["placement_sha256"] for v in anchors+transfer})==1
        write(OUT/"tensor-edit-results.json",{"completed_utc":ex.stamp(),"engine_sha256":digest(EXE),"anchors":anchors,"selected":chosen,"transfer":transfer,
              "verified_stock":read(data.parent/"stock-view-verification.json")})
    finally:write(OUT/"tensor-edit-restoration.json",ex.production_warm())
    if data.resolve().parent==(HERE/"tensor-range-cache").resolve() and data.stat().st_size==read(ex.OUT/"weight-audit.json")["comparison_ranges_bytes"]:
        data.unlink();print("Released this experiment's temporary public weight ranges.",flush=True)
if __name__=="__main__":
    import argparse
    a=argparse.ArgumentParser();a.add_argument("--freeze",action="store_true")
    if a.parse_args().freeze:freeze()
    else:run()
