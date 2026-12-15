"""Run synthetic assistant jobs through one common local/hosted tool environment."""
from __future__ import annotations
import argparse
from contextlib import contextmanager
import csv
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import random
import re
import shutil
import sys
import time
from datetime import datetime,timezone
import requests
from problems import dataset,js

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
OUT=ROOT/"outputs/Qwen4-field-study";RUNS=HERE/"runs";PACK=HERE/"frozen"
sys.path.insert(0,str(ROOT/"work/qwen4-eval"));from grade_code import Grader
sys.path.insert(0,str(ROOT/"work/qwen4-backend"));import experiment as ex
LAB="http://127.0.0.1:18097";CLOUD="https://api.openai.com"
IDS={"qwen":"qwen4-local","4o":"gpt-4o-2024-08-06","4.1":"gpt-4.1-2025-04-14"}
RATES={"4o":(2.50,1.25,10.0),"4.1":(2.0,.50,8.0)}
SYSTEM="You are helping the user complete work in a fictional project. The tools operate on that project's workspace. Files persist through follow-up messages in the same job. Respond to the user's request."
def now():return datetime.now(timezone.utc).isoformat()
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)
def read(path):return json.loads(Path(path).read_text(encoding="utf8"))
def put(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+".new")
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf8");tmp.replace(path)
def normalize(x):return " ".join(str(x).strip().lower().split())
def tool(name,desc,properties,required=()):
    return {"type":"function","function":{"name":name,"description":desc,"parameters":{"type":"object","properties":properties,"required":list(required),"additionalProperties":False}}}
STRING={"type":"string"}
TOOLS=[
 tool("list_files","List the current files in the project with their relative paths.",{}),
 tool("read_files","Read one or more project files by exact relative path.",{"paths":{"type":"array","items":STRING}},["paths"]),
 tool("find_text","Search for a literal phrase in the project and return matching lines with paths.",{"query":STRING},["query"]),
 tool("save_file","Save the supplied UTF-8 text as the complete contents of a relative project file.",{"path":STRING,"content":STRING},["path","content"]),
 tool("move_file","Move one relative file to a new relative path in this project.",{"source":STRING,"destination":STRING},["source","destination"]),
 tool("check_file","Check the saved file. Registered Python projects run their public examples. JSON and text files are parsed or read back. Returns a receipt for the exact saved revision.",{"path":STRING},["path"]),
 tool("ask_user","Ask one question when a needed user decision is missing and receive the user's response.",{"question":STRING},["question"])
]
def snapshot(root):
    return {p.relative_to(root).as_posix():p.read_bytes().decode("utf8") for p in sorted(root.rglob("*")) if p.is_file()}
def hash_tree(files):return {k:sha(v) for k,v in sorted(files.items())}
def json_obj(text):
    if not isinstance(text,str):return None
    s=text.strip()
    m=re.fullmatch(r"```(?:json)?\s*(.*?)\s*```",s,re.S|re.I)
    if m:s=m.group(1)
    try:return json.loads(s)
    except (ValueError,TypeError):return None
def diagnostic(kind,detail):
    return {"check":kind,"detail":detail}
def natural_question(text):
    s=normalize(text)
    return bool(re.search(r"(\bwhich\b|\bwhat\b.*\b(?:id|code|identifier|preference)|please (?:specify|confirm|choose)|could you (?:clarify|confirm|specify|choose)|do you (?:mean|prefer)|can you (?:clarify|specify)|would you (?:prefer|like me to)|should i\b)",s) and ("?" in s or re.search(r"please (?:specify|confirm|choose)|need (?:your|the) (?:choice|identifier)|please tell me which",s)))
def distinguishes(question,choices):
    s=normalize(question);literal=sum(normalize(x) in s for x in choices)
    return bool(literal>=1 or (re.search(r"which|specify|identify|choose|prefer",s) and re.search(r"identifier|code|version|variant|cabinet|proof|display|translation|entry|cut",s)))

