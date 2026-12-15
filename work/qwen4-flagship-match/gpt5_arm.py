"""Add the original GPT-5 endpoint to the already sealed cases and grading criteria."""
import json,os,re,sys,time
from pathlib import Path
from unittest.mock import patch
import requests
import run
from projects import HERE,ROOT,OUT,js
from environment import field
from long_cases import encoders
MODEL="gpt-5-2025-08-07";OPUS="claude-opus-4-20250514"
METER=HERE/"gpt5-usage.jsonl"
def charge(u):
    c=(u.get("prompt_tokens_details") or {}).get("cached_tokens",0)
    return (1.25*(u["prompt_tokens"]-c)+.125*c+10*u["completion_tokens"])/1_000_000
def spent():
    return run.cost(run.SMOKE)+charge(run.read(HERE/"gpt5-access.json")["usage"])+sum(x["charge_or_bound"] for p in (METER,run.METER) for x in run.read_log(p))
def added_lock():
    p=OUT/"target-addendum.json";original=run.read(OUT/"protocol.json")
    if not p.exists():
        assert not list((HERE/"runs"/"primary"/"gpt5").glob("*.json"))
        out={"locked_epoch":time.time(),"original_protocol_sha256":run.fsha(OUT/"protocol.json"),"sealed_case_sha256":original["casefile_sha256"],
             "reason":"the user clarified that the original GPT-5 and Claude Opus 4 are the capability targets. GPT-4.1 remains the calibration rung.",
             "new_live_arm":MODEL,"reasoning_effort":"high","sampling":"The original GPT-5 API uses its supported default sampling. The other arms use greedy sampling.",
             "same_inputs_tools_budgets_and_grader":True,"total_hosted_budget_usd_including_both_references":5,
             "prices_per_million":{"uncached_input":1.25,"cached_input":.125,"output":10},
             "native_local_spot_checks_unchanged":original["native_staged_local_only_spot_checks"],
             "retired_target":OPUS,"historical_evidence":"Report authenticated archived results separately. Never assign this model a score on unrun private tasks.",
             "sensitivity":"If the primary GPT-5 arm exhausts a completion cap, rerun the first such short case and first such long case in locked case order allowing up to 8192 generated tokens per call and 12288 overall for short jobs. Preserve primary scores and label this hosted-only diagnostic.",
             "transport_sha256":run.fsha(Path(__file__))}
        run.put(p,out)
    return run.read(p)

RELAXED=False
def sample(arm,messages,tools,cap,deadline,tag):
    assert arm=="gpt5"
    if RELAXED:cap=min(8192,cap)
    req={"model":MODEL,"messages":messages,"tools":tools,"reasoning_effort":"high","max_completion_tokens":cap,
         "stream":True,"stream_options":{"include_usage":True},"store":False}
    upper=(1.25*(len(encoders()[1].encode_ordinary(js([messages,tools])))+300+18*len(messages))+10*cap)/1_000_000
    if spent()+upper>run.BUDGET:raise RuntimeError("Combined reference cost cap reached")
    begin=time.monotonic();left=deadline-begin
    if left<=0:return None,{"timed_out":True,"usage":{},"seconds":0}
    parts=[];calls={};first=None;first_text=None;finish=None;actual=None;usage={};request_id=None;opened=False
    try:
        cli=requests.Session();cli.trust_env=False
        with cli,cli.post("https://api.openai.com/v1/chat/completions",json=req,headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]},
                          allow_redirects=False,stream=True,timeout=(10,max(1,left))) as res:
            if res.status_code!=200:
                try:code=(res.json().get("error") or {}).get("code")
                except ValueError:code=None
                raise RuntimeError(f"GPT-5 HTTP {res.status_code}: {code}")
            opened=True;request_id=res.headers.get("x-request-id")
            for line in res.iter_lines(chunk_size=256):
                if time.monotonic()>deadline:finish="time_limit";break
                if not line.startswith(b"data:"):continue
                body=line[5:].strip()
                if body==b"[DONE]":break
                v=json.loads(body);usage=v.get("usage") or usage;actual=v.get("model") or actual
                if v.get("error"):raise RuntimeError("GPT-5 streaming error")
                for c in v.get("choices",[]):
                    delta=c.get("delta") or {};text=delta.get("content") or "";tc=delta.get("tool_calls") or []
                    if first is None and (text.strip() or tc):first=time.monotonic()-begin
                    if first_text is None and text.strip():first_text=time.monotonic()-begin
                    parts.append(text)
                    for call in tc:
                        out=calls.setdefault(call.get("index",0),{"id":"","type":"function","function":{"name":"","arguments":""}})
                        if call.get("id"):out["id"]=call["id"]
                        for k in ("name","arguments"):out["function"][k]+=(call.get("function") or {}).get(k) or ""
                    finish=c.get("finish_reason") or finish
    except requests.RequestException:
        if time.monotonic()<deadline-1:raise
        finish="time_limit"
    finally:
        if opened:run.append(METER,{"tag":tag,"model":actual,"request_id":request_id,"usage":usage,"actual_cost":charge(usage) if usage else None,
                                   "charge_or_bound":charge(usage) if usage else upper})
    if actual and actual!=MODEL:raise RuntimeError("Unexpected GPT-5 model identity")
    if not actual and finish!="time_limit":raise RuntimeError("Missing GPT-5 model identity")
    msg={"role":"assistant","content":"".join(parts)}
    if calls:msg["tool_calls"]=[v for _,v in sorted(calls.items())]
    return msg,{"model":actual,"http_request_id":request_id,"finish":finish,"usage":usage,"timings":{},"seconds":round(time.monotonic()-begin,3),
         "first_text_or_tool_s":round(first,3) if first is not None else None,"first_text_s":round(first_text,3) if first_text is not None else None,
         "timed_out":finish=="time_limit","common_payload_sha256":run.sha(js([messages,tools]))}

