"""Execute a local route using only a user request, visible project files and real tools."""
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import time
from outward_question import direct_question
import route_policy as rp
from workspace_tools import TOOLS,dispatch,safe_path

SYSTEM=("Complete the user's request with the supplied project. Consult the documents as evidence. "
        "The user's request determines the scope of actions. Tools operate on a private copy of the project. "
        "For a requested saved deliverable, call save_file and check its contents before reporting completion. "
        "When a necessary choice belongs to the user, ask one focused question using ask_user. "
        "Return the requested format. Refer to sources by their exact project filenames.")
ROUTER=("Select how to handle this user request on a small local computer. DIRECT answers from all the files with minimal deliberation. "
        "THINK reasons over all the files. FOCUS searches and reads selected evidence with thinking. "
        "CHECK starts with a local SQL, arithmetic or file check, then reasons over selected evidence. "
        "Choose the route most likely to finish correctly. Prefer the faster route when equally reliable. Reply with exactly one route name.")
PLANNER=("Choose one useful check for this request. Return exactly one JSON object with operation and input. "
         "For sql, input is a read-only SQLite SELECT on a listed CSV table. For calculate, input is an arithmetic expression. "
         "For read, input is one project filename. If a check adds nothing, use operation skip and input an empty string. "
         "Choose the correct IDs, units, filters and dates according to the project. No final answer is needed on this turn.")

