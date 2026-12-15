"""Render a clearly designated answer from visible text using the user's output request."""
import json
import re

def unique_keys(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:raise ValueError("duplicate JSON key")
        obj[k]=v
    return obj

def finite(token):
    raise ValueError("Non-finite JSON numeric literal")

DECODER=json.JSONDecoder(object_pairs_hook=unique_keys,parse_constant=finite)
REVISION=re.compile(r"\b(?:correction\s*:|corrected answer|my (?:previous|earlier) answer (?:is|was) (?:incorrect|wrong)|disregard (?:that|the above)|actually[, :]|do not use (?:that|this) answer|for illustration only|not my (?:final )?answer|example only|example (?:output|object)|template only)\b",re.I)
SHORT=re.compile(r"\b(?:alone|only|just|single|one[- ]word|one integer|with an integer|lowercase .{0,20}name)\b",re.I)
WRITE=re.compile(r"\b(?:save|write|create|update|prepare|make)\b.{0,110}?[\w-]+\.(?:json|txt|md|csv)\b",re.I|re.S)

def json_objects(text,opener):
    found=[];i=0
    while i<len(text):
        pos=text.find(opener,i)
        if pos<0:break
        # Accept block-level objects or an object immediately following a named answer.
        prefix=text[text.rfind("\n",0,pos)+1:pos].strip()
        eligible=not prefix or bool(re.fullmatch(r"(?:\*\*)?(?:final(?: answer)?|answer|result|output)(?:\*\*)?\s*:\s*(?:\*\*)?",prefix,re.I))
        try:value,n=DECODER.raw_decode(text[pos:])
        except ValueError:
            if eligible:return []
            i=pos+1;continue
        if eligible:found.append(value)
        i=pos+n
    return found

def render(question,text,known_files):
    if not isinstance(text,str) or not text.strip():return text,"empty"
    if WRITE.search(question):return text,"file_delivery"
    if REVISION.search(text):return text,"revision_or_example"
    if re.search(r"\bjson\b",question,re.I):
        opener="[" if re.search(r"\bjson\s+array\b",question,re.I) else "{"
        values=json_objects(text,opener)
        variants={json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False) for x in values}
        if len(variants)!=1:return text,"missing_or_conflicting_object"
        v=values[0]
        if isinstance(v,dict) and "sources" in v:
            s=v["sources"]
            if not isinstance(s,list) or not all(isinstance(k,str) for k in s) or len(s)!=len(set(s)) or not set(s)<=set(known_files):
                return text,"unverified_citation_names"
        rendered=json.dumps(v,ensure_ascii=False)
        return rendered,"json" if rendered.strip()!=text.strip() else "already_structured"
    if not SHORT.search(question):return text,"no_short_contract"
    lines=[v.strip() for v in text.strip().splitlines() if v.strip()]
    candidates=set()
    for line in (lines[:1]+lines[-1:]):
        match=re.fullmatch(r"(?:\*\*([^*\n]{1,75})\*\*|`([^`\n]{1,75})`|([+-]?\d+(?:\.\d+)?))",line)
        if not match:continue
        val=next(x.strip() for x in match.groups() if x is not None)
        if len(val.split())>9 or val.endswith((":","?")) or val.lower() in ("answer","result","reasoning","analysis","evidence","summary","final answer","solution"):continue
        candidates.add(val)
    if len(candidates)!=1:return text,"missing_or_conflicting_scalar"
    selected=candidates.pop()
    return selected,"scalar" if selected!=text.strip() else "already_scalar"
