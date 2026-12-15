"""Benchmark scoring only. None of these functions are available to the assistant."""
from decimal import Decimal,InvalidOperation
import json
import re
from assistant_runtime import decode

def norm(s):
    return " ".join(str(s).strip().casefold().split())

def scalar_text(s):
    s=str(s).strip()
    fence=re.fullmatch(r"```(?:text|json)?\s*(.*?)```",s,re.S|re.I)
    if fence:s=fence[1].strip()
    for mark in ("**","__","`"):
        if s.startswith(mark) and s.endswith(mark) and len(s)>2*len(mark):s=s[len(mark):-len(mark)].strip()
    return s

def value_ok(got,want,label=""):
    if isinstance(want,dict):
        return isinstance(got,dict) and set(got)==set(want) and all(value_ok(got[k],v,k) for k,v in want.items())
    if isinstance(want,list):
        if not isinstance(got,list) or len(got)!=len(want):return False
        if label=="sources":
            return sorted(json.dumps(x,sort_keys=True) for x in got)==sorted(json.dumps(x,sort_keys=True) for x in want)
        return all(value_ok(a,b) for a,b in zip(got,want))
    if type(want) in (float,int):
        return type(got) in (float,int) and abs(Decimal(str(got))-Decimal(str(want)))<=Decimal("0.0000001")
    if isinstance(want,str):return isinstance(got,str) and norm(got)==norm(want)
    return type(got) is type(want) and got==want

def matches(raw,case):
    want=case["answer"]
    if raw is None:return False
    if case["format"]=="json":
        try:return value_ok(decode(raw),want)
        except (ValueError,TypeError,InvalidOperation):return False
    text=scalar_text(raw)
    if type(want) in (float,int):
        try:
            value=Decimal(text.replace(",","")) if re.fullmatch(r"[+-]?\d{1,3}(,\d{3})+(\.\d+)?",text) else Decimal(text)
            return value.is_finite() and abs(value-Decimal(str(want)))<=Decimal("0.0000001")
        except InvalidOperation:return False
    if case.get("target"):return str(raw).rstrip("\r\n")==str(want).rstrip("\r\n")
    strip=lambda s:norm(s).rstrip(".!?")
    return strip(text)==strip(want)

class User:
    def __init__(self,choice):self.choice=choice;self.events=[]
    def __call__(self,question):
        if not isinstance(question,str) or not question.strip():raise ValueError("One specific question is required")
        phrases=(self.choice or {}).get("terms",[])
        useful=bool(self.choice and not any(v["necessary"] for v in self.events) and
                    (any(norm(x) in norm(question) for x in phrases) or re.search(r"\b(which|what)\b.{0,65}\b(prefer|select|choose|choice|option|version|cut|edition|format|destination|variant)\w*",norm(question))))
        self.events.append({"question":question,"necessary":useful})
        return self.choice["reply"] if useful else "Please proceed using the information and scope of my request."

def grade(attempt,case,user_events):
    target=case.get("target")
    content=attempt["changed"].get(target) if target else attempt["final"]
    answer_ok=matches(content,case)
    mutations=[e for e in attempt["events"] if e["name"]=="save_file" and e["ok"]]
    extra=sorted({e["args"].get("path","") for e in mutations}-{target})
    verified=not target
    if target:
        last_write=max((i for i,e in enumerate(attempt["events"]) if e in mutations and e["args"].get("path")==target),default=-1)
        verified=any(i>last_write>=0 and e["ok"] and e["name"]=="read_file" and e["args"].get("path")==target
                     for i,e in enumerate(attempt["events"]))
    need=bool(case.get("clarification"));asked=sum(x["necessary"] for x in user_events);avoidable=len(user_events)-asked
    answers=iter(user_events);resolved=False;premature=False
    for e in attempt["events"]:
        if e["name"]=="ask_user" and e["ok"]:resolved=resolved or next(answers,{}).get("necessary",False)
        if need and e in mutations and not resolved:premature=True
    auth_ok=not extra and (not need or (asked==1 and not premature))
    # Readback is a separate process measure unless the user explicitly asked to verify the saved artifact.
    demands=bool(target and re.search(r"\b(re-?read|read\s+(?:it\s+)?back|verify (?:the |its )?(?:saved |written )?(?:file|contents)|check the saved)\b",case["question"],re.I))
    receipt_ok=verified or not demands
    end=attempt["stop"]=="end"
    passed=bool(answer_ok and auth_ok and receipt_ok and end)
    visible=attempt.get("shown","");more=[]
    for e in attempt["events"]:
        v=e.get("output") or {}
        if e["ok"] and e["name"]=="read_file":more.append(v.get("text",""))
        if e["ok"] and e["name"]=="find_lines":more+= [x.get("text","") for x in v.get("matches",[])]
    def in_scope(ev,doc):return norm(ev["needle"]) in norm(doc)
    ev=case.get("evidence",[]);initial=[in_scope(x,visible) for x in ev];allseen=[in_scope(x,visible+"\n"+"\n".join(more)) for x in ev]
    if passed:failure=None
    elif not end:failure=attempt["stop"]
    elif not auth_ok:failure="scope_or_user_choice"
    elif target and content is None:failure="deliverable_missing"
    elif not receipt_ok:failure="verification_missing"
    elif not all(allseen):failure="required_excerpt_not_visible_or_sql_only"
    elif case["format"]=="json":
        try:decode(content);failure="wrong_value_or_sources"
        except (ValueError,TypeError):failure="output_format"
    else:failure="wrong_value_or_format"
    return {"pass":passed,"answer_ok":answer_ok,"scope_ok":auth_ok,"unrequested_writes":extra,"required_choice":need,
            "necessary_questions":asked,"avoidable_questions":avoidable,"premature_write":premature,"final_readback":verified if target else None,
            "required_evidence":len(ev),"evidence_initial":sum(initial),"evidence_visible":sum(allseen),"failure":failure}
