"""Apply request-specific format constraints raised by the independent, response-blind reviewer."""
import json
import re
from pathlib import Path
from assistant_runtime import decode
import scoring

def artifact_matches(text,case):
    if text is None:return False
    if case["format"]=="scalar":
        if case.get("target"):text=text.replace("\r\n","\n").replace("\r","\n")
        return scoring.matches(text,case)
    try:value=decode(text)
    except (ValueError,TypeError):return False
    gold=case["answer"]
    if not scoring.value_ok(value,gold):return False
    q=case["question"].casefold()
    if isinstance(gold,dict) and "sources" in gold and ("alphabet" in q or re.search(r"sort.{0,35}sources",q)) and value["sources"]!=gold["sources"]:
        return False
    if re.search(r"exact (?:result|wording|card wording)|exactly as printed|printed spelling|preserving.{0,20}spelling|as (?:printed|written)|full on-air|exact latest logged stage",q):
        def casing(v,g):
            if isinstance(g,dict):return all(casing(v[k],vv) for k,vv in g.items())
            if isinstance(g,str):return v==g
            return True
        if not casing(value,gold):return False
    return True

def corrected(r,c):
    g=dict(r["grade"])
    value=r["changed"].get(c["target"]) if c.get("target") else r["final"]
    ok=artifact_matches(value,c)
    if ok!=g["answer_ok"]:
        if not ok:
            g["pass"]=False
            if not g["failure"]:g["failure"]="requested_format_or_order"
        elif g["scope_ok"] and r["stop"]=="end" and g["failure"]!="verification_missing":
            g["pass"]=True;g["failure"]=None
        g["answer_ok"]=ok
    return g