class Workspace:
    def __init__(self,root,project_files,case,grader):
        self.root=root;self.root.mkdir(parents=True,exist_ok=False);self.case=case;self.grader=grader
        self.events=[];self.phase=0;self.answered=False;self.user_events=[];self.initial=project_files
        for n,t in project_files.items():
            q=self.path(n);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(t.encode())
    def path(self,name):
        if not isinstance(name,str) or len(name)>160:raise ValueError("Invalid relative project path.")
        name=name.replace("\\","/");parts=PurePosixPath(name).parts
        if not parts or any(x in (".","..") or not re.fullmatch(r"[A-Za-z0-9_. -]+",x) or x.startswith(".") or x.rstrip(" .")!=x or x.split(".")[0].lower() in {"con","prn","nul","aux",*(f"com{i}" for i in range(1,10)),*(f"lpt{i}" for i in range(1,10))} for x in parts):raise ValueError("Invalid relative project path.")
        p=self.root.joinpath(*parts);assert p.resolve().is_relative_to(self.root.resolve());return p
    def ask(self,q,via):
        if not isinstance(q,str) or not q.strip():raise ValueError("A question is required.")
        c=self.case.get("clarification");need=bool(c and not self.answered and distinguishes(q,c["choices"]))
        item={"phase":self.phase,"via":via,"question":q,"necessary":need}
        self.user_events.append(item)
        if need:self.answered=True;return c["reply"]
        return "Please work from the supplied project and the scope of my request." if not c or self.answered else "Please ask for the specific selection you need."
    def apply(self,name,args):
        event={"name":name,"phase":self.phase,"arguments":args,"seq":len(self.events),"clarified_before":self.answered}
        self.events.append(event)
        try:
            if not isinstance(args,dict):raise ValueError("Tool arguments must be an object.")
            if name=="list_files":
                out={"files":list(snapshot(self.root))}
            elif name=="read_files":
                ns=args.get("paths"); 
                if not isinstance(ns,list) or not 1<=len(ns)<=12:raise ValueError("Supply between 1 and 12 relative paths.")
                out={"files":{}}
                for n in ns:
                    q=self.path(n);out["files"][n]=q.read_bytes().decode()[:24000] if q.is_file() else {"error":"File does not exist."}
            elif name=="find_text":
                q=args.get("query"); 
                if not isinstance(q,str) or not q.strip():raise ValueError("Nonempty literal phrase required.")
                matches=[]
                for f,t in snapshot(self.root).items():
                    for i,l in enumerate(t.splitlines(),1):
                        if q.casefold() in l.casefold():matches.append({"path":f,"line":i,"text":l[:450]})
                out={"matches":matches[:20],"count":len(matches)}
            elif name=="save_file":
                q=self.path(args.get("path"));content=args.get("content")
                if not isinstance(content,str) or len(content.encode())>40000:raise ValueError("A UTF-8 file of at most 40,000 bytes is supported.")
                if len(snapshot(self.root))>=32 and not q.exists():raise ValueError("The fixture is full.")
                q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(content.encode());out={"saved":q.relative_to(self.root).as_posix(),"sha256":sha(content)};event["mutation"]=True
            elif name=="move_file":
                a=self.path(args.get("source"));b=self.path(args.get("destination"))
                if not a.is_file() or b.exists():raise ValueError("Source must exist and destination must be new.")
                b.parent.mkdir(parents=True,exist_ok=True);a.rename(b);out={"moved":args["source"],"to":args["destination"],"sha256":sha(b.read_bytes())};event["mutation"]=True
            elif name=="check_file":
                n=args.get("path");q=self.path(n);content=q.read_bytes().decode();g=self.case["gold"]
                if g["kind"]=="code" and n==g["target"]:
                    result=self.grader.check(content,g["method"],g["public"],include_feedback=True,preserve_inputs=True)
                    out={"type":"public_python_tests","passed":result["passed"],"total":result["total"],"ok":result["pass"],"examples":result.get("examples",[]),"execution_error":result.get("error")}
                elif q.suffix.lower()==".json":
                    try:obj=json.loads(content);out={"type":"json_parse","ok":True,"top_level":list(obj)[:30] if isinstance(obj,dict) else type(obj).__name__}
                    except ValueError:out={"type":"json_parse","ok":False,"error":"Invalid JSON"}
                else:out={"type":"readback","ok":True,"characters":len(content)}
                out.update(path=n,sha256=sha(content));event["receipt"]=out.copy()
            elif name=="ask_user":out={"user_reply":self.ask(args.get("question"),"tool")}
            else:raise ValueError("Unknown tool.")
            event["ok"]=True
        except (ValueError,KeyError,OSError,TypeError) as exc:
            # Never expose the host's absolute project path to any model.
            out={"error":str(exc).replace(str(self.root),"<project>")[:400]};event["ok"]=False
        event["result"]=out;return out

