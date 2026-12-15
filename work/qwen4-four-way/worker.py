"""Run and time normal agent sessions through Qwen Code Desktop's own API."""
import json
import os
from pathlib import Path
import re
import sys
import time
import uuid
import requests
from common import ARMS,HERE,LAB,LIMIT,LIVE,PROFILE,RUNTIME,UPSTREAM,catalog,get,put,read,sha

SMOKE={"id":"calibration","domain":"calibration","prompt":"From test-card.txt read the printed number. If a local verifier is available, call its calculate mode on the printed number times 7. Reply with the product only.","files":{"test-card.txt":"Calibration card. Printed number: 23.\n"},"target":None}

def disk():
    result={}
    for path in sorted(LIVE.rglob("*")):
        if path.is_symlink() or getattr(path.lstat(),"st_file_attributes",0)&0x400:
            raise ValueError("Unexpected linked path in research workspace")
        if path.is_file():
            if path.stat().st_size>200000:raise ValueError("Unexpected large study file")
            result[path.relative_to(LIVE).as_posix()]=path.read_bytes().decode("utf-8-sig",errors="replace")
    return result

def materialize(case):
    expected=(HERE/"lab/clean-desktop-work").resolve()
    if LIVE.resolve()!=expected or not expected.is_relative_to(HERE.resolve()):raise ValueError("Unexpected study path")
    paths=sorted(LIVE.rglob("*"),key=lambda p:len(p.parts),reverse=True)
    for p in paths:
        if not p.resolve().is_relative_to(expected) or p.is_symlink() or getattr(p.lstat(),"st_file_attributes",0)&0x400:
            raise ValueError("Cannot reset non-study path")
    for p in paths:
        if p.is_file():p.unlink()
        elif p.is_dir():p.rmdir()
    for n,b in case["files"].items():
        p=(LIVE/n).resolve()
        if not p.is_relative_to(LIVE.resolve()): raise ValueError("Invalid case filename")
        p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b.encode())
    return disk()

def checker_state(api,on):
    state_file=LAB/"checker-state.json"
    before=get(state_file).get("on") if state_file.exists() else False
    actual=api.request("GET","/workspace/mcp")
    registered=any(s.get("name")=="verifier" for s in actual.get("servers",[]) if isinstance(s,dict))
    if before or registered:
        try:api.request("DELETE","/workspace/mcp/servers/verifier")
        except RuntimeError as e:
            if "HTTP 404" not in str(e):raise
    if on:
        info=api.request("POST","/workspace/mcp/servers",{"name":"verifier","config":{"command":sys.executable,"args":["-I","-B",str(HERE/"checker.py")]}})
        if info.get("toolCount")!=1:raise ValueError("Desktop did not discover the public checker: "+str(info)[:390])
    put(state_file,{"on":on})
    return api.request("GET","/workspace/mcp")

def log_rows(path):
    if not path.is_file():return []
    rows=[]
    for line in read(path).splitlines():
        try:rows.append(json.loads(line))
        except ValueError:pass
    return rows

def actual_chat(sid):
    return next((p for base in (RUNTIME,PROFILE) for p in (base/"projects").glob("*/chats/"+sid+".jsonl")),None)

def visible(parsed):
    msgs=[];events=[]
    for e in parsed:
        parts=e.get("message",{}).get("parts",[])
        if e.get("type")=="assistant":
            body="".join(x.get("text","") for x in parts if not x.get("thought"))
            names=[]
            for x in parts:
                if "functionCall" in x:
                    a=x["functionCall"];args=a.get("args") or {}
                    names.append(a.get("name",""));events.append({"name":a.get("name",""),"args":args,"time":e.get("timestamp")})
            if body and not names:msgs.append(re.sub(r"<think>[\s\S]*?(?:</think>|$)","",body))
    return (msgs[-1] if msgs else ""),events

