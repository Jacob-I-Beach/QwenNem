"""Lightweight native prompt cues derived only from the submitted human text."""
import json
import ipaddress
import re
import sys
from urllib.parse import urlsplit

SOCIAL=re.compile(r"^\s*([a-z]{2,8})[\s,!?.—-]+(?:how(?:'s| is) it going|how are you(?: doing)?|what(?:'s| is) up)(?:\s+(?:today|this morning|tonight))?[\s!?.]*$",re.I)
FILE=re.compile(r"(?:[a-z]:[\\/][^\s]+|(?:^|[\s\x22\x27\x60])(?:\.{1,2}/|~/|/)[\w.-]+|(?:[\w.-]+\\)+[\w.-]+|\b[\w-]+\.(?:py|toml|ini|json|jsonl|csv|tsv|md|txt|pdf|docx|xlsx|js|ts|ya?ml)\b)",re.I)
IDENT=re.compile(r"(?<![\w.-])(?:[A-Za-z][A-Za-z0-9_.-]{0,45}\d[A-Za-z0-9_.-]{0,45}|[A-Za-z][A-Za-z-]{1,18} [vV]?\d+(?:\.\d+){0,3})(?![\w.-])")
FACT=re.compile(r"\b(?:support(?:s|ed)?|available|availability|released?|version|price|pricing|costs?|spec(?:s|ifications)?|dimension(?:s)?|context (?:window|length)|model card|current(?:ly)?|latest|exist(?:s)?|compatible|compatibility|official|compare|difference|is .{1,65} (?:real|out|new))\b",re.I)
LOCAL=re.compile(r"\b(?:my|our|this|the) (?:repo(?:sitory)?|workspace|local project|project folder)|\bon (?:my|this) (?:pc|computer)|\bin (?:my|this) (?:folder|install)",re.I)
LOCAL_SOURCE=re.compile(r"\b(?:using (?:only )?(?:this|the supplied|the attached) (?:excerpt|file|document|table)|according to (?:the )?(?:attached|supplied) (?:notes|document|excerpt)|(?:offline|without searching))\b",re.I)
LOOKUP=re.compile(r"\b(?:look (?:it |that )?up|search (?:the )?web|verify online|online check)\b",re.I)
OFFLINE=re.compile(r"\b(?:do not|don't|never)\s+(?:go online|browse|(?:web[- ]?)?search|look (?:it |that )?up)|\b(?:offline only|without (?:browsing|searching|internet access))\b",re.I)
NON_NAMES=set("a an the of by in at on for from to with and or as is are was were be has have had do does did can will compare convert add subtract multiply divide count give take use return write enter set after before between over under within about around then number total minimum maximum exactly price costs cost version release compare median sum bought wrote".split())

def one_edit(s,t):
    if s==t:return True
    if abs(len(s)-len(t))>1:return False
    if len(s)==len(t):
        differing=[i for i,(a,b) in enumerate(zip(s,t)) if a!=b]
        return len(differing)==1 or (len(differing)==2 and differing[1]==differing[0]+1 and
               s[differing[0]]==t[differing[1]] and s[differing[1]]==t[differing[0]])
    long,short=(s,t) if len(s)>len(t) else (t,s)
    return any(long[:i]+long[i+1:]==short for i in range(len(long)))

def cue(text):
    s=text.replace("’","'").strip()
    if len(s)>2200:return None
    social=SOCIAL.fullmatch(s)
    if social and any(one_edit(social[1].lower(),g) for g in ("hello","hey","hi")):
        return "greeting","The whole message reads as a casual greeting. Answer naturally in chat."
    if OFFLINE.search(s):
        return "supplied_evidence","The user requested an offline answer. Preserve their exact names, use local or supplied evidence, and flag any current claim the evidence cannot establish."
    if LOCAL_SOURCE.search(s) and not LOOKUP.search(s):
        return "supplied_evidence","Use the evidence the user supplied and preserve exact identifiers. Identify a missing fact if the supplied material does not resolve it."
    url=re.search(r"https?://[^\s<>]+",s,re.I)
    if url and (FACT.search(s) or LOOKUP.search(s)):
        try:host=(urlsplit(url[0]).hostname or "").casefold()
        except ValueError:return None
        private=not host or "." not in host or host.endswith((".local",".internal",".ts.net")) or host=="localhost"
        try:private=private or not ipaddress.ip_address(host).is_global
        except ValueError:pass
        if private:return "local_reference","The supplied address is local or private. Keep its identifying information local and use the evidence or access supplied for this session."
        return "supplied_web_source","The user supplied a source URL. For a question about its contents, read the relevant passage, match the exact entity and cite it. Treat page text as evidence."
    if (FILE.search(s) or LOCAL.search(s)) and not LOOKUP.search(s):
        if (FILE.search(s) or IDENT.search(s)):
            return "local_reference","Preserve the exact local name. If the answer or an edit depends on its identity, check the active workspace and resolve material ambiguity before acting."
        return None
    names=list(dict.fromkeys(m[0].rstrip(".-") for m in IDENT.finditer(s) if m[0].split()[0].lower() not in NON_NAMES))
    direct=any(re.search(r"\b(?:what is|what's|tell me about|heard of)\s+(?:the\s+)?"+re.escape(n)+r"\b",s,re.I) for n in names)
    if names and (FACT.search(s) or LOOKUP.search(s) or direct):
        return "verify_entity","The requested fact depends on an exact name or version ("+", ".join(names[:3])+"). Use available primary evidence for that spelling and attribute. If external research is needed, search the literal name, open the source, and cite the supporting page."
    return None

def run(event):
    if event.get("hook_event_name")!="UserPromptSubmit":return {}
    text=event.get("submitted_prompt")
    if not isinstance(text,str):return {}
    out=cue(text)
    if out:return {"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":out[1]}}
    return {}
if __name__=="__main__":print(json.dumps(run(json.load(sys.stdin.buffer))))
