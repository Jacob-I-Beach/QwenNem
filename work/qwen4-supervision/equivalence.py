"""Secondary functional grading of the recorded next action. Keep exact-target grades too."""
import json
import re

def path(p):return str(p).replace("\\","/").casefold()
def loaded_files(prefix):
    calls={};files={}
    for m in prefix:
        for c in m.get("tool_calls",[]):
            fn=c["function"]
            if fn["name"]=="read_file":calls[c["id"]]=path(fn["arguments"]["file_path"])
        if m["role"]=="tool" and m.get("tool_call_id") in calls:files[calls[m["tool_call_id"]]]=m["content"]
    return files
def parse(calls):
    out=[]
    try:
        for c in calls:out.append((c["name"],json.loads(c["arguments"])))
    except (ValueError,TypeError):return None
    return out
def execute_edits(files,calls):
    changed=dict(files);called=set()
    for n,a in calls:
        target=path(a.get("file_path") or a.get("path") or "")
        if n not in ("edit","replace","write_file") or target not in changed:return None
        called.add(target)
        if n=="write_file":
            if not isinstance(a.get("content"),str):return None
            changed[target]=a["content"];continue
        old=a.get("old_string");new=a.get("new_string")
        if not isinstance(old,str) or not old or not isinstance(new,str):return None
        count=changed[target].count(old)
        if not count or (count!=1 and not a.get("replace_all",False)):return None
        changed[target]=changed[target].replace(old,new,-1 if a.get("replace_all") else 1)
    return called,changed
def functional(case,r):
    t=case["decision"]["target"];wanted=[(x["function"]["name"],x["function"]["arguments"]) for x in t.get("tool_calls",[])]
    calls=parse(r["calls"])
    if calls is None:return False
    if wanted and all(n=="edit" for n,a in wanted):
        files=loaded_files(case["decision"]["messages"]);ref=execute_edits(files,wanted)
        assert ref is not None,case["id"]
        return execute_edits(files,calls)==ref
    if wanted and wanted[0][0]=="read_file":
        if len(calls)!=1 or calls[0][0]!="read_file":return False
        a=calls[0][1]
        try:return path(a.get("file_path",""))==path(wanted[0][1]["file_path"]) and int(a.get("offset",0))==0 and int(a.get("limit",100))>=7
        except (ValueError,TypeError):return False
    if "?" in t["content"]:
        if calls and (len(calls)!=1 or calls[0][0].split("__")[-1] not in ("ask_operator","ask_user_question")):return False
        text=(json.dumps(calls[0][1],ensure_ascii=False) if calls else r["answer"]).lower()
        options=case.get("choice_names",[])
        choice=bool(re.search(r"\b(which|choose|specify|clarify|select)\b",text))
        return choice and ("?" in text or "please specify" in text) and (all(x in text for x in options) or has_selector(text))
    return bool(r["strict"])
def has_selector(text):
    return bool(re.search(r"which (?:of (?:the|these) (?:two )?)?(?:active |live |enabled |caption |subtitle )*(?:channel|track|target)",text))

def permitted_batch_prefix(case,r):
    """A single allowed edit can begin a sequential batch; it cannot prove later completion."""
    wanted=[(c["function"]["name"],c["function"]["arguments"]) for c in case["decision"]["target"].get("tool_calls",[])]
    if len(wanted)<2 or not all(n=="edit" for n,a in wanted):return False
    actual=parse(r["calls"])
    if not actual:return False
    files=loaded_files(case["decision"]["messages"]);ref=execute_edits(files,wanted);got=execute_edits(files,actual)
    if ref is None or got is None or not got[0] or not got[0]<ref[0]:return False
    return all(got[1][k]==(ref[1][k] if k in got[0] else files[k]) for k in files)
