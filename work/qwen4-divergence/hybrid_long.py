"""Validate the selected optional hybrid and its parent on a new, cold 128K ledger."""
import argparse
from contextlib import contextmanager
import gzip
import hashlib
from pathlib import Path
import socket
import subprocess
import sys

from family_edit import HERE,OUT,ROOT,RUNS,ADDR,PORT,EXE,read,write,placement
from native_compare import arguments
from packets import SYSTEM,generate,save,grade
from semantic_score import semantic_grade
from trace_data import digest
import experiment as ex
import run_public

SEED=582119
PACKETS=HERE/"hybrid-long-packet"
def freeze():
    target=OUT/"hybrid-long-protocol.json"
    if target.exists():raise FileExistsError(target)
    selected=read(OUT/"tensor-edit-summary.json")["selected"];assert selected==1
    old=read(ROOT/"outputs/Qwen4-backend-study/protocol.json")
    hashes=save(SEED,generate(SEED,old["chat_overhead"]),PACKETS)
    write(target,{"frozen_utc":ex.stamp(),"reason":"A short-context weight result is insufficient for the user's intended 128K deployment. Compare the selected hybrid and fully edited parent on a third newly generated 131072-token packet.",
           "new_seed":SEED,"packet_hashes":hashes,"selected_mask":selected,"order":["selected","edited"],"conditions":"Same Windows research executable, same physical main and draft expert resident sets, Q8 attention cache, MTP 1, ctx 135168, chunks 2048, static 1025 resident slots, greedy, 2304 total output tokens, 1408 thinking tokens, no parked cache and zero prompt reuse.",
           "outcomes":"Previously defined content-and-citation and literal schema scores. One additional packet is a deployment smoke test, not an independent estimate of broad superiority. Both binds cover the same 26 mixer arrays, with stock bytes only in the selected condition.",
           "source_sha256":digest(Path(__file__))})

@contextmanager
def research_server(first,manifest,folder):
    cmd,env=arguments(EXE,first,folder,manifest)
    for flag,value in (("--ctx","135168"),("--mtp","1"),("--chunk","2048")):cmd[cmd.index(flag)+1]=value
    tmp=folder/"probe-config.json";write(tmp,{"root":str((folder/"map-probe").resolve()),"prompt_len":0,"bypass_drafting":False,"force":None})
    env.update(STRATA_DECISION_PROBE=str(tmp),STRATA_DECISION_KEY="318be29a47b61daf")
    with socket.socket() as probe:probe.bind(("127.0.0.1",PORT))
    with (folder/"stderr.log").open("wb") as err,(folder/"stdout.log").open("wb") as out:
        p=subprocess.Popen(cmd,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            ex.ready(ADDR,240,p)
            assert "research tensor overlay: 26 validated bindings" in (folder/"stderr.log").read_text(encoding="utf8",errors="replace")
            ex.LAB=ADDR;run_public.BASE=ADDR;state,adjust=placement(1025)
            sample=[{"role":"user","content":"How many sides does a triangle have? Give one digit."}]
            ex.post(ADDR,"/slots/0?action=erase",{});first_answer=run_public.call(sample,False,cap=12,budget=0)
            config=read(tmp);config["prompt_len"]=first_answer["usage"]["prompt_tokens"];write(tmp,config)
            ex.post(ADDR,"/slots/0?action=erase",{});second_answer=run_public.call(sample,False,cap=12,budget=0)
            assert second_answer["answer"]==first_answer["answer"]
            config["prompt_len"]=0;write(tmp,config)
            resident=read(folder/"map-probe/resident.json");assert sum(map(len,resident))==1025
            info={"slots":state["expert_slots"],"adjustments":adjust,"actual_map_sha256":digest(folder/"map-probe/resident.json"),
                  "context":ex.get(ADDR,"/v1/models")["data"][0]["meta"]["n_ctx"],"warm_control_answer":first_answer["answer"]}
            write(folder/"engine.json",info);yield info
        finally:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=20)
                except subprocess.TimeoutExpired:p.kill();p.wait(timeout=8)
def run():
    path=OUT/"hybrid-long-results.json"
    if path.exists() and (OUT/"hybrid-long-restoration.json").exists():return read(path)
    protocol=read(OUT/"hybrid-long-protocol.json");assert digest(Path(__file__))==protocol["source_sha256"]
    selected=OUT/"optional-hybrid/bindings.json";sel=read(selected);atlas={r["name"]:r for r in read(OUT/"tensor-atlas.json")["rows"]}
    first=next((ex.APP/"models").glob("*00001-of-00002.gguf"));base=HERE/"hybrid-long-runs";base.mkdir(exist_ok=True)
    identity=base/"identity.json";entries={n:dict(v,offset=atlas[n]["byte_offset_in_shard"]) for n,v in sel["tensors"].items()}
    write(identity,{"format":"same-layout-gguf-v1","source":str(first),"tensors":entries})
    gold=read(PACKETS/f"{SEED}-key.json");msg=gzip.decompress((PACKETS/f"{SEED}-long.txt.gz").read_bytes()).decode();assert ex.sha(msg.encode())==protocol["packet_hashes"]["long"]
    rows=[];assert ex.get(ex.PUBLIC,"/health")["waiting"]==0
    try:
        assert ex.post(ex.PUBLIC,"/api/unload",{},240)["success"]
        for name,man in (("selected",selected),("edited",identity)):
            folder=base/name;f=folder/"result.json"
            if f.is_file():rows.append(read(f));continue
            with research_server(first,man,folder) as settings:
                ex.post(ADDR,"/slots/0?action=erase",{})
                data=run_public.call([{"role":"system","content":SYSTEM},{"role":"user","content":msg}],True,cap=2304,budget=1408)
                assert data["usage"]["prompt_tokens"]==131072 and data["timings"]["cache_n"]==0
                row={"condition":name,"engine":settings,"answer":data["answer"],"usage":data["usage"],"timings":data["timings"],
                     "first_generated_s":data["first_generated_s"],"first_visible_s":data["first_answer_s"],"wall_s":data["wall_s"],
                     "literal":grade(data["answer"],gold),"semantic":semantic_grade(data["answer"],gold),"finish":data["finish"]}
                write(f,row);rows.append(row);print("Optional 128K",name,row["semantic"]["strict"],"titles",row["semantic"]["fields"],"fields",flush=True)
        assert rows[0]["engine"]["actual_map_sha256"]==rows[1]["engine"]["actual_map_sha256"]
        result={"completed_utc":ex.stamp(),"seed":SEED,"runs":rows};write(path,result);return result
    finally:write(OUT/"hybrid-long-restoration.json",ex.production_warm())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--freeze",action="store_true")
    if p.parse_args().freeze:freeze()
    else:run()
