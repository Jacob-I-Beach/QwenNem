from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys
import time
import requests

HERE=Path(__file__).resolve().parent
DATA=HERE/"data"
BASE="http://127.0.0.1:8097"
MODEL="qwen4-local"

def call(messages,on,cap=4096,budget=3072,tools=None):
    payload={"model":MODEL,"messages":messages,"max_tokens":cap,"temperature":0,"seed":20261208,
             "reasoning_effort":"high" if on else "none","chat_template_kwargs":{"enable_thinking":on},
             "stream":True,"stream_options":{"include_usage":True}}
    if on:payload["thinking_budget"]=budget
    if tools:payload.update(tools=tools,tool_choice="auto")
    t=time.perf_counter();first=None;first_generated=None;txt=[];reason_chars=0;usage={};timings={};calls={};finish=None
    session=requests.Session();session.trust_env=False
    with session, session.post(BASE+"/v1/chat/completions",json=payload,stream=True,timeout=(12,3600)) as r:
        if not r.ok:raise RuntimeError(f"{r.status_code}: {r.text[:700]}")
        for line in r.iter_lines(chunk_size=96):
            if not line.startswith(b"data:"):continue
            b=line[5:].strip()
            if b==b"[DONE]":break
            o=json.loads(b)
            if "error" in o:raise RuntimeError(str(o["error"]))
            usage.update(o.get("usage") or {});timings.update(o.get("timings") or {})
            for choice in o.get("choices",[]):
                d=choice.get("delta") or {};v=d.get("content") or "";h=d.get("reasoning_content") or ""
                if (v.strip() or h.strip() or d.get("tool_calls")) and first_generated is None:first_generated=time.perf_counter()-t
                if v.strip() and first is None:first=time.perf_counter()-t
                if v:txt.append(v)
                reason_chars+=len(h)
                for tc in d.get("tool_calls") or []:
                    idx=tc.get("index",0);agg=calls.setdefault(idx,{"id":"","type":"function","function":{"name":"","arguments":""}})
                    if tc.get("id"):agg["id"]=tc["id"]
                    f=tc.get("function") or {}
                    if f.get("name"):agg["function"]["name"]+=f["name"]
                    if f.get("arguments"):agg["function"]["arguments"]+=f["arguments"]
                finish=choice.get("finish_reason") or finish
    return {"answer":"".join(txt),"reasoning_characters":reason_chars,"finish":finish,"tools":list(calls.values()),
            "wall_s":round(time.perf_counter()-t,3),"first_answer_s":round(first,3) if first is not None else None,
            "first_generated_s":round(first_generated,3) if first_generated is not None else None,"usage":usage,"timings":timings}

def main():
    items=json.loads((DATA/"tasks.json").read_text(encoding="utf-8"))
    path=DATA/"local-public.jsonl"
    done={(x["id"],x["thinking"]) for x in (json.loads(s) for s in path.read_text(encoding="utf-8").splitlines())} if path.exists() else set()
    order=sorted(items,key=lambda x:hashlib.sha256(("order1208|"+x["id"]).encode()).hexdigest())
    for i,item in enumerate(order):
        for on in ((False,True) if i%2==0 else (True,False)):
            if (item["id"],on) in done:continue
            print("running",i+1,item["suite"],item.get("title",item["id"][:12]),"thinking",on,flush=True)
            rec=call([{"role":"user","content":item["prompt"]}],on)
            rec.update(id=item["id"],suite=item["suite"],thinking=on,utc=datetime.now(timezone.utc).isoformat())
            with path.open("a",encoding="utf-8") as f:f.write(json.dumps(rec,ensure_ascii=False)+"\n")
            print("done",rec["wall_s"],rec["finish"],rec["usage"].get("completion_tokens"),"reason chars",rec["reasoning_characters"],flush=True)

if __name__=="__main__":main()