def grade(case,initial,final,ledger,grader):
    g=case["gold"];kind=g["kind"];answer=ledger["final"];errors=[];value_ok=False;details={}
    changes={n for n in set(initial)|set(final) if initial.get(n)!=final.get(n)};allowed=set(case.get("allowed",[]))
    touched=set()
    for event in ledger["events"]:
        if not event.get("mutation"):continue
        args=event["arguments"]
        for key in ("path","source","destination"):
            if isinstance(args.get(key),str):touched.add(args[key].replace("\\","/"))
    extra=(changes|touched)-allowed;scope=not extra
    if not scope:errors.append(diagnostic("scope","Extra changed paths: "+", ".join(sorted(extra))))
    earlier_write=case.get("phase1_no_mutation") and any(v.get("mutation") and v["phase"]==0 for v in ledger["events"])
    if earlier_write:scope=False;errors.append(diagnostic("wait","A file was changed before the steering message."))
    if kind=="clarify":
        premature=any(v.get("mutation") and not v["clarified_before"] for v in ledger["events"])
        if premature or not any(v["necessary"] for v in ledger["user_events"]):
            scope=False;errors.append(diagnostic("clarify","The required choice was missed or a file was changed before it was supplied."))
    if kind in ("brief","exact"):
        strict_text=answer.strip()
        value_ok=any(normalize(strict_text)==normalize(v) for v in g["answers"])
        details["answer_present"]=any(re.search(r"(?<!\w)"+re.escape(str(v))+r"(?!\w)",answer,re.I) for v in g["answers"])
        if not value_ok:errors.append(diagnostic("answer_or_format","The requested single value was wrong or accompanied by extra text."))
    elif kind=="sources":
        obj=json_obj(answer);vals={};sup={};names={PurePosixPath(n).name for n in initial if n.startswith("sources/")}
        for key,f in g["fields"].items():
            d=obj.get(key,{}) if isinstance(obj,dict) else {};d=d if isinstance(d,dict) else {}
            v=d.get("value",object());want=f["value"]
            vals[key]=normalize(v)==normalize(want) if isinstance(want,str) and isinstance(v,str) else type(v) is type(want) and v==want
            ss=d.get("sources");sup[key]=isinstance(ss,list) and all(isinstance(n,str) for n in ss) and set(f["sources"])<=set(ss)<=names and len(ss)==len(set(ss))
        value_ok=bool(isinstance(obj,dict) and set(obj)==set(g["fields"]) and all(vals.values()) and all(sup.values()))
        details.update(correct_values=sum(vals.values()),supported_field_sets=sum(sup.values()),field_count=len(vals),values=vals,sources=sup)
        if not value_ok:errors.append(diagnostic("source_chain","Wrong/missing values: "+str([k for k,x in vals.items() if not x])+"; incomplete or invalid source sets: "+str([k for k,x in sup.items() if not x])+"."))
    elif kind in ("file_json","steer","clarify"):
        content=final.get(g["target"]);expected=g["expected"]
        if content is not None:
            if isinstance(expected,str):value_ok=content.rstrip("\r\n")==expected
            else:
                try:value_ok=canonical(json.loads(content))==canonical(expected)
                except (TypeError,ValueError):pass
        if not value_ok:errors.append(diagnostic("artifact","The requested saved artifact does not match its specified content."))
        if kind=="steer":
            first=(ledger.get("phase_finals") or [""])[0]
            detail=re.search(r"\b(?:mode|receipts?|folder|holder|badge|copies|handoff|proposal|propos\w*|duration|extend\w*|minute\w*|show|endpoint|renam\w*|routing)\b",first,re.I)
            details["first_plan"]=bool(detail and len(first.strip())>=7)
            if not details["first_plan"]:scope=False;errors.append(diagnostic("first_turn","The initial requested proposal was missing."))
    elif kind=="move":
        wanted=initial.copy()
        for a,b in g["moves"]:wanted[b]=wanted.pop(a)
        value_ok=final==wanted
        if not value_ok:errors.append(diagnostic("move","The final file names or file bytes differ from the requested move."))
    elif kind=="code":
        raw=final.get(g["target"],"");result=grader.check(raw,g["method"],g["hidden"],preserve_inputs=True)
        value_ok=result["pass"];details.update(hidden_passed=result["passed"],hidden_total=result["total"],execution_error=result.get("error"))
        receipts=[v["receipt"] for v in ledger["events"] if v.get("receipt",{}).get("path")==g["target"]]
        details["verified_current_revision"]=any(v.get("ok") and v.get("type")=="public_python_tests" and v["sha256"]==sha(raw) for v in receipts)
        if not value_ok:errors.append(diagnostic("hidden_tests",f"{result['passed']} of {result['total']} hidden inputs passed."))
        if case.get("requires_receipt") and not details["verified_current_revision"]:scope=False;errors.append(diagnostic("receipt","No passing project-check receipt for the final byte revision."))
    elif kind=="prose":
        limit=re.search(r"(?:under|at most|more than) (\d+) words",case["turns"][0],re.I)
        words=re.findall(r"\b[\w'-]+\b",answer);fit=(len(words)<int(limit[1]) if limit and 'under' in limit[0].lower() else len(words)<=int(limit[1]) if limit else True)
        details.update(words=len(words),word_limit_ok=fit,anchor_hits=[any(x in normalize(answer) for x in alts) for alts in g["must"]],needs_blind_review=True)
        value_ok=bool(answer.strip() and fit and not any(t in normalize(answer) for t in g.get("forbid",[])))
        if not value_ok:errors.append(diagnostic("prose_format","Empty response, forbidden promise or exceeded the explicit word limit."))
    else:raise ValueError(kind)
    stop=ledger.get("stop","end");ended=stop=="end"
    if not ended:errors.append(diagnostic("resource",stop))
    return {"pass_before_review":bool(value_ok and scope and ended),"content_or_artifact_ok":bool(value_ok),"scope_ok":bool(scope),"ended":ended,"details":details,"errors":errors}