def attempt(api,case,arm,trial,limit):
    from game_guard import games
    guard=get(LAB/"game-guard.json")
    if guard["game_running"] or time.time()-guard["at"]>8 or games():
        raise RuntimeError("Game-free research environment is not ready")
    high,on=ARMS[arm]
    before=materialize(case)
    api.http.headers.pop("X-Qwen-Client-Id",None)
    sid=str(uuid.uuid4())
    created=api.request("POST","/session",{"cwd":str(LIVE),"sessionId":sid,"sourceType":"web","sourceId":"fourway-lab"},timeout=75)
    if created.get("sessionId")!=sid or created.get("attached"):
        raise RuntimeError("A fresh native session was not created")
    if created.get("clientId"):api.http.headers["X-Qwen-Client-Id"]=created["clientId"]
    mcp=checker_state(api,on)
    local=requests.Session();local.trust_env=False
    cleared=local.post(UPSTREAM+"/slots/0?action=erase",json={},timeout=12)
    cleared.raise_for_status()
    marker="[Study project "+case["id"]+"]"
    prompt=marker+"\n"+case["prompt"]
    start=time.time();clock=time.monotonic();deadline=clock+limit
    put(LAB/"active.json",{"case":case["id"],"trial":trial,"high":high,"checker":on,"marker":marker,"until":start+limit})
    pending_seen=[]; finish=None; path=None; status=None; last_status=0
    try:
        admitted=api.request("POST",f"/session/{sid}/prompt",{"prompt":[{"type":"text","text":prompt}]},timeout=min(limit,35))
        while time.monotonic()<deadline:
            if path is None:path=actual_chat(sid)
            if path:
                rs=log_rows(path)
                terminals=[e for e in rs if e.get("subtype")=="turn_result"]
                if terminals:
                    finish=terminals[-1].get("systemPayload",{});break
            if time.monotonic()-last_status>2:
                status=api.request("GET",f"/session/{sid}/status",timeout=4);last_status=time.monotonic()
                if status.get("pendingInteractions"):
                    for p in status["pendingInteractions"]:
                        if p not in pending_seen:pending_seen.append(p)
            time.sleep(min(.20,max(0,deadline-time.monotonic())))
        frozen_at=time.time()
        after=disk()
        if finish is None:
            api.request("POST",f"/session/{sid}/cancel",{},timeout=8)
        path=path or actual_chat(sid)
        for _ in range(30):
            parsed=log_rows(path) if path else []
            stops=[e.get("systemPayload",{}) for e in parsed if e.get("subtype")=="turn_result"]
            if stops:break
            time.sleep(.15);path=path or actual_chat(sid)
        text,tools=visible(parsed)
        terminal=stops[-1] if stops else {}
        endwall=(terminal.get("endedAt",0)/1000) if terminal else 0
        done=bool(terminal.get("stopReason")=="end_turn" and start<=endwall<=start+limit)
        elapsed=round(endwall-start,3) if done else round(min(limit,max(0,frozen_at-start)),3)
        if games():raise RuntimeError("Rocket League opened during the clean study")
        result={"trial":trial,"case":case["id"],"domain":case["domain"],"arm":arm,"sid":sid,"high":high,"checker":on,
                "limit_s":limit,"start":start,"end_wall":endwall,"frozen_at":frozen_at,"elapsed_s":elapsed,
                "terminal":{k:v for k,v in terminal.items() if k in ("state","stopReason","cancelReason","endedAt","startedAt")},
                "end_turn_in_time":done,"native_api_session":True,"initial_files":before,"cutoff_files":after,
                "changed":sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k)),
                "answer":text,"actions":tools,"pending":pending_seen,"checker_registered":on,"game_absent_at_boundaries":True,
                "receipt_session":path.name if path else None,"admitted":bool(admitted.get("promptId"))}
        # All regular tool and model activity is billed inside the prompt's clock.
        for _ in range(20):
            raw_wire=log_rows(LAB/"wire.jsonl")
            call_ids={x["call_id"] for x in raw_wire if x.get("trial")==trial and x.get("event")=="request" and x["start"]>=start}
            wires=[x for x in raw_wire if x.get("trial")==trial and x.get("event") in ("request","end") and x["call_id"] in call_ids]
            if sum(x["event"]=="request" for x in wires)==sum(x["event"]=="end" for x in wires):break
            time.sleep(.10)
        result["wire"]=wires
        result["checks"]=[x for x in log_rows(LAB/"checks.jsonl") if x.get("trial")==trial and x["time"]>=start]
        return result
    finally:
        put(LAB/"active.json",{"until":0})
        try:api.request("DELETE",f"/session/{sid}",timeout=10)
        except Exception:pass
        api.http.headers.pop("X-Qwen-Client-Id",None)

def handle(api,instruction):
    op=instruction["op"]
    if op=="info":return {"caps":api.request("GET","/capabilities"),"mcp":api.request("GET","/workspace/mcp")}
    if op=="smoke":
        arm=instruction["arm"];label=instruction["trial"]
        case=dict(SMOKE)
        if not ARMS[arm][1]:case["prompt"]="Read the number in test-card.txt, multiply it by seven and reply with the number only."
        r=attempt(api,case,arm,label,65)
        put(LAB/"smoke"/(label+".json"),r)
        return {"label":label,"end":r["terminal"],"answer":r["answer"][:160],"actions":[e["name"] for e in r["actions"]],
                "wire_calls":sum(w["event"]=="request" for w in r["wire"]),"checks":len(r["checks"]),"pending":r["pending"]}
    if op=="run":
        import importlib,study_design
        importlib.reload(study_design)
        from study_design import validate,verify_run
        plan=validate(); by_id=catalog()
        for index,item in enumerate(plan["order"]):
            trial=item["trial"];path=HERE/"runs"/(trial+".json")
            if path.exists():
                verify_run(get(path),item);continue
            print("Starting",index+1,len(plan["order"]),trial,flush=True)
            r=attempt(api,by_id[item["case"]],item["arm"],trial,LIMIT)
            try:verify_run(r,item)
            except Exception:
                put(HERE/"invalid"/(trial+"-"+r["sid"]+".json"),r)
                raise
            put(path,r)
            print("Finished",trial,r["terminal"].get("stopReason"),r["elapsed_s"],"seconds",flush=True)
        return {"completed":len(plan["order"])}
    raise ValueError("Unknown study command")
