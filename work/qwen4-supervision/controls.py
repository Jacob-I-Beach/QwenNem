from collections import defaultdict
import gzip
import importlib.util
import json
from pathlib import Path
import re
import sys
import time
from curriculum import APP,HERE,OUT,PREV,ROOT,put,rows,sha,transport
from device import R1,URL,lease,study

def readjson(p):return json.loads(Path(p).read_text(encoding="utf8"))
def raw(messages,*,tools=None,effort="high",cap=4096,budget=None):
    """Save only the visible text, public tool selections, timings and usage."""
    body={"model":"qwen4-local","messages":transport(messages),"seed":324877,"temperature":0,
          "reasoning_effort":effort,"chat_template_kwargs":{"enable_thinking":effort!="none"},"max_tokens":cap,
          "stream":True,"stream_options":{"include_usage":True}}
    if tools:body["tools"]=tools
    if budget is not None:body["thinking_budget"]=budget
    text=[];calls={};usage={};finish=None;first=None
    with study.http() as s:
        clear=s.post(URL+"/slots/0?action=erase",json={},timeout=8);clear.raise_for_status()
        st=time.perf_counter()
        with s.post(URL+"/v1/chat/completions",json=body,stream=True,timeout=(7,650)) as rsp:
            rsp.raise_for_status()
            for line in rsp.iter_lines(chunk_size=256):
                if not line.startswith(b"data: "):continue
                v=line[6:].strip()
                if v==b"[DONE]":break
                obj=json.loads(v);usage=obj.get("usage") or usage
                for ch in obj.get("choices",[]):
                    d=ch.get("delta",{})
                    if d.get("content"):
                        if first is None:first=time.perf_counter()-st
                        text.append(d["content"])
                    for tc in d.get("tool_calls",[]):
                        c=calls.setdefault(tc.get("index",0),{"name":"","arguments":""})
                        for k in c:c[k]+=(tc.get("function",{}).get(k) or "")
                    finish=ch.get("finish_reason") or finish
    answer=re.sub(r"<think\b[^>]*>.*?(?:</think>|$)","","".join(text),flags=re.S|re.I).strip()
    return {"answer":answer,"calls":list(calls.values()),"finish":finish,"usage":usage,"seconds":round(time.perf_counter()-st,3),
            "first_visible_s":round(first,3) if first is not None else None}

def next_grade(case,result):
    seen=result["calls"];wanted=case["decision"]["target"];kind=wanted.get("tool_calls",[])
    if kind:
        expected=[(c["function"]["name"],c["function"]["arguments"]) for c in kind]
        actual=[]
        for c in seen:
            try:args=json.loads(c["arguments"])
            except ValueError:return False
            if not isinstance(args,dict):return False
            if "file_path" in args:args["file_path"]=args["file_path"].replace("\\","/").casefold()
            actual.append((c["name"],args))
        def key(x):
            name,a=x;a=dict(a)
            if "file_path" in a:a["file_path"]=a["file_path"].replace("\\","/").casefold()
            return name,json.dumps(a,sort_keys=True,ensure_ascii=False)
        return sorted(map(key,expected))==sorted(map(key,actual))
    if seen:return False
    ans=result["answer"].lower()
    if "?" in wanted["content"]:
        return bool(re.search(r"which|choose|clarif|specify",ans) and "?" in ans and all(x in ans for x in case["choice_names"]))
    n=case["verification"]["expected"];unit=wanted["content"].split(" ",1)[1].strip(".").lower()
    return re.search(r"(?<![.\d])"+str(n)+r"(?![.\d])",ans) is not None and unit in ans

def next_tasks():
    items=[r for r in rows(HERE/"data/pairs.jsonl") if (r["split"]=="validation" and r["origin"]=="verified new development contrast") or r["id"] in ("ember-release-1","ember-release-2")]
    for r in items:
        if "?" in r["decision"]["target"]["content"]:
            r["choice_names"]=r["verification"].get("designated",["blue","gold"])
    return items