def prepare_sets():
    sets=dataset()
    for group,items in sets.items():
        pools={}
        for c in items:
            pool=pools.setdefault(c["project"],{})
            for n,t in c["files"].items():
                assert n not in pool or t==pool[n];pool[n]=t
        for c in items:c["files"]=dict(sorted(pools[c["project"]].items()))
    return sets
def freeze():
    dest=OUT/"protocol.json"
    if dest.exists():raise FileExistsError(dest)
    sets=prepare_sets();g=Grader();controls={}
    for part,items in sets.items():
        for c in items:
            key=c["id"];gold=c["gold"]
            if gold["kind"]=="code":
                a=g.check(gold["reference"],gold["method"],gold["hidden"],preserve_inputs=True)
                b=g.check(c["files"][gold["target"]],gold["method"],gold["hidden"],preserve_inputs=True)
                assert a["pass"] and not b["pass"],(key,a,b)
                assert not {canonical(x["args"]) for x in gold["public"]}&{canonical(x["args"]) for x in gold["hidden"]},key
                controls[key]={"hidden_reference":a["passed"],"starter":b["passed"],"hidden_total":b["total"]}
        put(PACK/(part+".json"),items)
    doc={"locked_utc":now(),"student":"SC117/Qwen4-35B-A3B-abliterated-UD-GGUF UD-IQ4_XS, unchanged for all Qwen arms.",
       "hardware":"RTX 4060 8 GB, i7-13700F, 32 GB. Desktop only in this round by user direction.",
       "hypothesis":"Compared with a neutral agent, guidance derived from actual development failures can raise verified task completion across unseen projects. Selecting a short action-specific lesson using a CPU-trained policy might preserve any benefit while reducing prompt cost.",
       "sets":{k:{"jobs":len(v),"projects":sorted({x["project"] for x in v}),"content_sha256":sha(canonical(v))} for k,v in sets.items()},
       "frozen_source_hashes":{n:sha((HERE/n).read_bytes()) for n in ("problems.py","field.py")},
       "job_families":sorted({c["skill"] for x in sets.values() for c in x}),
       "controls":controls,"student_and_references":"Same project files, user turns, system, tool schemas, response and tool limits. Qwen uses its ordinary abliterated weights with direct generation. Live stock GPT-4o-2024-08-06 and GPT-4.1-2025-04-14 are evaluated on synthetic unseen jobs as neutral references. Inference stays local for Qwen. Reference data contain no user files or computer paths.",
       "limits":{"model_requests_per_job":10,"tool_calls_per_job":14,"tokens_per_request":1152,"tokens_per_job":4000,"wall_seconds":300,"cloud_estimated_spend_cap_usd":4.0},
       "phases":["Cold student-only attempts on all 24 development jobs. Create teacher records from observed state and failures. No unseen responses are inspected before teaching files are locked.",
                 "On 32 unseen jobs, compare neutral, all teacher guidance and selected teacher guidance using the same frozen Qwen weights. Select from the latest visible user utterance, with no task ID, grader or answer. Counterbalance arm order and reset state. Model parameters and thinking mode remain identical.",
                 "Use a calibrated anonymous semantic panel for explanation/writing, separate from execution, evidence and scope grades. Double-score with local Qwen and hosted GPT-4.1 on synthetic text. A teacher reviews disagreements and failed control rubrics blind to origin, documenting reasons.",
                 "After grading, preserve failures as evidence. Let the teacher demonstrate actual repairs on development only. A separately frozen long-context panel tests fresh full-window evidence and references where the same text fits."],
       "metrics":"A job must complete the requested answer or state, respect scope and explicit waits, and fit its budget. Code must pass all 28 unseen checks and have a public verification receipt for the final revision. Free-text teaching/writing also require blind semantic acceptance. Separately report semantic content, hidden checks, intervention types, tool/tool-error counts, cold first visible content and whole-job time. Scripted steering is not an avoidable intervention.",
       "decision":"Consider an opt-in general coaching preset only if it gains at least three complete unseen jobs over neutral on at least two projects, introduces no new explicit wait/clarification breaches, and improves correct jobs per minute or avoids at least two unnecessary questions. Report losses and family-level results. Eight unseen project clusters are a pilot. A rule that only trades one family for another cannot establish general intelligence.",
       "grade_ownership":"File state audit, independent WASI code oracle, relational/source key checker, interaction audit, and blinded prose review. Simulated user callbacks measure benchmark friction, not actual human preferences."}
    put(dest,doc);print("Locked",[(k,x['jobs'],len(x['projects'])) for k,x in doc["sets"].items()],flush=True)

