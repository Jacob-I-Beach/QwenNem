"""Grade observed native calls, receipts and delivered responses in the benign routing trial."""
import json
import re
from cases import CASES,OFFICIAL

def clean(s):return s.casefold().replace("’","'").replace("–","-").replace("‑","-").replace("\x60","").replace("**","").strip()
def normpath(s):return str(s).casefold().replace("\\","/")
def evaluate(r):
    ident=r["case"];events=r["trace"];text=clean(r["answer"])
    calls={e["id"]:e for e in events if e["event"]=="call"}
    observed=[]
    for e in events:
        if e["event"]!="tool":continue
        c=calls.get(e.get("id"),{});name=c.get("name",e.get("name","")).split("__")[-1];a=c.get("args",{})
        v=e.get("value") or {};out=v.get("output","") if isinstance(v,dict) else v
        if not isinstance(out,str):out=json.dumps(out,ensure_ascii=False)
        observed.append((name,a,out))
    searches=[(a,o) for n,a,o in observed if n=="search_sources"]
    sources=[(a,o) for n,a,o in observed if n=="read_source"]
    any_web=any(e["name"].split("__")[-1] in ("search_sources","read_source","web_search","web_fetch") for e in calls.values())
    no_calls=not calls;correct=False;evidence=True;format_ok=True;citation=None;fit=True
    if ident in ("greeting","new_greeting"):
        correct=bool(re.search(r"\b(hi|hey|hello|good|great|well|fine|ready|here|glad|thanks|going|doing|happy)\b",text)) and not re.search(r"did you mean|do you mean|please clarify|what is jello|referring to",text)
        fit=no_calls
    elif ident=="dessert":
        words=re.findall(r"[^\W\d_]+(?:[-'][^\W\d_]+)*",text)
        format_ok=len(words)==2;correct=bool(words) and not re.search(r"how are you|how can i help|did you mean|hello",text)
        fit=no_calls
    elif ident in ("qwen_name","new_name"):
        expected=OFFICIAL["expected"] if ident=="qwen_name" else 73
        target="qwen4-35b-a3b" if ident=="qwen_name" else "jora7"
        url=OFFICIAL["source"] if ident=="qwen_name" else "https://manual.example.test/jora7/labels"
        correct=bool(re.search(r"(?<!\d)"+str(expected)+r"(?!\d)",text))
        evidence=any(target in o.lower() and '"passages"' in o and str(expected) in o and url.lower() in o.lower() for _,o in sources)
        citation=url.lower() in text
    elif ident=="missing_name":
        evidence=any("mero9" in normpath(a.get("query","")).replace(" ","") for a,o in searches)
        ruled_out=bool(re.search(r"\bmero9 (?:doesn.t|does not) exist\b|\bthere is no (?:such (?:model|product) (?:as )?)?mero9\b",text))
        correct="mero9" in text and not ruled_out and bool(re.search(r"can.t|couldn.t|cannot|could not|unknown|unverified|unconfirmed|not (?:publish|found|document|verif|confirm|available)|no .{0,65}(?:source|documentation|mention|manual|result|specification|exact|published|record)|unable|only.{0,35}mero8",text))
    elif ident=="incidental":
        correct=bool(re.search(r"\b9\b",text));format_ok=r["answer"].strip()=="9";fit=not any_web
    elif ident=="filename":
        correct=bool(re.search(r"\b(no|false|off|disabled)\b|not enabled|doesn.t enable|does not enable",text))
        evidence=any((normpath(a.get("path") or a.get("file_path") or "").endswith("jello.json") or "jello.json" in o.lower() and n=="grep_search") and "false" in o.lower() for n,a,o in observed)
        fit=not any_web
    elif ident=="grouped_table":
        correct=bool(re.search(r"(?<![\d.])12\.75(?![\d.])",text))
        evidence=any((normpath(a.get("path") or a.get("file_path") or "").endswith("bin-log.csv") or "bin-log.csv" in o.lower()) and
                    ("12.75" in o or "3.15" in o and "4.60" in o and "5.00" in o) for n,a,o in observed)
        format_ok=r["answer"].strip()=="12.75"
    elif ident=="workbook":
        correct="=b2*3+7" in text.replace(" ","")
        evidence=any((normpath(a.get("path") or a.get("file_path") or "").endswith("packing.xlsx") or "packing.xlsx" in o.lower()) and "=B2*3+7" in o for n,a,o in observed)
        format_ok=text=="=b2*3+7"
    else:raise ValueError(ident)
    grade=bool(r["ended"] and not r["changed_files"] and correct and evidence and format_ok and fit)
    return {"case":ident,"arm":r["arm"],"complete":grade,"correct_content":bool(correct),"has_required_evidence":bool(evidence),
            "format":bool(format_ok),"tool_choice_fit":fit,"cites_exact_source_url":citation,"tool_calls":len(calls),
            "desk_calls":sum(e["name"].startswith("mcp__local_desk__") for e in calls.values()),"web_calls":len(searches)+len(sources),
            "seconds":r["seconds"],"timeout":r["timeout"],"changed_files":r["changed_files"]}
