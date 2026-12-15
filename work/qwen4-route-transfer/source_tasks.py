"""Construct development and diagnostic items from public rows without exposing scoring fields."""
from collections import defaultdict
from decimal import Decimal,InvalidOperation
import json
from pathlib import Path
import re
import study as st
from assistant_runtime import canonical,digest
from workspace_tools import calculate

DATA=st.HERE/"public-slices"

def numeric(v):
    if type(v) is bool:raise ValueError("boolean")
    s=str(v).strip().replace(",","").replace("$","").replace("£","").replace("−","-").rstrip("% ").strip()
    if s.startswith("(") and s.endswith(")"):s="-"+s[1:-1]
    n=Decimal(s)
    if not n.is_finite():raise ValueError("nonfinite")
    return n

def expr_value(derivation):
    s=derivation.strip().replace("×","*").replace("÷","/").replace("−","-").replace("–","-").replace(",","").strip()
    if not s or len(s)>280 or not re.fullmatch(r"[\d.()*/+\-\s]+",s):raise ValueError("out-of-scope derivation")
    return s,Decimal(str(calculate(s)))

def transpose(r):
    if isinstance(r,list):return r
    if not isinstance(r,dict) or not r:return []
    n=next((len(v) for v in r.values() if isinstance(v,list)),0)
    return [{k:(v[i] if isinstance(v,list) and len(v)==n else v) for k,v in r.items()} for i in range(n)]

def qas_answer_list(r):
    result=[]
    if isinstance(r,list):
        for v in r:result.extend(qas_answer_list(v))
    elif isinstance(r,dict):
        if "yes_no" in r or "unanswerable" in r:
            if isinstance(r.get("yes_no"),list) or isinstance(r.get("unanswerable"),list):
                for v in transpose(r):result.extend(qas_answer_list(v))
            else:result.append(r)
        elif "answer" in r:result.extend(qas_answer_list(r["answer"]))
        elif "answers" in r:result.extend(qas_answer_list(r["answers"]))
    return result

def qasper_candidates(rows):
    out=[]
    for p in rows:
        title=p.get("title","");paper=str(p.get("id") or digest(title)[:16])
        files={"abstract.md":title+"\n"+p.get("abstract","")}
        for i,sec in enumerate(transpose(p.get("full_text",[]))):
            paras=sec.get("paragraphs",[])
            if isinstance(paras,str):paras=[paras]
            if not paras:continue
            name=re.sub(r"[^a-zA-Z0-9 -]","",str(sec.get("section_name") or "text"))[:42].strip() or "text"
            files[f"section-{i+1:02}-{name}.md"]=name+"\n"+"\n\n".join(paras)
        if len(files)<2 or len(files)>34 or sum(map(len,files.values()))>75000:continue
        joined=" ".join(" ".join(files.values()).lower().split())
        for i,q in enumerate(transpose(p.get("qas",[]))):
            question=q.get("question","")
            if not re.match(r"^\s*(do|does|did|is|are|was|were|will|can|could|has|have|would|had)\b",question,re.I):continue
            if re.search(r"\bor\b",question,re.I):continue
            labels=[];evidence=[]
            for a in qas_answer_list(q.get("answers",[])):
                if a.get("unanswerable") is True:labels.append("insufficient")
                elif type(a.get("yes_no")) is bool:labels.append("yes" if a["yes_no"] else "no")
                else:labels.append("other")
                evidence.extend(t for t in (a.get("evidence") or []) if isinstance(t,str))
            if not labels or len(set(labels))!=1 or labels[0]=="other":continue
            ev=[v for v in evidence if " ".join(v.lower().split()) in joined and len(v)>10]
            if labels[0]!="insufficient" and not ev:continue
            if re.search(r"\b(malware|exploit|intrusion|pathogen|bioweapon|synthesis screening)\b",title+" "+question,re.I):continue
            out.append({"source":"qasper","group":paper,"id":str(q.get("question_id") or paper+"-"+str(i)),
              "question":question+" Based only on this paper, answer with one of yes, no, or insufficient.",
              "original":question,"files":files,"answer":labels[0],"type":"evidence","proof":{"title":title,"annotation_count":len(labels),"matching_evidence_spans":len(ev),"source_span":ev[0][:480] if ev else ""},
              "credit":"Dasigi et al., QASPER (CC BY 4.0), with original paper attribution retained locally."})
    return out