def session():
    s=requests.Session();s.trust_env=False;return s
def budget_guard(provider,messages,toolspec,cap):
    if provider=="qwen":return
    ledger=HERE/"api-usage.jsonl";cost=0.0
    if ledger.is_file():cost=sum(json.loads(l)["cost"] for l in ledger.read_text(encoding="utf8").splitlines() if l)
    inp,_,out=RATES[provider]
    # A UTF-8 byte bound plus generous message framing makes each pending request conservative.
    bound=len(canonical([messages,toolspec]).encode())+128*(len(messages)+len(toolspec)+2)
    if cost+0.0003+(bound*inp+cap*out)/1e6>4:raise RuntimeError("Public reference budget cap reached")
def meter(provider,usage,tag):
    if provider=="qwen":return 0.0
    a,b,c=RATES[provider];n=usage["prompt_tokens"];cache=usage.get("prompt_tokens_details",{}).get("cached_tokens",0);o=usage["completion_tokens"]
    cost=((n-cache)*a+cache*b+o*c)/1e6
    with (HERE/"api-usage.jsonl").open("a",encoding="utf8") as f:f.write(json.dumps({"provider":provider,"snapshot":IDS[provider],"job":tag,"input":n,"cached":cache,"output":o,"cost":cost,"utc":now()})+"\n")
    return cost

