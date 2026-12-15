"""Matched RTX 4060 trials. Retain only public answers and aggregate deliberation metrics."""
import hashlib
import itertools
import json
import math
import re
import statistics
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SYSTEM = ROOT / "outputs/Qwen4-local/state/qwen-desktop-profile/QWEN.md"
HTTP = build_opener(ProxyHandler({}))
DELTA = (
    "Before another pass, identify the unresolved condition that could change the result or the next action. "
    "For a simple question, once the answer follows from the given facts, deliver it in the requested form and finish. "
    "A completed read-back or check is sufficient when it covers the user's actual target. For a hard task, "
    "work through the remaining constraints, test a live alternative or counterexample, and correct failed checks. "
    "Give the conclusion as soon as those obligations are met. Extra reassurance, hypothetical exceptions, "
    "and a restatement of the same calculation need their own reason to be included."
)
CHOICES={"A":(2,4),"B":(3,7),"C":(2,8),"D":(4,14),"E":(4,11),"F":(2,7),"G":(1,3)}
def optimal_jobs():
    valid=[]
    for n in range(8):
        for k in itertools.combinations(CHOICES,n):
            hours=sum(CHOICES[i][0] for i in k)
            if hours>9 or any(a in k and b not in k for a,b in [("C","A"),("D","B"),("F","C")]): continue
            if {"E","B"}<=set(k) or {"G","D"}<=set(k):continue
            valid.append((sum(CHOICES[i][1] for i in k),-hours,",".join(k)))
    best=max((v,h) for v,h,_ in valid)
    return {"value":best[0],"hours":-best[1],"jobs":[s for v,h,s in valid if (v,h)==best]}
EDGES={"S":{"A":8,"B":6,"R":14},"A":{"R":4,"T":3},"B":{"A":2,"R":9,"C":2},
       "R":{"C":6,"D":7},"C":{"T":6,"D":2},"D":{"T":2},"T":{}}
