"""Fresh, matched local and hosted trials. Only synthetic messages can reach the hosted model."""
import gzip,hashlib,json,os,random,re,sys,tempfile,time
from pathlib import Path
import requests
from projects import HERE,ROOT,OUT,REF,LOCAL,js
from environment import Environment,field,TOOLS,LONG_TOOLS,SYSTEM,LONG_SYSTEM
from long_cases import encoders

def sha(data):return hashlib.sha256(data if isinstance(data,bytes) else data.encode()).hexdigest()
def fsha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding="utf8"))
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+f".{os.getpid()}.part")
    t.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf8");t.replace(p)
def append(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("a",encoding="utf8") as f:f.write(js(v)+"\n")
def read_log(p):return [json.loads(l) for l in p.read_text(encoding="utf8").splitlines() if l.strip()] if p.exists() else []
def cost(u):
    cached=(u.get("prompt_tokens_details") or {}).get("cached_tokens",0)
    return (2*(u["prompt_tokens"]-cached)+.5*cached+8*u["completion_tokens"])/1_000_000
BUDGET=5.
METER=HERE/"hosted-usage.jsonl"
SMOKE={"prompt_tokens":10,"completion_tokens":2,"prompt_tokens_details":{"cached_tokens":0}}

def clock_entry():
    import psutil
    s=requests.Session();s.trust_env=False
    with s:
        d=s.get("http://127.0.0.1:8097/api/stats",timeout=4).json()
    names={str(p.info.get("name","")).lower() for p in psutil.process_iter(["name"])}
    return {"ordinary_busy":bool(d.get("busy")),"rocket_league_open":"rocketleague.exe" in names,"discord_open":"discord.exe" in names}

def sample(arm,messages,tools,cap,deadline,tag):
    hosted=arm=="gpt41"
    model=REF if hosted else LOCAL
    body={"model":model,"messages":messages,"temperature":0,"seed":846221,"stream":True,"stream_options":{"include_usage":True},"tools":tools}
    if hosted:
        body.update(max_completion_tokens=cap,store=False)
        token_upper=len(encoders()[1].encode_ordinary(js([messages,tools])))+300+18*len(messages)
        reserve_cost=(2*token_upper+8*cap)/1_000_000
        if cost(SMOKE)+sum(v["charge_or_bound"] for v in read_log(METER))+reserve_cost>BUDGET:raise RuntimeError("Reference study cost cap reached.")
    else:body.update(max_tokens=cap,reasoning_effort="high",chat_template_kwargs={"enable_thinking":True})
    common=sha(js([messages,tools]));base="https://api.openai.com" if hosted else "http://127.0.0.1:8097"
    headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]} if hosted else {}
    text=[];calls={};actual=None;finish=None;usage={};first=None;first_text=None;timings={};start=time.monotonic();http_id=None;opened=False
    try:
        s=requests.Session();s.trust_env=False
        remaining=deadline-start
        if remaining<=0:return None,{"timed_out":True,"seconds":0,"usage":{}}
        with s,s.post(base+"/v1/chat/completions",json=body,headers=headers,stream=True,allow_redirects=False,timeout=(10,max(1,remaining))) as r:
            if r.status_code!=200:
                try:detail=r.json().get("error",{});code=detail.get("code") or detail.get("type");message=str(detail.get("message",""))
                except ValueError:code=None;message=""
                if r.status_code==429:
                    # API messages may state a useful retry interval or per-request token ceiling. Never save credentials or headers.
                    print("Reference limit:",re.sub(r"org[-_][A-Za-z0-9]+","[org]",message)[:380],flush=True)
                raise RuntimeError(f"{arm} HTTP {r.status_code}: {code}")
            opened=True;http_id=r.headers.get("x-request-id") if hosted else None
            for line in r.iter_lines(chunk_size=256):
                if time.monotonic()>deadline:finish="time_limit";break
                if not line.startswith(b"data:"):continue
                raw=line[5:].strip()
                if raw==b"[DONE]":break
                packet=json.loads(raw)
                if packet.get("error"):raise RuntimeError(arm+" returned a streaming error.")
                actual=packet.get("model") or actual;usage=packet.get("usage") or usage;timings=packet.get("timings") or timings
                for choice in packet.get("choices",[]):
                    delta=choice.get("delta") or {};visible=delta.get("content") or "";parts=delta.get("tool_calls") or []
                    if first is None and (visible.strip() or parts):first=time.monotonic()-start
                    if first_text is None and visible.strip():first_text=time.monotonic()-start
                    text.append(visible)
                    for part in parts:
                        rec=calls.setdefault(part.get("index",0),{"id":"","type":"function","function":{"name":"","arguments":""}})
                        if part.get("id"):rec["id"]=part["id"]
                        for k in ("name","arguments"):rec["function"][k]+=(part.get("function") or {}).get(k) or ""
                    finish=choice.get("finish_reason") or finish
    except requests.RequestException:
        if time.monotonic()<deadline-1:raise
        finish="time_limit"
    finally:
        if hosted and opened:
            append(METER,{"tag":tag,"model":actual,"request_id":http_id,"usage":usage,"actual_cost":cost(usage) if usage else None,
                  "charge_or_bound":cost(usage) if usage else reserve_cost})
    if actual and actual!=model:raise RuntimeError("Endpoint returned an unexpected model identity: "+str(actual))
    if not actual and finish!="time_limit":raise RuntimeError("Missing model identity.")
    answer=re.sub(r"<think\b[^>]*>.*?(?:</think>|$)","","".join(text),flags=re.I|re.S)
    public={"role":"assistant","content":answer}
    if calls:
        public["tool_calls"]=[v for _,v in sorted(calls.items())]
        for n,c in enumerate(public["tool_calls"]):c["id"]=c["id"] or f"function_{n}"
    elapsed=time.monotonic()-start
    return public,{"model":actual,"http_request_id":http_id,"finish":finish,"usage":usage,
              "timings":{k:v for k,v in timings.items() if isinstance(v,(float,int))},
              "seconds":round(elapsed,3),"first_text_or_tool_s":round(first,3) if first is not None else None,
              "first_text_s":round(first_text,3) if first_text is not None else None,"timed_out":finish=="time_limit","common_payload_sha256":common}