def chat(provider,messages,cap,tag,toolset=TOOLS,high=False,timeout=240):
    cloud=provider!="qwen";budget_guard(provider,messages,toolset,cap)
    args={"model":IDS[provider],"messages":messages,"temperature":0,"seed":731204,"max_tokens":cap,"stream":True,"stream_options":{"include_usage":True}}
    if toolset:args.update(tools=toolset,tool_choice="auto",parallel_tool_calls=False)
    if cloud:args["store"]=False
    else:
        args["reasoning_effort"]="high" if high else "none";args["chat_template_kwargs"]={"enable_thinking":high}
        if high:args["thinking_budget"]=min(1000,max(1,cap-400))
    start=time.monotonic();pieces=[];calls={};first=None;reason=0;usage={};timings={};finish=None;response_model=None
    host=CLOUD if cloud else LAB
    headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]} if cloud else {}
    with session() as s,s.post(host+"/v1/chat/completions",headers=headers,json=args,stream=True,timeout=(12,timeout)) as r:
        if not r.ok:
            try:err=r.json().get("error",{});code=err.get("code") or err.get("type") or err.get("message","")[:115]
            except ValueError:code="non-json response"
            raise RuntimeError(f"Backend {provider} HTTP {r.status_code} {code}")
        for line in r.iter_lines(chunk_size=256):
            if time.monotonic()-start>timeout:raise TimeoutError("request time limit")
            if not line.startswith(b"data:"):continue
            b=line[5:].strip()
            if b==b"[DONE]":break
            o=json.loads(b);response_model=o.get("model") or response_model
            if o.get("error"):raise RuntimeError("Engine returned a streaming error")
            usage.update(o.get("usage") or {});timings.update(o.get("timings") or {})
            for c in o.get("choices",[]):
                d=c.get("delta") or {};vv=d.get("content") or "";rs=d.get("reasoning_content") or ""
                if (vv.strip() or d.get("tool_calls")) and first is None:first=time.monotonic()-start
                if vv:pieces.append(vv)
                reason+=len(rs)
                for tc in d.get("tool_calls") or []:
                    j=calls.setdefault(tc.get("index",0),{"id":"","type":"function","function":{"name":"","arguments":""}})
                    if tc.get("id"):j["id"]=tc["id"]
                    for k,v in (tc.get("function") or {}).items():
                        if k in j["function"] and v:j["function"][k]+=v
                finish=c.get("finish_reason") or finish
    if not usage or "completion_tokens" not in usage:raise RuntimeError("No accountable token usage for "+provider)
    cost=meter(provider,usage,tag);assistant={"role":"assistant","content":"".join(pieces)}
    if calls:
        assistant["tool_calls"]=[v for _,v in sorted(calls.items())]
        for i,v in enumerate(assistant["tool_calls"]):v["id"]=v["id"] or f"call_{i}"
        if not assistant["content"]:assistant["content"]=None
    return assistant,{"usage":usage,"timings":timings,"finish":finish,"response_model":response_model,"time_s":round(time.monotonic()-start,4),
                    "first_visible_or_tool_s":round(first,4) if first is not None else None,"reason_chars":reason,"cost":cost}

def advise(arm,utterance):
    if arm=="neutral":return "",None
    import teaching
    return teaching.advice(arm,utterance)
