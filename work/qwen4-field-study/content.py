"""Content sensitivity for visible JSON followed by explanations or a full correction."""
import argparse
import json
from pathlib import Path
import re
import field as f

def objects(text,keys):
    found=[];decoder=json.JSONDecoder();at=0
    while at<len(text):
        start=text.find("{",at)
        if start<0:break
        try:o,n=decoder.raw_decode(text[start:])
        except ValueError:at=start+1;continue
        if isinstance(o,dict) and set(o)==set(keys):
            found.append(o);at=start+n
        else:at=start+1
    return found
def archive_score(text,gold):
    all_objects=objects(text,gold);obj=all_objects[-1] if all_objects else {}
    fields={}
    for title,expected in gold.items():
        row=obj.get(title,{});row=row if isinstance(row,dict) else {};d={}
        for k,v in expected.items():
            got=row.get(k,object())
            if k=="source_ids":d[k]=isinstance(got,list) and all(isinstance(z,str) for z in got) and len(got)==len(set(got))==len(v) and {z.strip().upper() for z in got}==set(v)
            elif isinstance(v,str):d[k]=isinstance(got,str) and f.normalize(got)==f.normalize(v)
            else:d[k]=type(got)==type(v) and got==v
        fields[title]=d
    return {"titles":sum(all(x.values()) for x in fields.values()),"out_of":len(gold),"fields":sum(sum(x.values()) for x in fields.values()),
       "field_total":5*len(gold),"by_title":fields,"complete_objects_in_reply":len(all_objects),"multiple_distinct_answers":len({f.canonical(o) for o in all_objects})>1}
def freeze():
    p=f.OUT/"content-scoring-note.json"
    if p.exists():raise FileExistsError(p)
    key={"Sample":{"approval":"RC-17","counter":"Sun desk","kits":7,"releaser":None,"source_ids":["RC-1","RC-2"]}}
    wrong=json.loads(json.dumps(key));wrong["Sample"]["kits"]=17
    assert archive_score("```json\n"+json.dumps(key)+"\n```\nMy notes.",key)["titles"]==1
    assert archive_score(json.dumps(key)+"\nMy final correction\n"+json.dumps(wrong),key)["titles"]==0
    stale=json.loads(json.dumps(key));stale["Sample"]["source_ids"]=["RC-1","RC-9"];assert archive_score(json.dumps(stale),key)["titles"]==0
    f.put(p,{"utc":f.now(),"reason":"The hosted full-archive references often returned JSON followed by commentary. The single-object formatter scored such outputs zero, obscuring which facts they actually recovered. This secondary scoring was fixed after inspecting reference formatting and before inspecting local archive answers.",
             "rule":"Preserve original literal scores. Independently grade the last complete JSON object keyed by both exact collection titles. Never combine fields across objects. Normalize casing/spacing for human-readable values, retain integer and null types, and require all five source IDs. Count conflicting repeated objects.",
             "controls":"Correct object plus commentary credited. Later complete wrong object overrides an earlier correct answer. Wrong source IDs invalidate the title.","sha256":f.sha(Path(__file__).read_bytes())})
def finish():
    assert f.read(f.OUT/"content-scoring-note.json")["sha256"]==f.sha(Path(__file__).read_bytes());rows=[]
    for n in ("long-local.json","long-references.json"):
        for r in f.read(f.OUT/n)["runs"]:
            g=f.read(f.HERE/"long-packets"/(str(r["seed"])+".json"))["gold"]
            rows.append({"seed":r["seed"],"provider":r["provider"],"version":r["version"],"mode":r["mode"],"literal":r["grade"],
                  "semantic":archive_score(r["answer"],g),"input_tokens":r["actual_input"],"cached_tokens":r["meta"]["usage"].get("prompt_tokens_details",{}).get("cached_tokens",0),
                  "first_visible_s":r["meta"]["first_visible_or_tool_s"],"wall_s":r["meta"]["time_s"],"selection_s":r["selection_s"],"model_output_tokens":r["meta"]["usage"]["completion_tokens"],
                  "text_sha256":r["request_sha256"],"prefill_tps":r["meta"]["timings"].get("prompt_per_second"),"decode_tps":r["meta"]["timings"].get("predicted_per_second")})
    f.put(f.OUT/"archive-content.json",{"rows":rows});return rows
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--freeze",action="store_true")
    if p.parse_args().freeze:freeze()
    else:finish()
