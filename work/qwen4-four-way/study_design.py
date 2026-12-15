from pathlib import Path
import random
import time
from common import ARMS,HERE,LAB,LIMIT,NATIVE,ROOT,catalog,get,put,sha

def inputs():
    root_files=["common.py","gateway.py","checker.py","controller.py","worker.py","protocol.md","study_design.py","prepare.py","launch.ps1","native-entry.cjs","game_guard.py"]
    sources=[HERE/n for n in root_files]
    sources.extend(p for p in (HERE/"exam").rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return {p.relative_to(HERE).as_posix():sha(p) for p in sorted(sources)}

def freeze():
    dst=HERE/"lock.json"
    if dst.exists():raise FileExistsError(dst)
    cases=catalog();assert len(cases)==12
    seed=91823041;rng=random.Random(seed)
    periods=[[] for _ in range(4)]
    treatments=["D0","H0","D1","H1"]
    for domain in ("math","code","research"):
        ids=sorted(k for k,v in cases.items() if v["domain"]==domain);assert len(ids)==4
        rng.shuffle(ids)
        for index,k in enumerate(ids):
            seq=[treatments[(s+index)%4] for s in (0,1,3,2)]
            for i,a in enumerate(seq):periods[i].append((k,a))
    order=[]
    for i,period in enumerate(periods):
        rng.shuffle(period)
        if order and period[0][0]==order[-1]["case"]:period[0],period[1]=period[1],period[0]
        for k,a in period:
            order.append({"trial":f"t{len(order)+1:02d}","period":i+1,"case":k,"arm":a})
    for k in cases:assert {i["arm"] for i in order if i["case"]==k}==set(ARMS)
    for i in range(1,5):
        for d in ("math","code","research"):assert {r["arm"] for r in order if r["period"]==i and cases[r["case"]]["domain"]==d}==set(ARMS)
    put(dst,{"frozen_utc_epoch":time.time(),"order_seed":seed,"limit_s":LIMIT,"order":order,"inputs":inputs(),
             "native_exe_hash":sha(NATIVE/"qwen-code-desktop.exe"),"official_entry_hash":sha(NATIVE/"runtime/qwen-code/lib/cli-entry.js"),
             "model":"SC117 Qwen4-35B-A3B abliterated UD-IQ4_XS","charged_usd":0})
    return get(dst)

def validate():
    plan=get(HERE/"lock.json")
    current=inputs()
    if plan["inputs"]!=current:
        permitted=dict(plan["inputs"])
        for receipt in sorted((HERE/"amendments").glob("*/receipt.json")):
            for name,entry in get(receipt)["files"].items():
                if name not in ("worker.py","study_design.py") or sha(receipt.parent/name)!=entry["original"] or permitted[name]!=entry["original"]:
                    raise RuntimeError("Amendment does not refer to its recorded predecessor")
                permitted[name]=entry["amended"]
        if permitted!=current:raise RuntimeError("Frozen study inputs changed outside the recorded amendment")
    if sha(NATIVE/"qwen-code-desktop.exe")!=plan["native_exe_hash"]:raise RuntimeError("Native binary changed")
    return plan

def verify_run(r,item):
    assert (r["trial"],r["case"],r["arm"])==(item["trial"],item["case"],item["arm"])
    high,on=ARMS[r["arm"]]
    assert r["native_api_session"] and r["sid"] and r["admitted"] and r["limit_s"]==LIMIT
    assert r["checker_registered"]==on and r["elapsed_s"]<=LIMIT+.01
    assert r["game_absent_at_boundaries"]
    import json
    samples=[json.loads(line) for line in (LAB/"game-samples.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    covered=[x for x in samples if r["start"]-3<=x["at"]<=r["frozen_at"]]
    if not covered or any(x["game_running"] for x in covered):raise RuntimeError("Game-free trial coverage failed")
    times=[r["start"],*[x["at"] for x in covered if x["at"]>=r["start"]],r["frozen_at"]]
    if max((b-a for a,b in zip(times,times[1:])),default=0)>8:raise RuntimeError("Game monitor coverage gap")
    work=[w for w in r["wire"] if w["event"]=="request"]
    if not work:raise RuntimeError("No upstream model request on the scored native path")
    ordinary=0
    for index,w in enumerate(work):
        assert w["model"]=="qwen4-local" and w["enabled"]==high and w["effort"]==("high" if high else "none")
        assert w["budget"]==(768 if high else 0) and w["max_tokens"]==2048
        if w["tool_names"]==["respond_in_schema"] and ordinary>0:
            continue  # The app's nested structured-output callers have no project action in their menu.
        if not {"read_file","write_file"}<=set(w["tool_names"]):raise RuntimeError("Unrecognized native model-caller tool menu")
        ordinary+=1
        actual=any("verifier" in n.lower() and "check" in n.lower() for n in w["tool_names"])
        if actual!=on:raise RuntimeError("Advertised checker does not match the treatment")
    assert ordinary
    if not high:assert not any(w.get("reasoning_characters",0)>0 for w in r["wire"])
    if not on:assert not r["checks"]
    if not r["terminal"] and r["elapsed_s"]<LIMIT-.2:raise RuntimeError("No native terminal record")
    transport=[w for w in r["wire"] if w.get("error") and w.get("error")!="study_deadline"]
    if transport and r["elapsed_s"]<LIMIT-1:raise RuntimeError("Native model transport interrupted before deadline")

if __name__=="__main__":
    print("Frozen",len(freeze()["order"]),"paired desktop trials.")
