"""Run the prespecified first-divergence and counterfactual comparisons on one local RTX 4060."""
import argparse
from contextlib import contextmanager
import gzip
import hashlib
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=HERE.parent/"qwen4-backend";sys.path.insert(0,str(OLD))
import experiment as ex
from packets import SEEDS,SPEED,SYSTEM,generate,save
from semantic_score import semantic_grade
import run_public
from trace_data import compare,fork,trace,route_rows

OUT=ROOT/"outputs/Qwen4-divergence-study";RUNS=HERE/"runs";DATA=HERE/"packets"
EXE=OUT/"runtime/rustingstrata-probe.exe";LAB="http://127.0.0.1:18197"
HISTORY=39463;FRESH=804773
SLOTS={"B":1014,"C":1424}
PRIMARY=[("B",False),("C",True),("C",False),("B",True)]
def stamp():return ex.stamp()
read=ex.read;write=ex.write;sha=ex.sha
def file_sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def suffix(arm,bypass):return arm+("-single" if bypass else "-draft")
def item(name):return RUNS/name
def secret():
    p=HERE/"private-equality.key"
    if not p.is_file():p.write_text(secrets.token_hex(8),encoding="ascii")
    return p.read_text(encoding="ascii").strip()
def long_text(seed,kind):
    src=(OLD/"packets" if seed==HISTORY else DATA)/f"{seed}-{kind}.txt.gz"
    return gzip.decompress(src.read_bytes()).decode("utf-8")
def gold(seed):return read((OLD/"packets" if seed==HISTORY else DATA)/f"{seed}-key.json")

def freeze():
    path=OUT/"protocol.json"
    if path.exists():raise FileExistsError(path)
    OUT.mkdir(parents=True,exist_ok=True);RUNS.mkdir(exist_ok=True)
    old=read(ex.OUT/"protocol.json");historical=read(ex.OUT/"memory-repeat-protocol.json")
    packet=generate(FRESH,old["chat_overhead"]);fresh=save(FRESH,packet,DATA)
    plan={"frozen_utc":stamp(),"purpose":"Trace the first different actually emitted token on identical full inputs; isolate the verification/drafting pathway and test a one-token causal intervention.",
          "hardware":"RTX 4060 8 GB, Windows, CUDA, SC117 Qwen4-35B-A3B UD-IQ4_XS. Same GGUFs and template as the previous experiment.",
          "settings":{"context":135168,"actual_prompt":131072,"kv":"q4","chunk":2048,"cpu_threads":8,"draft_head_resident":True,
                      "draft_depth_at_startup":1,"static_experts":True,"parked_mib":0,"sampling":"greedy","seed":20261208,"total_output":2304,"thinking_budget":1408},
          "discovery_seed":HISTORY,"transfer_seed":FRESH,"packet_hashes":{str(HISTORY):old["packet_hashes"][str(HISTORY)],str(FRESH):fresh},
          "original_answers":{a:historical["conditions"][a]["original_answer_sha256"] for a in SLOTS},"required_slots":SLOTS,
          "factorial_order":[suffix(a,b) for a,b in PRIMARY],"activation":"Draft bypass is applied at the start of the measured decode only. Both configurations load the draft head and use identical warm-up and prefill settings. Compare actual per-layer resident sets within a placement across configurations.",
          "positive_controls":"Test a small prompt with tracing off and on, a sham substitution and a different-token substitution. Verify the first change is at the requested position and the chosen tag was actually emitted. The original B and C long final answers must each reproduce its historical SHA-256 to attribute this trace to the earlier failure.",
          "primary":"For each cold 128K condition find the longest shared prefix of actual committed token tags, and the first differing choice. At that common history, record the two winner ranks, signed logit margins and target batch geometry; compare prefill logits bitwise and top-eight routing, weights, and CPU/GPU placement across layers. Positions are reported one-based. Local token tags have no collisions within this vocabulary.",
          "interventions":"Use the first mutually observed target decision of B-draft versus C-draft where the committed tokens differ. Force C to its own observed token as sham, then force C to B's token and B to C's token. Change just that target choice, keeping the chosen placement. Count only verified interventions with unchanged prefix, matching prefill state and placement, and the intended committed token. The donor token is available in hindsight and is a diagnostic intervention.",
          "transfer":"On one new independently seeded ledger from the same generator, run C then B at normal drafting, using the same context length and controls. Compare both content and output divergence; one new packet is no estimate of population prevalence.",
          "grading":"Use the previously frozen semantic scorer with the original exact field and citation checks, together with the literal schema score. Known and fresh ledgers each contain three titles and fifteen scored fields. A correct title needs all five items, including the five exact source record IDs.",
          "privacy":"The lab process traces only a selected synthetic prompt length. The shared report summarizes numeric decisions and router differences. Neither source text from internal thinking nor reconstructible token sequences are delivered.",
          "source_sha256":{n:file_sha(HERE/n) for n in ("study.py","trace_data.py","engine/src/decision_probe.rs","engine/src/gpu_model.rs","engine/src/main.rs","engine/src/lib.rs")}}
    write(path,plan);secret()
    print("Frozen full-context protocol and fresh ledger",FRESH,flush=True)