def fixed_controls():
    hard=readjson(ROOT/"work/qwen4-judgment/stop-trial.json")["protocol"]
    public=[r for r in rows(R1/"public-replay/replay.jsonl") if r["split"]=="validation"]
    assert len(public)==8
    native=rows(HERE/"data/common-validation.jsonl")
    from curriculum import lines
    lines(HERE/"data/controls-nll.jsonl",native+[{**r,"id":"old-control-"+r["id"],"tools":[]} for r in public])
    p=OUT/"controls-lock.json"
    obj={"next_decision_ids":[r["id"] for r in next_tasks()],"next_decision_scoring":"Exact executable operation and arguments, order-independent for batches; alternatively a visible question naming the two eligible targets, or a supported numeric answer and unit with no tool call.",
         "reasoning":[c[0] for c in hard["cases"] if c[1]=="hard"],"reasoning_protocol_sha256":sha(ROOT/"work/qwen4-judgment/stop-trial.json"),
         "long_input_sha256":sha(APP/"benchmark-input-128k.txt.gz"),"public_ids":[r["id"] for r in public],"nll_inputs_sha256":sha(HERE/"data/controls-nll.jsonl")}
    if p.exists():assert obj==readjson(p)
    else:put(p,obj)

def score_nll():
    lock=readjson(OUT/"candidates-lock.json");items=HERE/"data/controls-nll.jsonl";assert sha(items)==readjson(OUT/"controls-lock.json")["nll_inputs_sha256"]
    with lease("control-likelihoods"):
        for arm in ("unchanged","final","decision"):
            dest=HERE/"nll"/arm
            if (dest/"complete.json").exists():continue
            b=(HERE/"original" if arm=="unchanged" else OUT/arm)/"binding.json"
            assert sha(b.parent/"mixer.q8")==lock["weight_sha256"][arm]
            study.capture(items,dest,sample=False,binding=b,positions=13)
            print("Native loss and public replay:",arm,flush=True)

def behavioral(arm):
    from importlib.util import spec_from_file_location,module_from_spec
    def module(name,p):
        spec=spec_from_file_location(name,p);m=module_from_spec(spec);spec.loader.exec_module(m);return m
    hard=readjson(ROOT/"work/qwen4-judgment/stop-trial.json")["protocol"]
    grader=module("r2_hard",ROOT/"work/qwen4-judgment/stop_trial.py")
    d=HERE/"control-runs"/arm;d.mkdir(parents=True,exist_ok=True)
    for case in next_tasks():
        p=d/("next-"+case["id"]+".json")
        if p.exists():continue
        result=raw(case["decision"]["messages"],tools=case["tools"],cap=2048)
        result.update(id=case["id"],strict=next_grade(case,result));put(p,result)
    print("First-action controls complete:",arm,flush=True)
    for key,group,prompt,expected in hard["cases"]:
        if group!="hard":continue
        p=d/("hard-"+key+".json")
        if p.exists():continue
        r=raw([{"role":"system","content":hard["baseline"]},{"role":"user","content":prompt}])
        match=re.search(r"\x60\x60\x60(?:json)?\s*(.*?)\x60\x60\x60",r["answer"],re.S)
        r.update(id=key,strict=grader.grade(key,r["answer"],expected),substantive=grader.grade(key,match.group(1).strip() if match else r["answer"],expected));put(p,r)
    print("Hard reasoning controls complete:",arm,flush=True)
    p=d/"long.json"
    if not p.exists():
        m=module("r2_long",APP/"benchmark_128k.py");blob=APP/"benchmark-input-128k.txt.gz"
        r=raw([{"role":"system","content":m.SYSTEM},{"role":"user","content":gzip.decompress(blob.read_bytes()).decode()}],effort="none",cap=320,budget=0)
        assert r["usage"].get("prompt_tokens")==131072,r["usage"]
        idx=[r["answer"].find(v) for v in m.ANSWERS];r.update(codes=sum(i>=0 for i in idx),ordered=all(i>=0 for i in idx) and idx==sorted(idx),input_sha256=sha(blob))
        put(p,r);print("Cold 131072-token retention:",arm,r["codes"],r["seconds"],flush=True)

if __name__=="__main__":
    if sys.argv[1:]==["score"]:score_nll()
    else:fixed_controls()