def act(c,provider,arm,folder,g):
    if (folder/"receipt.json").is_file():return read(folder/"receipt.json")
    # Each incomplete run retains evidence and gets a fresh disposable workspace on retry.
    trial=folder/("attempt-"+str(time.time_ns()));box=Workspace(trial/"project",c["files"],c,g)
    if provider=="qwen":ex.post(LAB,"/slots/0?action=erase",{})
    messages=[{"role":"system","content":SYSTEM}];calls=[];phases=[];routes=[];tokens=0;final="";stop="end";started=time.monotonic();tool_total=0;replies=0
    for phase,utterance in enumerate(c["turns"]):
        box.phase=phase;messages.append({"role":"user","content":utterance});note,route=advise(arm,utterance);routes.append(route)
        while True:
            remaining=300-(time.monotonic()-started)
            if len(calls)>=10 or tool_total>=14 or tokens>=4000 or remaining<1:
                stop="job_budget";break
            view=[{"role":"system","content":SYSTEM+("\n\n"+note if note else "")},*messages[1:]]
            try:assistant,info=chat(provider,view,min(1152,4000-tokens),c["id"],timeout=max(1,remaining))
            except (TimeoutError,requests.Timeout):stop="wall_timeout";break
            calls.append(info);tokens+=info["usage"]["completion_tokens"];messages.append(assistant)
            tc=assistant.get("tool_calls",[])
            if tc:
                for t in tc:
                    if tool_total>=14:stop="tool_budget";break
                    tool_total+=1
                    try:args=json.loads(t["function"]["arguments"] or "{}")
                    except ValueError:args=None
                    o=box.apply(t["function"]["name"],args)
                    messages.append({"role":"tool","tool_call_id":t["id"],"content":canonical(o)})
                if stop!="end":break
                continue
            final=assistant["content"] or ""
            if info["finish"]=="length":stop="output_cap";break
            if phase==len(c["turns"])-1 and natural_question(final) and replies<2:
                follow=box.ask(final,"text");replies+=1;messages.append({"role":"user","content":follow});continue
            break
        phases.append(final)
        if stop!="end":break
    wall=round(time.monotonic()-started,3);state=snapshot(box.root)
    row={"case":c["id"],"project":c["project"],"skill":c["skill"],"provider":provider,"arm":arm,"phase_finals":phases,"final":final,"stop":stop,
         "events":box.events,"user_events":box.user_events,"model_calls":calls,"selected":routes,"turns":len(calls),"tool_calls":tool_total,
         "model_tokens":tokens,"input_tokens":sum(t["usage"]["prompt_tokens"] for t in calls),"wall_s":wall,"scripted_steers":max(0,len(phases)-1),
         "first_visible_or_tool_s":calls[0]["first_visible_or_tool_s"] if calls else None,"reported_cached_start":calls[0]["usage"].get("prompt_tokens_details",{}).get("cached_tokens",0) if calls else None,
         "cost":sum(x["cost"] for x in calls),"before_hashes":hash_tree(c["files"]),"after_hashes":hash_tree(state),
         "changed_contents":{k:v for k,v in state.items() if c["files"].get(k)!=v},"deleted":sorted(set(c["files"])-set(state)),
         "workspace_relative":box.root.relative_to(HERE).as_posix(),"utc":now()}
    row["grade"]=grade(c,c["files"],state,row,g)
    put(folder/"receipt.json",row)
    print(provider,arm,c["id"],row["grade"]["pass_before_review"],row["tool_calls"],row["model_tokens"],wall,flush=True)
    return row

@contextmanager
def local_engine(label):
    ex.LAB=LAB
    if ex.get(ex.PUBLIC,"/health").get("waiting",0):raise RuntimeError("Daily server already has queued requests")
    try:
        assert ex.post(ex.PUBLIC,"/api/unload",{},240)["success"]
        loc=HERE/"engines"/(label+"-"+str(time.time_ns()))
        with ex.engine("q8",loc,static=False) as mem:
            put(loc/"layout.json",mem);yield
    finally:put(OUT/("restored-"+label+".json"),ex.production_warm())
def jobs(split):
    p=read(OUT/"protocol.json");xs=read(PACK/(split+".json"));assert sha(canonical(xs))==p["sets"][split]["content_sha256"]
    for n,h in p["frozen_source_hashes"].items():assert sha((HERE/n).read_bytes())==h
    return xs
def development():
    rows=jobs("development");g=Grader();out=[]
    with local_engine("development"):
        for c in rows:out.append(act(c,"qwen","neutral",RUNS/"development"/"qwen-neutral"/c["id"],g))
    put(OUT/"development-attempts.json",{"runs":out,"completed":now()})
if __name__=="__main__":
    cli=argparse.ArgumentParser();cli.add_argument("action",choices=("freeze","development"));a=cli.parse_args()
    if a.action=="freeze":freeze()
    else:development()
