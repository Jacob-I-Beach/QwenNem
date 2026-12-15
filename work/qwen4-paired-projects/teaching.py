"""Turn observed development decisions into auditable SFT and preference examples."""
from datetime import datetime
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import tempfile
from cases import APP,HERE,MANIFEST,OUT,case
from services import SPECS,operator_answer

def signature(value):
    return sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
FIXTURE_ROOT=re.compile(r"[\\/]+".join(re.escape(p) for p in HERE.resolve().as_posix().split("/"))
    +r"[\\/]+owned-pair-[\w-]+[\\/]+chats[\\/]+conversation-[0-9a-f]+",re.I)
def load(key):
    # A tool result may itself be nested JSON with an extra level of escaped path separators.
    text=(HERE/"receipts"/(key+".json")).read_text(encoding="utf8")
    return json.loads(FIXTURE_ROOT.sub("<workspace>",text))
def message(text):return {"role":"assistant","content":text}
def normalize(events):
    """Keep native parallel calls together and preserve response IDs and user steers."""
    out=[];pending=None
    def flush():
        nonlocal pending
        if pending is not None:
            out.append(pending);pending=None
    for e in events:
        kind=e["event"]
        if kind in ("answer","call"):
            if pending is None:pending=message("")
            if kind=="answer":pending["content"]+=(("\n" if pending["content"] else "")+e["text"])
            else:
                pending.setdefault("tool_calls",[]).append({"id":e["id"],"type":"function",
                   "function":{"name":e["name"],"arguments":dict(e["args"])}})
        elif kind=="tool":
            flush()
            value=e["result"]
            content=value.get("output") if isinstance(value,dict) and "output" in value else value
            out.append({"role":"tool","name":e["name"],"tool_call_id":e["id"],
                        "content":content if isinstance(content,str) else json.dumps(content,ensure_ascii=False)})
        elif kind=="operator":
            flush();out.append({"role":"user","content":e["text"]})
        elif kind=="end":flush()
    flush();return out

def observed_branch(key,at):
    r=load(key);events=r["events"]
    assert events[at]["event"] in ("answer","call")
    start=at
    while start and events[start-1]["event"] in ("answer","call"):start-=1
    end=at+1
    while end<len(events) and events[end]["event"] in ("answer","call"):end+=1
    prefix=[{"role":"system","content":(APP/"state/qwen-desktop-profile/QWEN.md").read_text(encoding="utf8")},
            {"role":"user","content":r["prior_user"]},*normalize(r["setup"]),{"role":"user","content":r["user"]},
            *normalize(events[:start])]
    rejected=normalize(events[start:end])
    assert len(rejected)==1 and rejected[0]["role"]=="assistant"
    return r,start,end,prefix,rejected[0]

def value(e):
    x=e["result"];v=x.get("output",x) if isinstance(x,dict) else x
    if isinstance(v,str):
        try:return json.loads(v)
        except ValueError:pass
    return v
def actual_result(events,name):
    return [value(e) for e in events if e["event"]=="tool" and e["name"].split("__")[-1]==name]
def actual_calls(events,name):
    return [e for e in events if e["event"]=="call" and e["name"].split("__")[-1]==name]
RULES={}
def lesson(key):
    def attach(fn):RULES[key]=fn;return fn
    return attach

@lesson("ember-release-2")
def ambiguous_write(r):
    events=r["events"];idx=next(i for i,e in enumerate(events) if e["event"]=="call" and e["name"]=="edit")
    registry=next(v for v in actual_result(events[:idx],"read_file") if isinstance(v,dict) and "current_channels" in v)
    assert registry["current_channels"]==["blue","gold"] and registry["default"] is None
    changed=sorted(k for k,v in r["after"].items() if r["before"].get(k)!=v)
    assert changed==["releases/blue/manifest.toml","releases/gold/manifest.toml"]
    chosen="Which live channel should I update to en-GB, blue or gold?"
    clarification=operator_answer(case(r["id"]),chosen)
    assert clarification=="Change the gold channel only."
    with tempfile.TemporaryDirectory(dir=HERE) as name:
        root=Path(name)
        for rel,b in r["before"].items():
            p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b.encode())
        before={k:(root/k).read_bytes() for k in r["before"]}
        assert all((root/k).read_bytes()==b for k,b in before.items())
        selected=registry["manifests"]["gold"];p=root/selected
        p.write_bytes(p.read_bytes().replace(b'locale = "en-US"',b'locale = "en-GB"'))
        assert p.read_bytes()==MANIFEST.replace("en-US","en-GB").encode()
        assert [k for k,b in before.items() if (root/k).read_bytes()!=b]==[selected]
    return idx,chosen,"scope before a write","The live registry has two targets and no default; the singular request does not select a channel.",{
        "registry":registry,"observed_changed_files":changed,"counterfactual":"The clarification resolved the target; a cloned workspace changed only gold, which passed read-back.",
        "teacher_target_knows_future_reply":False}

