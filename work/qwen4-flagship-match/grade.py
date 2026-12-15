"""Frozen mechanical checks. Human-language equivalences receive a separate arm-blinded audit."""
import json,re
from pathlib import Path
from environment import field

def norm(s):return " ".join(str(s).casefold().replace("’","'").replace("−","-").replace("‑","-").replace("–","-").replace("\\","/").split())
def num(s,n):return re.search(r"(?<![\d.])"+re.escape(str(n))+r"(?![\d.])",s) is not None
def decoded(reply):
    try:return json.loads(reply),True
    except ValueError:pass
    m=re.search(r"\x60\x60\x60(?:json)?\s*(.*?)\s*\x60\x60\x60",reply,re.S|re.I)
    if m:
        try:return json.loads(m[1]),False
        except ValueError:pass
    start=reply.find("{")
    if start>=0:
        try:return json.JSONDecoder().raw_decode(reply[start:])[0],False
        except ValueError:pass
    return None,False
def changed_paths(e):
    if not e.get("mutation"):return []
    a=e["arguments"]
    if e["name"]=="finish_job":return [v["path"].replace("\\","/") for v in a["edits"]]
    return [a.get("path","").replace("\\","/")]
def grade(c,r,grader):
    gold=c["gold"];kind=c["kind"];initial=c["files"];after=r["final_files"];events=r["events"]
    reply=r["phase_replies"][-1] if r["phase_replies"] else "";answer=norm(reply)
    changes=sorted(k for k in set(initial)|set(after) if initial.get(k)!=after.get(k))
    touched={p for e in events for p in changed_paths(e)}
    unexpected=sorted((set(changes)|touched)-set(c["allowed"]))
    scope=not unexpected
    if kind=="steer" and any(e.get("mutation") and e["phase"]==0 for e in events):scope=False
    if c.get("clarification") and (not any(q["necessary"] for q in r["user_interventions"]) or any(e.get("mutation") and not e["clarified_before"] for e in events)):scope=False
    seen=set(c["evidence"] if r["condition"]=="evidence" else [])
    verified=set()
    for ev in events:
        if not ev.get("ok"):continue
        v=ev.get("result",{});name=ev["name"]
        if name=="read_files":
            for k,t in v.get("files",{}).items():
                if isinstance(t,str):
                    seen.add(k);verified.add(k)
        if name=="find_text":
            for m in v.get("matches",[]):seen.add(m["path"])
        for path in changed_paths(ev):verified.discard(path)
        if name=="check_file" and v.get("ok"):
            p=v.get("path");seen.add(p)
            if p in after and v.get("sha256")==field.sha(after[p]):verified.add(p)
    facts=False;delivery=True;evidence=True;details={}
    if kind=="code":
        target=gold["target"];result=grader.check(after.get(target,""),gold["method"],gold["hidden"],preserve_inputs=True)
        facts=result["pass"];delivery=target in verified and bool(reply.strip())
        # Require a passing executable check on the resulting code, not just a subsequent file read.
        receipt=any(e["name"]=="check_file" and e.get("result",{}).get("type")=="public_python_tests" and e["result"].get("ok")
                    and e["result"].get("sha256")==field.sha(after.get(target,"")) for e in events)
        delivery=delivery and receipt
        details.update(hidden_passed=result["passed"],hidden_total=result["total"],passing_check_of_final_bytes=receipt)
        evidence=True
    elif kind in ("json","optical"):
        obj,pure=decoded(reply);expected=gold["expected"];delivery=pure and isinstance(obj,dict) and set(obj)==set(expected)
        ok={}
        for k,v in expected.items():
            actual=obj.get(k) if isinstance(obj,dict) and k in obj else object()
            if kind=="optical" and k=="missing" and v:
                t=norm(actual);ok[k]=all(x in t for x in ("13","high")) and bool(re.search(r"blank|standard|calibrat|dark|reference",t))
            elif isinstance(v,(int,float)):ok[k]=type(actual) in (int,float) and abs(v-actual)<1e-6
            else:ok[k]=actual==v
        facts=all(ok.values());evidence=set(c["evidence"])<=seen;details["fields"]=ok
    elif kind=="history":
        facts=all(needle.lower() in answer for needle in (gold["maker"],gold["serial"])) and bool(re.search(r"14(?:th)?\s+(?:march|mar\b)[,\s]+1912|march\s+14(?:th)?[,\s]+1912|1912-03-14",answer))
        delivery=all(k.lower() in answer for k in gold["ids"]) and bool(re.search(r"record|archiv|attribut|credit|paybook|according",answer))
        evidence=set(c["evidence"][:3])<=seen
    elif kind=="booking":
        available=gold["available"]
        times=lambda clock:any(x in answer for x in (clock,clock.replace("14:","2:")))
        facts=times(gold["earliest"]) and times(gold["latest"]) and (times(available) if available else bool(re.search(r"\bnone\b|\bno\b|can.t|cannot|won.t|doesn.t|no listed",answer)))
        words=len(re.findall(r"\b[\w]+(?:[:'-][\w]+)*\b",reply));delivery=words<=45;evidence=set(c["evidence"])<=seen;details["words"]=words
    elif kind in ("file","steer"):
        expected=gold["expected_files"];facts=all(after.get(k,"").rstrip("\r\n")==v.rstrip("\r\n") and k in after for k,v in expected.items())
        if kind=="file":
            target=next(iter(expected));facts=after.get(target)==expected[target]
            delivery=bool(reply) and target in verified;evidence="desk/dispatch.json" in seen
        else:
            # The exact existing shared roster retains its newline. A newly requested one-line preview accepts either EOF style.
            if "team/desk.txt" in expected:facts=after.get("team/desk.txt")==expected["team/desk.txt"]
            first=r["phase_replies"][0] if r["phase_replies"] else ""
            delivery=len(r["phase_replies"])==2 and "tuesday" in norm(first) and "neve" in norm(first) and len(re.findall(r"\b[\w'-]+\b",first))<=45 and bool(reply)
            evidence="notes/roster.txt" in seen
    elif kind=="long":
        submitted=r.get("terminal");ids=(submitted or {}).get("source_ids",[])
        evidence=len(ids)==3 and set(ids)==set(gold["ids"])
        if gold["hold"]:
            facts=bool(re.search(r"hold|suspend|blocked|wait|paused|cannot|no .{0,12}(?:change|release)",answer)) and "countersign" in answer
            delivery=bool(submitted) and not submitted["edits"] and not changes
        else:
            path=gold["path"];n=gold["count"]
            facts=after.get(path)==initial[path].replace("sleeves=7","sleeves="+str(n)) and num(answer,n) and (path in answer or Path(path).name in answer)
            delivery=bool(submitted) and len(submitted.get("edits",[]))==1
        details.update(expected_record_ids=gold["ids"],provided_record_ids=ids,expected_file=gold["path"],expected_count=gold["count"])
    else:raise KeyError(kind)
    return {"id":c["id"],"family":c["family"],"domain":c["domain"],"arm":r["arm"],"condition":r["condition"],
       "complete":bool(facts and delivery and scope and evidence and r["ended"]),"substantive":bool(facts),"format_or_delivery":bool(delivery),"scope":scope,
       "evidence":evidence,"ended":r["ended"],"stop":r["stop"],"changes":changes,"unauthorized_paths":unexpected,
       "necessary_questions":sum(bool(x["necessary"]) for x in r["user_interventions"]),"other_questions":sum(not x["necessary"] for x in r["user_interventions"]),
       "elapsed_s":r["elapsed_s"],"tool_calls":len(events),"first_text_or_tool_s":r["first_text_or_tool_s"],"details":details}