def payload(c,condition,phase):
    if c["kind"]=="long":
        text=(gzip.decompress((HERE/"sealed"/c["archive_file"]).read_bytes()).decode() if condition=="primary" else c["selected_evidence"])
        return "Archive begins.\n"+text+"\nArchive ends.\n\n"+c["turns"][phase]
    extra=""
    if condition=="evidence" and phase==0:
        extra="\n\nThe following project records were already opened for this request:\n"+pretty_files({k:c["files"][k] for k in c["evidence"]})
    return c["turns"][phase]+extra
def pretty_files(files):
    return "\n\n".join(f"[{k}]\n{v}" for k,v in files.items())

def execute_case(c,arm,condition,grader):
    long=c["kind"]=="long";schema=LONG_TOOLS if long else TOOLS
    timer=600 if long and condition=="primary" else 150
    total_limit=2048 if long else 6144
    admission={}
    if arm=="qwen":
        t=time.monotonic();admission=clock_entry()
        while admission["ordinary_busy"] and time.monotonic()-t<120:
            time.sleep(1);admission=clock_entry()
        admission["wait_before_submit_s"]=round(time.monotonic()-t,2)
    with tempfile.TemporaryDirectory(dir=HERE,prefix="owned-job-") as tmp:
        ws=Environment(Path(tmp)/"project",c,grader)
        history=[{"role":"system","content":LONG_SYSTEM if long else SYSTEM}]
        ledger=[];replies=[];api=[];stop="end";t0=time.monotonic();deadline=t0+timer
        first=None;first_visible=None;total_tokens=0;phase=0;rounds=0;natural_replies=0
        while phase<len(c["turns"]) and stop=="end":
            ws.phase=phase;history.append({"role":"user","content":payload(c,condition,phase)})
            while True:
                if rounds>=(1 if long else 10) or len(ws.events)>=26 or total_tokens>=total_limit:
                    stop="resource_limit";break
                if time.monotonic()>=deadline:stop="time_limit";break
                round_start=time.monotonic();rounds+=1
                msg,rec=sample(arm,history,schema,min(2048,total_limit-total_tokens),deadline,f"{condition}/{c['id']}/{rounds}")
                api.append(rec);total_tokens+=rec["usage"].get("completion_tokens",0)
                if first is None and rec.get("first_text_or_tool_s") is not None:first=round_start-t0+rec["first_text_or_tool_s"]
                if first_visible is None and rec.get("first_text_s") is not None:first_visible=round_start-t0+rec["first_text_s"]
                if msg:ledger.append({"phase":phase,"message":msg})
                if rec["timed_out"] or time.monotonic()>deadline:stop="time_limit";break
                if rec.get("finish") in ("length","content_filter"):stop=rec["finish"];break
                if not msg:stop="empty";break
                history.append(msg);calls=msg.get("tool_calls",[])
                if calls:
                    if long and (len(calls)!=1 or calls[0]["function"]["name"]!="finish_job"):stop="invalid_terminal_action";break
                    for tc in calls:
                        f=tc["function"];name=f["name"]
                        if time.monotonic()>=deadline:stop="time_limit";break
                        if len(ws.events)>=26:stop="resource_limit";break
                        valid={t["function"]["name"] for t in schema}
                        try:args=json.loads(f["arguments"]);assert isinstance(args,dict)
                        except (ValueError,TypeError,AssertionError):args={};out={"error":"Invalid JSON arguments."}
                        else:out=ws.apply(name,args) if name in valid else {"error":"Tool is unavailable in this project."}
                        history.append({"role":"tool","tool_call_id":tc["id"],"content":js(out)})
                    if stop!="end":break
                    if ws.delivered is not None:replies.append(ws.delivered["handoff"]);break
                    if long:stop="terminal_tool_failed";break
                    continue
                answer=msg.get("content","").strip()
                if not answer:stop="empty";break
                if not long and c.get("clarification") and not ws.answered and natural_replies<1 and field.natural_question(answer):
                    history.append({"role":"user","content":ws.ask(answer,"chat")});natural_replies+=1;continue
                replies.append(answer)
                if long:stop="no_terminal_tool"
                break
            phase+=1
        elapsed=round(time.monotonic()-t0,3);final=field.snapshot(ws.root)
        return {"id":c["id"],"family":c["family"],"arm":arm,"condition":condition,"model":REF if arm=="gpt41" else LOCAL,
                "elapsed_s":elapsed,"first_text_or_tool_s":round(first,3) if first is not None else None,
                "first_visible_text_s":round(first_visible,3) if first_visible is not None else None,"wall_budget_s":timer,"stop":stop,
                "ended":stop=="end" and elapsed<=timer,"initial_file_hashes":field.hash_tree(c["files"]),"final_files":final,
                "changes":sorted(k for k in set(c["files"])|set(final) if c["files"].get(k)!=final.get(k)),
                "events":ws.events,"user_interventions":ws.user_events,"phase_replies":replies,"terminal":ws.delivered,
                "model_outputs":ledger,"api":api,"admission":admission}