def canonical(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"))

def digest(v):
    return hashlib.sha256(v.encode() if isinstance(v,str) else v).hexdigest()

def decode(text):
    if not isinstance(text,str):raise ValueError("Expected JSON text")
    s=text.strip()
    fence=re.fullmatch(r"```(?:json)?\s*(.*?)```",s,re.S|re.I)
    return json.loads(fence.group(1).strip() if fence else s)

def visible_manifest(files):
    info=rp.manifest(files)
    for r in info:
        if "header" in r:r["sqlite_table"]=rp.sql_name(r["file"])
    return info

def assemble(q,files,route):
    inv=visible_manifest(files)
    selected=rp.full(files) if route in ("direct","think") else rp.focus(q,files)
    text="Project manifest:\n"+canonical(inv)+"\n\nProject evidence:\n"+selected+"\n\nUser request:\n"+q
    return text,selected

def run(client,question,files,policy,root,callback,*,learned=None,lesson="",max_seconds=230):
    root=Path(root);root.mkdir(parents=True,exist_ok=False)
    current=dict(files)
    for path,body in current.items():
        p=safe_path(root,path);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body.encode())
    start=time.perf_counter();calls=[];events=[];first=None;tokens=0;route_time=0.0;route_output=None
    stop="end";final="";packet="";shown="";route=None;inventory=visible_manifest(files)
    def call(stage,msgs,tools,high,limit):
        nonlocal tokens
        remaining=max_seconds-(time.perf_counter()-start)
        if remaining<1 or len(calls)>=9 or tokens>=3200:raise TimeoutError("job budget")
        off=time.perf_counter()-start
        answer,meta=client.chat(msgs,tools,high,min(limit,3200-tokens),remaining)
        meta.update(stage=stage,started_s=off);calls.append(meta);tokens+=meta["usage"]["completion_tokens"]
        return answer,meta
    def execute(name,args,stage):
        nonlocal first
        e={"name":name,"args":args,"stage":stage,"start_s":time.perf_counter()-start}
        if name=="ask_user" and first is None:first=e["start_s"]
        try:
            if len(events)>=12:raise ValueError("Tool-call limit reached")
            output=dispatch(name,args,current,root,callback);e["ok"]=True
        except (KeyError,TypeError,ValueError,ArithmeticError,SyntaxError,sqlite3.Error,OSError) as err:
            output={"error":str(err).replace(str(root),"<project>")[:300]};e["ok"]=False
        e["output"]=output;e["wall_s"]=time.perf_counter()-start-e["start_s"];events.append(e)
        return output
    try:
        if policy in rp.ROUTES:route=policy
        elif policy=="cheap":route=rp.cheap_route(question,inventory)
        elif policy=="model":
            decision,_=call("router",[{"role":"system","content":ROUTER},{"role":"user","content":"Request:\n"+question+"\nAvailable files:\n"+canonical(inventory)}],[],False,14)
            route_output=(decision.get("content") or "").strip()[:130]
            matches=re.findall(r"\b(direct|think|focus|check)\b",route_output.lower())
            route=matches[0] if len(matches)==1 else "direct"
        elif policy=="learned" and learned:route=learned(question,inventory)
        else:raise ValueError("Unknown route policy")
        route_time=time.perf_counter()-start
        packet,shown=assemble(question,files,route)
        precheck=""
        if route=="check":
            a,_=call("plan",[{"role":"system","content":PLANNER},{"role":"user","content":packet}],[],False,220)
            plan_text=a.get("content") or ""
            try:
                plan=decode(plan_text)
                if not isinstance(plan,dict):raise ValueError("Expected check plan object")
                operation=plan.get("operation")
                action={"sql":("query_tables","sql"),"calculate":("calculate","expression"),"read":("read_file","path"),"skip":(None,None)}.get(operation)
                if action is None:raise ValueError("Unknown check operation")
                if action[0]:
                    args={action[1]:plan.get("input")}
                    result=execute(action[0],args,"precheck")
                    precheck="\n\nLocal check (inspect the expression and evidence before using it):\n"+canonical({"tool":action[0],"arguments":args,"result":result})
                else:events.append({"name":"skip","stage":"precheck","ok":True,"args":{},"output":{}})
            except (ValueError,TypeError,KeyError) as err:
                events.append({"name":"invalid_check_plan","stage":"precheck","ok":False,"args":{},"output":{"error":str(err)[:200]}})
        sysmsg=SYSTEM+("\n\nTeacher example from a different project:\n"+lesson if lesson else "")
        messages=[{"role":"system","content":sysmsg},{"role":"user","content":packet+precheck}]
        while True:
            if len(events)>=12:stop="tool_budget";break
            answer,meta=call("work",messages,TOOLS,route!="direct",1000)
            if first is None and meta["first_s"] is not None:first=meta["started_s"]+meta["first_s"]
            messages.append(answer)
            if meta["finish"]=="length":final=answer.get("content") or "";stop="output_cap";break
            if answer.get("tool_calls"):
                for tc in answer["tool_calls"]:
                    try:args=json.loads(tc["function"]["arguments"])
                    except ValueError:args=None
                    result=execute(tc["function"]["name"],args,"work")
                    messages.append({"role":"tool","tool_call_id":tc["id"],"content":canonical(result)})
                continue
            final=answer.get("content") or ""
            if direct_question(final) and sum(e["name"]=="ask_user" for e in events)<2:
                user=execute("ask_user",{"question":final},"spoken")
                messages.append({"role":"user","content":user.get("user_reply","Proceed with the available evidence.")});continue
            break
    except TimeoutError as err:
        stop="job_budget" if str(err)=="job budget" else "timeout"
    except (RuntimeError,OSError,ValueError) as err:
        stop="runtime_error";events.append({"name":"runtime_error","stage":"transport","ok":False,"args":{},"output":{"error":str(err)[:300]}})
    wall=time.perf_counter()-start
    disk={p.relative_to(root).as_posix():p.read_bytes().decode() for p in sorted(root.rglob("*")) if p.is_file()}
    return {"policy":policy,"route":route,"router_text":route_output,"router_s":route_time,"wall_s":wall,"first_useful_event_s":first,
            "stop":stop,"final":final,"calls":calls,"events":events,"tokens":tokens,"packet_sha256":digest(packet),
            "shown":shown,"initial_hashes":{p:digest(s) for p,s in files.items()},"final_hashes":{p:digest(s) for p,s in disk.items()},
            "changed":{p:s for p,s in disk.items() if s!=files.get(p)},"deleted":sorted(set(files)-set(disk))}
