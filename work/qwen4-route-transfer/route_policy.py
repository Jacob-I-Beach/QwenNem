"""Question-only and manifest-only routing and a bounded lexical evidence selector."""
from collections import Counter
import math
from pathlib import PurePosixPath
import re

ROUTES=("direct","think","focus","check")
STOP=set("a an the of to and or in on at from that this these those for with is are would can please give using use return only as be our by has have should its i my your me do what which one".split())
TERMS={
    "math":r"\b(total|sum|difference|average|mean|median|remaining|net|ratio|percent\w*|per unit|how many|how much|calculate|rounded|round|amount|cost|capacity|allocate|hours|minutes|minimum|maximum|fewest|at least|budget|each)\b",
    "source":r"\b(source\w*|cite|citation\w*|evidence|document\w*|records?|filenames?|files?)\b",
    "authority":r"\b(current|effective|latest|approved|official|signed|finalized|supersed\w*|amend\w*|as of|override\w*|ratified|revision|releas\w*|cutoff)\b",
    "save":r"\b(save|write|create|store|update|export|deliver|replace)\b",
    "choice":r"\b(prefer\w*|choice|private|selected|ask|confirm|chosen|unclear)\b",
    "logic":r"\b(unless|except|before|after|only if|exactly|constraint\w*|overlap|schedule|order|earliest|latest|at most|at least|qualif\w*|eligible)\b",
    "short":r"\b(word only|number only|just the|reply with only|only the|single word|single number|exactly one|one line)\b",
}

def words(s):
    return [x for x in re.findall(r"[a-z0-9]+",s.lower()) if len(x)>1 and x not in STOP]

def manifest(files):
    rows=[]
    for name,text in sorted(files.items()):
        item={"file":name,"characters":len(text)}
        if name.lower().endswith(".csv") and text.strip():
            item["header"]=text.splitlines()[0][:440]
        rows.append(item)
    return rows

def signals(question,inventory):
    counts={k:min(6,len(re.findall(p,question,re.I))) for k,p in TERMS.items()}
    counts.update(digits=min(8,len(re.findall(r"\d+(?:\.\d+)?",question))),
                  has_csv=int(any("header" in r for r in inventory)),
                  structured=int("json" in question.lower()),
                  question_size=min(5,len(question)/160),
                  docs_size=min(6,math.log1p(sum(r["characters"] for r in inventory)/1500)),
                  named_files=min(5,sum(r["file"].lower() in question.lower() for r in inventory)))
    return counts

def cheap_route(question,inventory):
    x=signals(question,inventory)
    if x["math"]>=1 and (x["math"]+x["logic"]>=2 or x["digits"]>=2):
        return "check"
    if x["source"]>=2 or x["authority"] or x["docs_size"]>=3:
        return "focus"
    if x["logic"]>=2 or x["choice"] or x["save"]:
        return "think"
    return "direct"

def passages(files):
    out=[]
    for path,body in sorted(files.items()):
        chunk=[]
        for line in body.splitlines():
            if not line.strip() or sum(map(len,chunk))+len(line)>560:
                if chunk:out.append((path,"\n".join(chunk)));chunk=[]
            if line.strip():
                if len(line)>1000:
                    for start in range(0,len(line),500):out.append((path,line[start:start+500]))
                else:chunk.append(line)
        if chunk:out.append((path,"\n".join(chunk)))
    return out

def focus(question,files,budget=2600):
    blocks=passages(files)
    if not blocks:return ""
    tokens=[Counter(words(path.replace("_"," "))*2+words(body)) for path,body in blocks]
    df=Counter(t for count in tokens for t in count)
    query=set(words(question));n=len(tokens)
    def score(wset,counts):
        return sum(math.log1p((n-df[w]+.5)/(df[w]+.5))*min(counts[w],2) for w in wset if w in counts)/(1+.003*sum(counts.values()))
    initial=[score(query,t) for t in tokens]
    head=sorted(range(n),key=lambda i:(-initial[i],i))[:3]
    # Follow rare names or identifiers appearing in the best matching evidence.
    bridges={w for i in head if initial[i]>0 for w in tokens[i] if 2<=df[w]<=min(9,max(2,n//5)) and (any(c.isdigit() for c in w) or len(w)>=5)}
    ranks=[initial[i]+.30*score(bridges,tokens[i]) for i in range(n)]
    chosen=[];size=0
    for idx in sorted(range(n),key=lambda i:(-ranks[i],i)):
        path,body=blocks[idx];line="["+path+"]\n"+body
        if size+len(line)+2>budget:continue
        chosen.append((idx,line));size+=len(line)+2
        if len(chosen)>=12:break
    return "\n\n".join(line for _,line in sorted(chosen))

def full(files):
    return "\n\n".join("["+p+"]\n"+s for p,s in sorted(files.items()))

def sql_name(path):
    name=re.sub(r"[^A-Za-z0-9_]+","_",str(PurePosixPath(path).with_suffix(""))).strip("_").lower()
    return name or "sheet"