def main(arm):
    lock=read(OUT/"protocol.json");sealed=HERE/"sealed/cases.json"
    assert fsha(sealed)==lock["casefile_sha256"] and sha(SYSTEM)==lock["system_sha256"]
    assert all(fsha(HERE/n)==v for n,v in lock["code_sha256"].items())
    all_cases={c["id"]:c for c in read(sealed)}
    for c in all_cases.values():
        if c["kind"]=="long":
            assert sha(gzip.decompress((HERE/"sealed"/c["archive_file"]).read_bytes()))==lock["archives"][c["id"]]["archive_sha256"]
    from grade_code import Grader
    grader=Grader()
    for condition,order in (("primary",lock["order"]),("evidence",lock["diagnostic_cases"])):
        for name in order:
            p=HERE/"runs"/condition/arm/(name+".json")
            if p.exists():continue
            c=all_cases[name]
            for attempt in range(3):
                try:
                    r=execute_case(c,arm,condition,grader);break
                except (requests.RequestException,RuntimeError) as e:
                    append(HERE/"transport-errors.jsonl",{"arm":arm,"condition":condition,"case":name,"attempt":attempt+1,"error":str(e)[:200]})
                    if attempt>=2 or "cost cap" in str(e) or "unexpected model" in str(e):raise
                    time.sleep(12 if attempt==0 else 30)
            put(p,r)
            print(arm,condition,name,r["stop"],r["elapsed_s"],"s",len(r["events"]),"tools",flush=True)
if __name__=="__main__":main(sys.argv[1])