def cfg(folder,requested_len,bypass=False,forced=None,path=None):
    probe=path if path else folder/"probe"
    write(folder/"config.json",{"root":str(probe.resolve()),"prompt_len":requested_len,"bypass_drafting":bypass,"force":forced})

@contextmanager
def serve(folder):
    folder.mkdir(parents=True,exist_ok=True);slots=folder/"slots";slots.mkdir(exist_ok=True)
    write(folder/"mcp.json",{"mcpServers":{}});cfg(folder,0)
    with socket.socket() as s:s.bind(("127.0.0.1",18197))
    orig_rt=ex.APP/"runtime";weight=next((ex.APP/"models").glob("*00001-of-00002.gguf"))
    args=[str(EXE),"serve","--gpu","--backend","cuda","--model",str(weight),"--models-dir",str(weight.parent),"--addr","127.0.0.1:18197",
          "--ctx","135168","--cache-ram","0","--kv","q4","--threads","8","--chunk","2048","--mtp","1","--vram-margin","512",
          "--think","false","--alias","qwen4-local","--mcp",str(folder/"mcp.json"),"--usage-log",str(folder/"usage.json"),
          "--slot-save-path",str(slots),"--fixed-experts"]
    env=dict(os.environ,STRATA_NO_UPDATE_CHECK="1",STRATA_NVRTC=str(orig_rt/"nvrtc64_130_0.dll"),
             STRATA_DECISION_PROBE=str(folder/"config.json"),STRATA_DECISION_KEY=secret(),PATH=str(orig_rt)+os.pathsep+os.environ.get("PATH",""))
    with (folder/"stderr.log").open("wb") as err,(folder/"stdout.log").open("wb") as out:
        proc=subprocess.Popen(args,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            ex.ready(LAB,210,proc)
            yield ex.memory_line(folder/"stderr.log")
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=20)
                except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)

def set_slots(expected):
    state,_,ok=ex.set_slots(expected);assert ok
    tried=[(state["reserve_mib"],state["expert_slots"])]
    best=tried[0]
    for attempt in range(65):
        count=state["expert_slots"]
        if count==expected:return state,tried
        if abs(count-expected)<abs(best[1]-expected):best=tried[-1]
        step=(count-expected)*state["expert_cache_full_mib"]/state["expert_slots_full"]
        reserve=max(0,round(state["reserve_mib"]+step))
        if reserve in {x for x,_ in tried}:
            reserve=next(i for d in range(1,500) for i in (max(0,best[0]-d),best[0]+d) if i not in {x for x,_ in tried})
        state=ex.post(LAB,"/v1/vram",{"reserve_mib":reserve},80);tried.append((state["reserve_mib"],state["expert_slots"]))
    raise RuntimeError(f"Could not obtain exactly {expected} expert slots; best {best}.")

def complete(text,on,cap,budget):
    ex.clean()
    r=run_public.call([{"role":"system","content":SYSTEM},{"role":"user","content":text}],on,cap=cap,budget=budget)
    assert r["timings"].get("cache_n",0)==0
    return r

def smoke():
    receipt=OUT/"observer-controls.json"
    if receipt.is_file():return read(receipt)
    folder=item("preflight")
    with serve(folder):
        set_slots(1014);base=complete(SPEED["table"],False,24,0);n=base["usage"]["prompt_tokens"]
        records={}
        for key,forced in (("observe",None),("sham","same"),("change","alternate"),("single",None)):
            trial=folder/key;trial.mkdir(exist_ok=True)
            force=None
            if forced:
                source=trace(folder/"observe");j=3;record=source["decisions"][j]
                force={"index":j,"tag":record["top"][0 if forced=="same" else 1][0]}
            cfg(folder,n,bypass=key=="single",forced=force,path=trial/"probe")
            answer=complete(SPEED["table"],False,24,0);t=trace(trial)
            if len(t["committed"])!=answer["usage"]["completion_tokens"]:raise RuntimeError("Trace did not match streamed usage")
            if key=="observe":assert answer["answer"]==base["answer"]
            routes=route_rows(trial);assert len({layer for _,layer in routes})==40
            records[key]={"answer_sha":sha(answer["answer"].encode()),"length":len(t["committed"]),"route_layers":40,
                          "placement":t["placement_hash"],"target_widths":sorted({v["width"] for v in t["decisions"].values() if v["stage"]=="target"})}
        original=trace(folder/"observe");sham=trace(folder/"sham");changed=trace(folder/"change");single=trace(folder/"single")
        assert original["committed"]==sham["committed"] and fork(original,changed)==3
        assert changed["decisions"][3]["winner"]==original["committed"][3] and changed["committed"][3]==original["decisions"][3]["top"][1][0]
        assert all(t["residents"]==original["residents"] for t in (sham,changed,single))
        assert records["single"]["target_widths"]==[1] and 2 in records["observe"]["target_widths"]
        proof={"ordinary_answer_matches_observer":True,"sham_token_stream_identical":True,"alternate_first_changed_zero_based":3,
               "unchanged_resident_map":True,"records":records}
        write(receipt,proof);print("Observer, sham, one-token change, routing and draft-bypass controls passed.",flush=True)
    return proof