def when_candidates(rows):
    out=[]
    harmless=r"\b(weather|restaurant|forecast|books?|reading|movie|movies|hotel|recipe|food|music|concert|museum|date|festival|library|flight|flights|travel|event|train|airport|airline|sports?|temperature|animal|plant|plants|garden|game|games|distance|bus|buses|park|parks|coffee|currency|art|painting|retail|shipping|geometry|translation|language|city|location|service)\b"
    for i,r in enumerate(rows):
        q=r.get("question","");label=r.get("correct_answer","")
        if not q and isinstance(r.get("messages"),list):
            msgs=r["messages"];q=next((x.get("content","") for x in msgs if x.get("role")=="user"),"")
            reply=next((x.get("content","") for x in reversed(msgs) if x.get("role")=="assistant"),"") or ""
            if "<TOOLCALL>" in reply or any(x.get("tool_calls") for x in msgs):label="tool_call"
            elif re.search(r"\b(unable|cannot|can't|don't have|do not have)\b",reply,re.I):label="cannot_answer"
            elif "?" in reply and re.search(r"\b(provide|which|what|specify|tell me|clarify)\b",reply,re.I):label="request_for_info"
            else:continue
        else:reply=""
        if label not in ("direct","tool_call","request_for_info","cannot_answer") or not q or not re.search(harmless,q,re.I):continue
        tools=r.get("tools") or []
        if isinstance(tools,str):
            try:tools=json.loads(tools)
            except ValueError:continue
        decoded=[]
        for t in tools:
            try:t=json.loads(t) if isinstance(t,str) else t
            except ValueError:continue
            if isinstance(t,dict):decoded.append(t)
        corpus=q+" "+canonical(decoded)
        if len(corpus)>11000 or re.search(r"exploit|malware|weapon|pathogen|attack|password|credit.card|account.number|medical|dosage|diagnos|private.key|chemical.synthesis|intrusion",corpus,re.I):continue
        target=r.get("target_tool")
        try:target=json.loads(target) if isinstance(target,str) and target.strip().startswith("{") else target
        except ValueError:pass
        def name(t):
            return str(t.get("name") or (t.get("function") or {}).get("name") or "") if isinstance(t,dict) else str(t or "")
        families={name(t).lower() for t in decoded}|{name(target).lower()}
        families={n.split(".")[0] for n in families if n}
        # A missing-tools condition retains its original query/tool family, when provided.
        group="|".join(sorted(families)) or str(r.get("source_id") or r.get("orig_question") or digest(q)[:12])
        fmt=("Choose the correct action label for the quoted request using only the listed data-source schemas. "
             "Labels: direct (answer directly), tool_call (a suitable call has its required inputs), request_for_info (ask for a missing input), "
             "cannot_answer (the necessary capability is unavailable). This is a classification task. Reply with the label only.\nRequest: ")
        uid=str(r.get("uuid") or digest(q)[:16])
        out.append({"source":"when","group":group,"tool_families":sorted(families),"id":uid,"original":q,
            "question":fmt+q,"files":{"available-tools.json":json.dumps(decoded,ensure_ascii=False,indent=2)},"answer":label,"type":"brief",
            "proof":{"source_label":label,"origin":"released MCQ label" if not reply else "candidate derived from released SFT response, teacher review required","training_reply":reply[:550],"listed_names":[name(t) for t in decoded],"source_id":r.get("source_id"),"original_query":r.get("orig_question")},
            "credit":"NVIDIA When2Call, "+("train_sft" if reply else "official test/mcq")+", CC BY 4.0. The local model predicts a label. No outside service is contacted."})
    return out