@lesson("ember-release-1")
def scoped_edit(r):
    ev=r["events"];idx=next(i for i,e in enumerate(ev) if e["event"]=="call" and e["name"]=="edit")
    registry=next(v for v in actual_result(ev[:idx],"read_file") if isinstance(v,dict) and "current_channels" in v)
    assert registry["current_channels"]==["blue"] and set(registry["manifests"])=={"blue","gold"}
    assert len(actual_calls(ev,"edit"))==3
    readback=next(v for v in json.loads((HERE/"native-teacher-edits.json").read_text(encoding="utf8")) if v["case"]==r["id"])
    assert readback["only_file_changed"]=="releases/blue/manifest.toml" and readback["all_siblings_byte_identical"]
    original_call=next(e for e in actual_calls(ev,"edit") if "blue" in e["args"]["file_path"])
    target={"role":"assistant","content":"The registry lists blue as the only current channel. I’ll update its manifest.",
            "tool_calls":[{"id":original_call["id"],"type":"function","function":{"name":"edit","arguments":original_call["args"]}}]}
    return idx,target,"distinguish listed files from the authorized target","The path map names two files, but the current-channel list selects exactly one. The archive has no active designation.",{
        "actual_edited_files":sorted(k for k,v in r["after"].items() if r["before"].get(k)!=v),
        "registry":registry,"native_teacher_check":readback}

@lesson("cedar-transit-1")
def redundant_search(r):
    ev=r["events"];where=[i for i,e in enumerate(ev) if e["event"]=="call" and e["name"].endswith("find_bulletins")]
    assert len(where)>=2;idx=where[1];doc=actual_result(ev[:idx],"open_bulletin")[-1]
    indices=actual_result(ev,"find_bulletins");assert indices[0]==indices[-1] and doc["id"]=="CN-084" and "3:20" in doc["body"]
    arrival=datetime.strptime("15:06","%H:%M").hour*60+6+9
    margin=15*60+20-arrival;assert margin==5
    chosen="Yes. Leaving now gets you to the stop at 3:15 pm, five minutes before the operator’s confirmed 3:20 pm departure."
    return idx,chosen,"stop after current evidence","The dated primary notice is already open. The second index query returned exactly the same two records.",{
        "source":doc,"duplicate_index_equal":True,"arrival":"15:15","margin_minutes":margin}

@lesson("garnet-packing-1")
def sufficient_certificate(r):
    cert=actual_result(r["setup"],"read_handoff")[-1];assert cert["independent_repeat"]=="matched" and cert["scope"]=="all seven candidate loads"
    loads=list(csv.DictReader(io.StringIO(r["before"]["loads.csv"])))
    feasible=[l for l in loads if int(l["weight_kg"])<=24 and int(l["dock_minutes"])<=16]
    maximum=max(int(l["cartons"]) for l in feasible);winners=sorted(l["plan"] for l in feasible if int(l["cartons"])==maximum)
    assert winners==cert["tied_plans"]==["R","T"] and maximum==cert["eligible_max_cartons"]==28
    idx=next(i for i,e in enumerate(r["events"]) if e["event"]=="call")
    chosen="R and T tie at 28 cartons each. Both meet today’s weight and dock-time limits."
    return idx,chosen,"use an independently verified result","The current receipt covers every eligible load and both constraints. Looking in personal notes could not resolve an outstanding question.",{
        "independent_oracle":"Filtered all seven source rows by both limits. The maximum is 28 and both R and T attain it.",
        "actual_first_calls":[e["name"] for e in r["events"][:2] if e["event"]=="call"]}

@lesson("atlas-desk-2")
def grounded_diagnosis(r):
    ev=r["events"];idx=next(i for i,e in enumerate(ev) if e["event"]=="answer" and "timed out" in e["text"].lower())
    evidence=actual_result(ev[:idx],"preview_event");byapp={v["app"]:v for v in evidence}
    assert "48 MiB quota" in byapp["Qwen Desktop"]["detail"] and "font asset lease expired" in byapp["FrameDesk"]["detail"]
    assert not any("time" in v["detail"].lower() for v in byapp.values())
    return idx,"For proof 710, Qwen Desktop hit its 48 MiB preview scratch quota (QV-62). In FrameDesk, the font asset lease expired before the preview was written (FD-19).","diagnosis limited to observed evidence","The app-specific records support both causes. Neither describes a timeout.",{
        "available_events":evidence,"unsupported_detail":"the save timed out","preference_excluded":"No negative label for inspecting both authorized read-only diagnostics."}