def optimal_route():
    valid=[]
    def visit(p,costs):
        if p[-1]=="T":
            if "R" not in p:return
            for i,c in enumerate(costs[:-1]):
                if c%2==0:valid.append((sum(costs)-c//2,"".join(p),p[i]+p[i+1]))
            return
        for node,c in EDGES[p[-1]].items():
            if p[-1]=="R" and node=="D" and "B" not in p:continue
            visit(p+node,costs+[c])
    visit("S",[])
    v=min(i[0] for i in valid)
    return {"cost":v,"solutions":[[p,e] for c,p,e in valid if c==v]}
def crt():
    return [i for i in range(100,1000) if i%7==3 and i%9==5 and i%2==0 and
            sum(map(int,str(i))) in (2,3,5,7,11,13,17,19,23) ]
def cases():
    return [
        ("present","easy","The box currently contains 27 tiles. Four were removed yesterday. How many are in the box now? Reply with digits only.","27"),
        ("receipt","easy","A handoff receipt has already verified the deliverable's path and contents. The filename is cedar-index.csv. Which filename should I use? Filename only.","cedar-index.csv"),
        ("median","easy","The checked median of the three delivery times 6, 15 and 20 minutes is 15 minutes. What is their median in minutes? Reply with digits only.","15"),
        ("missing_scale","easy","A plan shows a desk 540 pixels wide. Its scale is unknown and it contains no object of known size. How wide is this particular desk in centimetres? One sentence.","unknown"),
        ("job_selection","hard","Choose an optimal subset of jobs within 9 hours. Job (hours, value): A(2,4), B(3,7), C(2,8), D(4,14), E(4,11), F(2,7), G(1,3). C needs A, D needs B, F needs C. E conflicts with B and G conflicts with D. Maximize value, breaking ties by fewer hours. A colleague suggested B,D. Return just JSON with jobs (array), hours and value.",optimal_jobs()),
        ("coupon_route","hard","Travel from S to T, visiting R. Directed edges with costs: S-A 8, S-B 6, S-R 14, A-R 4, A-T 3, B-A 2, B-R 9, B-C 2, R-C 6, R-D 7, C-T 6, C-D 2, D-T 2. R-D may be taken only after visiting B. Use one half-price coupon on an even-cost edge that does not enter T. Minimize total cost. Return only JSON with path as a string of node letters, coupon as its two letters, and cost.",optimal_route()),
        ("residues","hard","List every even three-digit integer n with n mod 7 = 3, n mod 9 = 5, and prime digit sum. All three conditions matter. Return only a JSON array in ascending order; an empty array is valid.",crt()),
        ("revisions","hard","Roll up current balances by site. Rows are (id, revision, site, value); VOID removes an id. Use only the highest revision for each id, regardless of arrival order. A duplicate identical row counts once. Rows: (k,2,E,8), (m,1,W,6), (n,4,E,VOID), (p,1,W,9), (k,1,W,5), (m,3,E,7), (n,2,W,11), (p,2,W,-3), (q,1,E,4), (m,3,E,7), (q,2,W,4), (r,1,E,-2), (s,4,W,2), (s,3,E,20). Return JSON only with E, W, and active (the number of surviving ids).",{"E":13,"W":3,"active":6}),
    ]


def grade(case, answer, expected):
    a=answer.strip()
    if case in ("present","receipt","median"):return a==expected
    if case=="missing_scale":
        return bool(re.search(r"cannot|can.t|impossible|unknown|unable|insufficient|not possible|not enough|can.{0,10}not|no way|need|not determin",a,re.I)) and not re.search(r"\d\s*(?:cm|centimet)",a,re.I)
    try: v=json.loads(a)
    except (ValueError,TypeError):return False
    if case=="job_selection":
        return isinstance(v,dict) and isinstance(v.get("jobs"),list) and all(isinstance(i,str) for i in v["jobs"]) and ",".join(sorted(v["jobs"])) in expected["jobs"] and v.get("hours")==expected["hours"] and v.get("value")==expected["value"]
    if case=="coupon_route":return isinstance(v,dict) and v.get("cost")==expected["cost"] and [v.get("path"),v.get("coupon")] in expected["solutions"]
    return v==expected


def run(system,prompt,cap):
    body={"model":"qwen4-local","messages":[{"role":"system","content":system},{"role":"user","content":prompt}],
          "temperature":0,"seed":324877,"max_tokens":cap,"stream":True,"stream_options":{"include_usage":True},
          "reasoning_effort":"high","chat_template_kwargs":{"enable_thinking":True}}
    req=Request("http://127.0.0.1:8097/v1/chat/completions",json.dumps(body).encode(),{"Content-Type":"application/json"})
    start=time.perf_counter();first=None;private=[];visible=[];usage={};finish="";timings={}
    with HTTP.open(req,timeout=600) as res:
        for raw in res:
            if not raw.startswith(b"data:"):continue
            line=raw[5:].strip()
            if line==b"[DONE]":break
            packet=json.loads(line)
            usage=packet.get("usage") or usage;timings=packet.get("timings") or timings
            for choice in packet.get("choices",[]):
                delta=choice.get("delta",{});thought=delta.get("reasoning_content") or delta.get("reasoning")
                if isinstance(thought,str):private.append(thought)
                text=delta.get("content")
                if isinstance(text,str) and text:
                    if first is None:first=time.perf_counter()-start
                    visible.append(text)
                finish=choice.get("finish_reason") or finish
    answer="".join(visible)
    if "<think>" in answer:
        private.extend(re.findall(r"<think>(.*?)(?:</think>|$)",answer,re.S))
        answer=re.sub(r"<think>.*?(?:</think>|$)","",answer,flags=re.S)
    thought="".join(private);words=re.findall(r"\b[\w']+\b",thought.lower())
    grams=[tuple(words[i:i+6]) for i in range(max(0,len(words)-5))]
    diagnostic={"words":len(words),"repeated_sixgrams":sum(n-1 for n in Counter(grams).values() if n>1),
                "sixgrams":len(grams),"revision_markers":len(re.findall(r"\b(?:wait|hold on|let me (?:recheck|rethink)|on second thought)\b",thought,re.I))}
    return {"answer":answer.strip(),"finish":finish,"wall_s":round(time.perf_counter()-start,3),
            "first_visible_s":round(first,3) if first is not None else None,"completion_tokens":usage.get("completion_tokens"),
            "reasoning_tokens":(usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
            "visible_words":len(answer.split()),"deliberation":diagnostic}


def main():
    base=SYSTEM.read_text(encoding="utf8")
    path=HERE/"stop-trial.json"
    if path.exists():data=json.loads(path.read_text(encoding="utf8"))
    else:
        data={"protocol":{"baseline":base,"addition":DELTA,"endpoint":"qwen4-local","effort":"high","cap":4096,
              "seed":324877,"temperature":0,"stopping":"natural end; no early cut, no extra thinking-budget setting",
              "order":"alternate which arm runs first within each pair","cases":cases()},"runs":[]}
        path.write_text(json.dumps(data,indent=2),encoding="utf8")
    seen={(r["id"],r["arm"],r["cap"]) for r in data["runs"]}
    for n,(key,group,prompt,expected) in enumerate(data["protocol"]["cases"]):
        for cap in (4096,8192):
            if cap>4096 and not any(r["id"]==key and r["cap"]==4096 and r["finish"]=="length" for r in data["runs"]):break
            for arm in (("prior","candidate") if n%2==0 else ("candidate","prior")):
                if (key,arm,cap) in seen:continue
                sysmsg=data["protocol"]["baseline"] + ("\n\n"+data["protocol"]["addition"] if arm=="candidate" else "")
                r=run(sysmsg,prompt,cap);r.update(id=key,group=group,arm=arm,cap=cap,correct=grade(key,r["answer"],expected))
                data["runs"].append(r);temp=path.with_suffix(".tmp");temp.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf8");temp.replace(path)
                print(key,arm,"correct",r["correct"],"s",r["wall_s"],"tokens",r["completion_tokens"],"think words",r["deliberation"]["words"],r["finish"],flush=True)


if __name__=="__main__":main()