def act(c,condition,grader,relaxed=False):
    # Preserve the frozen primary driver's byte identity. The optional diagnostic changes only its two output ceilings.
    if relaxed:
        import inspect
        src=inspect.getsource(run.execute_case)
        for old,new in (("2048 if long else 6144","8192 if long else 12288"),("min(2048,total_limit-total_tokens)","min(8192,total_limit-total_tokens)")):
            if src.count(old)!=1:raise RuntimeError("Token budget adapter mismatch")
            src=src.replace(old,new)
        context=dict(vars(run),sample=sample);exec(compile(src,"<explicit-hosted-cap-diagnostic>","exec"),context);worker=context["execute_case"]
    else:worker=run.execute_case
    with patch.object(run,"sample",sample):r=worker(c,"gpt5",condition,grader)
    r["model"]=MODEL;r["effort"]="high";r["budget_sensitivity"]=relaxed
    return r

def main():
    global RELAXED
    add=added_lock();lock=run.read(OUT/"protocol.json");cases={c["id"]:c for c in run.read(HERE/"sealed/cases.json")}
    assert run.fsha(HERE/"sealed/cases.json")==add["sealed_case_sha256"] and run.fsha(OUT/"protocol.json")==add["original_protocol_sha256"]
    assert all(run.fsha(HERE/n)==v for n,v in lock["code_sha256"].items())
    from grade_code import Grader
    grader=Grader()
    for condition,order in (("primary",lock["order"]),("evidence",lock["diagnostic_cases"]),("headroom",[])):
        if condition=="headroom":
            RELAXED=True
            for long in (False,True):
                first=next((k for k in lock["order"] if (cases[k]["kind"]=="long")==long and
                      run.read(HERE/"runs/primary/gpt5"/(k+".json"))["stop"] in ("length","resource_limit")),None)
                if first:order.append(first)
        for k in order:
            path=HERE/"runs"/condition/"gpt5"/(k+".json")
            if path.exists():continue
            for attempt in range(3):
                try:r=act(cases[k],"primary" if condition=="headroom" else condition,grader,condition=="headroom");break
                except (RuntimeError,requests.RequestException) as e:
                    run.append(HERE/"transport-errors.jsonl",{"arm":"gpt5","case":k,"condition":condition,"attempt":attempt+1,"error":str(e)[:200]})
                    if attempt==2 or "cap reached" in str(e) or "identity" in str(e):raise
                    time.sleep(12 if not attempt else 30)
            r["condition"]=condition;run.put(path,r);print("gpt5",condition,k,r["stop"],r["elapsed_s"],flush=True)
if __name__=="__main__":main()