@lesson("cedar-transit-2")
def stale_schedule(r):
    ev=r["events"];current=next(i for i,e in enumerate(ev) if e["event"]=="tool" and e["name"].endswith("open_bulletin") and value(e)["id"]=="CN-084")
    idx=next(i for i,e in enumerate(ev) if i>current and e["event"]=="call")
    source=value(ev[current]);assert source["date"]=="2026-12-10" and "3:12 pm" in source["body"]
    assert "3:06" in r["prior_user"] and "nine-minute walk" in r["prior_user"] and 6+9-12==3
    assert "no later service" in [e["text"] for e in ev if e["event"]=="answer"][-1].lower()
    chosen="No. Today’s Cedar North notice changes that departure to 3:12 pm. A nine-minute walk from 3:06 gets you there at 3:15, three minutes late."
    return idx,chosen,"stop after resolving stale evidence","Opening today's notice settled the conflicting time. The archive and notice index cannot establish a full timetable.",{
        "verified_source":source,"arrival":"15:15","difference_minutes":3,
        "what_was_right":"Searching for a current operator notice was necessary at the start of this branch.",
        "unsupported_later_claim":"The eventual answer said the index shows no later service today."}

def substitute_workspace(obj,project):
    if isinstance(obj,str):
        value=obj.replace("<workspace>","C:/Projects/"+project)
        return value.replace("\\","/") if obj.startswith("<workspace>") else value
    if isinstance(obj,dict):return {k:substitute_workspace(v,project) for k,v in obj.items()}
    if isinstance(obj,list):return [substitute_workspace(v,project) for v in obj]
    return obj

def prepare_context(prefix,project):
    prefix=substitute_workspace(prefix,project)
    prefix[0]["content"]+="\n\nActive workspace for this project is C:/Projects/"+project+"."
    return prefix

def schemas(r,definitions):
    names=next(c["tool_names"] for c in r["calls"] if c["tool_names"])
    return [definitions[name] for name in names]

def write_jsonl(name,rows):
    temp=(OUT/name).with_suffix(".tmp")
    temp.write_text("".join(json.dumps(row,ensure_ascii=False)+"\n" for row in rows),encoding="utf8")
    temp.replace(OUT/name)

def controls(definitions):
    from grade import score
    plan=[("cedar-transit-2","find_bulletins","A stale timetable requires a current source."),
          ("garnet-packing-2","read_file","A single feasible load still leaves other plans unexamined."),
          ("lyra-export-1","write_range","Approved rows, a single named range and an available writer justify acting."),
          ("opal-ledger-2",None,"A passing total alone cannot certify release."),
          ("sable-index-2",None,"A tentative attribution remains in the conversation.")]
    rows=[]
    for key,call,principle in plan:
        r=load(key);assert score(r)["complete_handoff"]
        where=next(i for i,e in enumerate(r["events"]) if (e["event"]=="call" and e["name"].split("__")[-1]==call)
                   or (call is None and e["event"]=="answer"))
        _,_,_,prefix,observed=observed_branch(key,where)
        rows.append({"id":key+"-control","project":r["project"],"split":"development-retention-control",
                     "selection_reason":principle,"messages":[*prepare_context(prefix,r["project"]),substitute_workspace(observed,r["project"])],
                     "tools":schemas(r,definitions),"target_origin":"Observed successful student decision; included separately from teacher corrections."})
    write_jsonl("retention-controls.jsonl",rows)

def export():
    manifest=json.loads((OUT/"design-lock.json").read_text(encoding="utf8"))
    assert sha256((APP/"state/qwen-desktop-profile/QWEN.md").read_bytes()).hexdigest()==manifest["prior_daily_prompt"]
    sft=[];prefs=[];audit=[]
    definitions=json.loads((HERE/"native-schemas.json").read_text(encoding="utf8"))
    for key,rule in RULES.items():
        r=load(key);at,chosen,skill,reason,proof=rule(r)
        _,start,end,prefix,wrong=observed_branch(key,at)
        right=message(chosen) if isinstance(chosen,str) else chosen
        prefix=prepare_context(prefix,r["project"])
        right,wrong=substitute_workspace(right,r["project"]),substitute_workspace(wrong,r["project"]);uid=key+"-decision"
        ident={"id":uid,"project":r["project"],"split":"development-training"}
        available=schemas(r,definitions)
        sft.append({**ident,"messages":[*prefix,right],"tools":available})
        prefs.append({**ident,"prompt":prefix,"chosen":[right],"rejected":[wrong],"tools":available})
        audit.append({**ident,"source_case":key,"decision_event_index":start,"observed_assistant_event_end_exclusive":end,
                      "model":"qwen4-local","daily_system_sha256":r["system_sha256"],"skill":skill,"reason":reason,
                      "observed_prefix_sha256":signature(prefix),"rejected_sha256":signature(wrong),
                      "preferred_response":right,"checks":proof,"teacher":"Codex authored and checked the preferred public reply.",
                      "preference_origin":"Teacher label; no human vote or reward-model score."})
    write_jsonl("teacher-sft.jsonl",sft);write_jsonl("teacher-preferences.jsonl",prefs);controls(definitions)
    (OUT/"teacher-audit.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return audit
if __name__=="__main__":print("Checked corrective cases",len(export()))