def trial(name,arm,bypass,seed,protocol,forced=None):
    f=item(name);saved=f/"result.json"
    if saved.exists():return read(saved)
    raw=long_text(seed,"long");assert sha(raw.encode())==protocol["packet_hashes"][str(seed)]["long"]
    print("Starting",name,"with",SLOTS[arm],"slots",flush=True)
    with serve(f) as layout:
        state,adjust=set_slots(SLOTS[arm])
        # Replay the discovery job's precursors in exactly the original order.
        for key in reversed(SPEED):complete(SPEED[key],False,144,0)
        compact=complete(long_text(seed,"short"),True,2304,1408)
        cfg(f,131072,bypass,forced)
        r=complete(raw,True,2304,1408);t=trace(f);key=gold(seed)
        assert r["usage"]["prompt_tokens"]==131072 and len(t["committed"])==r["usage"]["completion_tokens"]
        assert sum(map(len,t["residents"]))==state["expert_slots"]
        coverage={v["width"] for v in t["decisions"].values() if v["stage"]=="target"}
        if bypass:assert coverage=={1}
        else:assert 2 in coverage
        first_none=[i for i in range(len(t["committed"])) if i not in t["decisions"]]
        assert len(first_none)<=12,"Too many emitted positions lacked a target decision"
        if forced is not None:
            i=forced["index"];assert t["committed"][i]==forced["tag"] and t["decisions"][i]["chosen"]==forced["tag"]
        from packets import grade
        row={"name":name,"arm":arm,"seed":seed,"bypass":bypass,"forced_index":None if forced is None else forced["index"],
             "slot_count":state["expert_slots"],"slot_adjustments":adjust,"placement_sha256":t["placement_hash"],"allocation":layout,
             "prefill_sha256":file_sha(t["root"]/"prefill.f32"),"visible_answer_sha256":sha(r["answer"].encode()),"answer":r["answer"],
             "semantic":semantic_grade(r["answer"],key),"literal":grade(r["answer"],key),"compact_semantic":semantic_grade(compact["answer"],key),
             "usage":r["usage"],"timings":r["timings"],"duration_s":r["wall_s"],"finish":r["finish"],"thinking_close_index":t["close"],
             "logged_target_decisions":len(t["decisions"]),"positions_without_target_choice":len(first_none),"target_widths":sorted(coverage)}
        write(saved,row);print(name,"titles",row["semantic"]["strict"],"fields",row["semantic"]["fields"],"tokens",len(t["committed"]),"elapsed",round(r["wall_s"]),flush=True)
        return row

def run():
    protocol=read(OUT/"protocol.json");assert all(file_sha(HERE/n)==h for n,h in protocol["source_sha256"].items())
    assert EXE.is_file();ex.LAB=LAB;run_public.BASE=LAB
    assert ex.get(ex.PUBLIC,"/health")["waiting"]==0
    all_rows=[]
    try:
        assert ex.post(ex.PUBLIC,"/api/unload",{},240)["success"];smoke()
        for arm,single in PRIMARY:all_rows.append(trial(suffix(arm,single),arm,single,HISTORY,protocol))
        b=trace(item("B-draft"));c=trace(item("C-draft"));index=fork(b,c)
        replicated=all(read(item(a+"-draft")/"result.json")["visible_answer_sha256"]==protocol["original_answers"][a] for a in SLOTS)
        eligible=replicated and index is not None and index in b["decisions"] and index in c["decisions"]
        write(OUT/"fork-selection.json",{"historical_answers_replicated":replicated,"first_difference_one_based":None if index is None else index+1,"eligible_for_intervention":eligible})
        if eligible:
            for name,arm,donor in (("C-sham","C",c),("C-with-B","C",b),("B-with-C","B",c)):
                all_rows.append(trial(name,arm,False,HISTORY,protocol,{"index":index,"tag":donor["committed"][index]}))
        for arm in ("C","B"):all_rows.append(trial("new-"+arm,arm,False,FRESH,protocol))
        write(OUT/"results.json",{"frozen_protocol_utc":protocol["frozen_utc"],"diagnostic_sha256":file_sha(EXE),"completed_utc":stamp(),"runs":all_rows})
    finally:
        write(OUT/"restoration.json",ex.production_warm())
        print("Daily Q8 server restored.",flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--freeze",action="store_true")
    if p.parse_args().freeze:freeze()
    else:run()