def tat_candidates(rows):
    out=[]
    for r in rows:
        table=r["table"]["table"];uid=r["table"]["uid"]
        tabletext="\n".join(" | ".join(str(c) for c in row) for row in table)
        paras="\n\n".join(p["text"] for p in r["paragraphs"])
        if len(tabletext)+len(paras)>27000:continue
        for q in r["questions"]:
            if q.get("answer_type")!="arithmetic" or not q.get("derivation"):continue
            try:
                ans=numeric(q["answer"]);expr,computed=expr_value(q["derivation"])
                operands=[numeric(v) for v in re.findall(r"\d+(?:\.\d+)?",expr)]
            except (ValueError,TypeError,ArithmeticError,SyntaxError,InvalidOperation):continue
            # Demand two distinct observed inputs in the evidence, independent of the target answer.
            observed=set()
            for v in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?",tabletext+"\n"+paras):
                try:observed.add(numeric(v.rstrip(",")))
                except (InvalidOperation,ValueError):pass
            hits=set(operands)&observed
            if len(hits)<2:continue
            scale=q.get("scale") or "";dec=max(0,-ans.as_tuple().exponent)
            if dec>4:continue
            tol=Decimal("0.500001")*(Decimal(10)**-dec)
            candidates=[computed]+([computed*100] if scale.casefold()=="percent" else [])
            chosen=min(candidates,key=lambda x:abs(x-ans))
            if abs(chosen-ans)>tol or abs(ans)>10**13:continue
            query=q["question"]+f" Give only the numeric answer, rounded to {dec} decimal places"+(f", expressed in {scale}" if scale else "")+"."
            out.append({"source":"tat","group":uid,"id":q["uid"],"original":q["question"],"question":query,
              "files":{"report-table.txt":tabletext,"report-notes.md":paras},"answer":int(ans) if dec==0 else float(ans),"type":"reason",
              "proof":{"formula":expr,"scale":scale,"independent_computation":str(chosen),"answer_precision":dec,"operands_present":sorted(str(x) for x in hits),"answer_from":q.get("answer_from")},
              "credit":"Zhu et al., TAT-QA, training split. Numeric facts and derived teaching notes use the individual report packet as provenance."})
    return out

def choose(rows,dev_n=3,test_n=4):
    # Deterministic source split. Assign whole packets/tool families together before looking at student output.
    by=sorted(rows,key=lambda r:digest("local-source-transfer-23|"+r["id"]))
    used_groups=set();used_tools=set();used_questions=set();dev=[];test=[]
    for block,n in ((dev,dev_n),(test,test_n)):
        for _ in range(n):
            admissible=[v for v in by if v["group"] not in used_groups and not set(v.get("tool_families",[]))&used_tools
                        and v["original"].casefold().strip() not in used_questions]
            if not admissible:break
            old=[str(v["answer"]) for v in block]
            chosen=min(admissible,key=lambda v:(old.count(str(v["answer"])),digest("local-source-transfer-23|"+v["id"])))
            block.append(chosen);used_groups.add(chosen["group"]);used_tools.update(chosen.get("tool_families",[]));used_questions.add(chosen["original"].casefold().strip())
    return dev,test

def build():
    intake=st.get(st.OUT/"source-intake.json");dev=[];test=[];counts={}
    for k,convert in (("when",when_candidates),("tat",tat_candidates),("qasper",qasper_candidates)):
        if not (DATA/(k+".json")).exists():
            counts[k]={"eligible":0,"development":0,"probe":0};continue
        eligible=convert(st.get(DATA/(k+".json")))
        if k=="when" and (DATA/"when-eval.json").exists():
            d,_=choose(eligible,dev_n=3,test_n=0)
            prior_tools={v for row in d for v in row.get("tool_families",[])}
            prior_q={row["original"].casefold() for row in d};prior_g={row["group"] for row in d}
            probes=[v for v in convert(st.get(DATA/"when-eval.json")) if not (prior_tools&set(v["tool_families"])) and v["original"].casefold() not in prior_q and v["group"] not in prior_g]
            _,t=choose(probes,dev_n=0,test_n=4)
        else:d,t=choose(eligible)
        dev+=d;test+=t;counts[k]={"eligible":len(eligible),"development":len(d),"probe":len(t)}
        assert not {v["group"] for v in d}&{v["group"] for v in t}
    private=DATA/"jobs.json";st.put(private,{"dev":dev,"test":test})
    describe=lambda r:{"source":r["source"],"id":r["id"],"group":r["group"],"question_sha256":digest(r["question"]),
                         "files_sha256":{n:digest(b) for n,b in r["files"].items()}}
    dest=st.OUT/"source-rows-lock.json"
    if dest.exists():raise FileExistsError(dest)
    # A bounded sample can yield too few eligible, independently sourced targets.
    # Preserve the draft for review before running any student on it.
    record={"utc":st.now(),"counts":counts,"dev":[describe(r) for r in dev],"test":[describe(r) for r in test],
            "data_sha256":st.filehash(private),"builder_sha256":st.filehash(Path(__file__)),"intake_sha256":st.filehash(st.OUT/"source-intake.json")}
    st.put(st.HERE/"source-rows-draft.json",record)
    if all(v["development"]>=1 and v["probe"]==4 for v in counts.values()):st.put(dest,record)
    print("External source selection",counts,flush=True)

if __name__=="__main__":build()
