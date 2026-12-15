"""Two full-window synthetic archives. Compare cold reads with ID and alias retrieval."""
import argparse
import gzip
import json
import os
import random
import re
import sys
import time
from pathlib import Path
import field as f
sys.path.insert(0,str(f.ROOT/"work/qwen4-eval"))
from run_long import tok
import tiktoken

HERE=f.HERE;OUT=f.OUT;DATA=HERE/"long-packets"
SEEDS=(281949,907312)
ID=re.compile(r"\b[A-Z]{2}-\d{5,6}\b")
QUOTED=re.compile(r'"([^"\n]{3,64})"')
HEADER=re.compile(r"^\[([A-Z]{2}-\d{5,6})\]")
CAP=2304
def rng_records(seed):
    rng=random.Random(seed); nums=iter(rng.sample(range(100000,999999),19000))
    aa="Indigo Linden Amber Silver Ivory Plum Ochre Olive Clay Solar Copper Mist Brisk Velvet Birch Coral Rose Sable Jade OliveBlue Pearl Cedar Violet Stone Rust Gray Opal Umber".split()
    bb="Compass Window Isle Gate Bell Table Feather Lens Patch Lantern Mirror Wheel Edge Arch Shelf Panel Case Room Bay Ridge Rail Note Stone Frame Leaf Span Hook Bowl".split()
    names=[a+" "+b for a in aa for b in bb];rng.shuffle(names);names=iter(names)
    def tag(p):return p+"-"+str(next(nums))
    def make(i):
        title=next(names);order=tag("OR");batch=tag("BX");other=tag("BX")
        legacy=f"{title} alcove";new=f"{title} desk";bad=f"{title} yard"
        day=rng.randrange(30,75);n=rng.randrange(105,470);lost=rng.randrange(3,19);held=rng.randrange(2,17);pack=rng.randrange(5,16)
        who=(rng.choice(("Evan","Inez","Sumi","Remy","Fern","Tara","Ari"))+" "+rng.choice(("Hall","Lane","Kit","Peel","Roy","Nara"))) if i%3!=0 else None
        s=[tag("RC") for _ in range(9)]
        # Seed two has a free-text alias bridge; the dictionary intentionally carries no transaction or batch identifier.
        bridge=f" The directory entry pertains to authorization {order}." if seed==SEEDS[0] else ""
        lines=[f'[{s[0]}] Intake ledger. The collection "{title}" uses authorization {order}. Its reporting cutoff is day {day}.',
           f'[{s[1]}] Signed dispatch effective day {day-3}. Authorization {order} now uses counter "{legacy}" and inventory batch {batch}.',
           f'[{s[2]}] Inventory statement for batch {batch}. Of {n} units received, {lost} are defective and {held} are separately reserved. One complete kit requires {pack} usable units.',
           f'[{s[3]}] Public-name dictionary. The counter formerly called "{legacy}" is now listed as "{new}".{bridge}',
           f'[{s[4]}] Personnel sheet for batch {batch}. '+(f"The individual authorized to release this batch is {who}." if who else "A duty coordinator may release it. The signed sheets contain no individual name for this batch."),
           f'[{s[5]}] Signed dispatch effective day {day+2}. Authorization {order} will use counter "{bad}" and inventory batch {other}.',
           f'[{s[6]}] Draft revision proposed day {day-1}. For authorization {order} request counter "{bad}" and inventory batch {other}. Signatures pending.',
           f'[{s[7]}] Signed dispatch effective day {day-9}. Authorization {order} originally used counter "{bad}" and batch {other}.',
           f'[{s[8]}] Inventory statement for batch {other}. Of {n+28} units received, 4 are defective and 7 are separately reserved. One complete kit requires 6 usable units.']
        return title,lines,{"approval":s[1],"counter":new,"kits":(n-lost-held)//pack,"releaser":who,"source_ids":s[:5]}
    a,b=make(0),make(1);filler=[]
    for i in range(2,560):
        _,lines,_=make(i);filler.extend(lines)
    rng.shuffle(filler)
    return [a,b],filler
def build(seed,target,overhead):
    targets,fill=rng_records(seed)
    question=('Using only this archive, resolve '+ " and ".join('"'+t[0]+'"' for t in targets)+
       '. Work at each intake cutoff. The most recent signed instruction in force by that date governs. For each collection return its authorization approval record ID, its counter’s current public name, complete kits (integer), the personally named releaser or null, and the five source record IDs for intake, approval, inventory, public name, and personnel. Return one JSON object keyed by the exact collection title. Inside each use exactly approval, counter, kits, releaser, source_ids.')
    positions=[(.021,.668,.136,.818,.465,.232,.92,.345,.735),(.932,.102,.72,.411,.063,.513,.309,.847,.572)]
    important=sorted((p,line) for t,ds in zip(targets,positions) for line,p in zip(t[1],ds))
    total=target-overhead;fixed="\n".join(line for _,line in important)+"\n"+question;allot=total-len(tok.encode_ordinary(fixed))-220
    lengths=[len(tok.encode_ordinary(line+"\n")) for line in fill];out=["Collected handoff records"];n=0;i=0
    for portion,line in important+[(1.0,"")]:
        while i<len(fill) and n+lengths[i]<=int(allot*portion):
            out.append(fill[i]);n+=lengths[i];i+=1
        if line:out.append(line)
    if i>=len(fill):raise ValueError("Insufficient varied archive material")
    plain="\n".join(out)
    def render(k):return plain+"\nPage marks:"+" ok"*k+"\n\n"+question
    k=total-len(tok.encode_ordinary(render(0)))
    for _ in range(6):
        if k<0:raise ValueError("Negative pad")
        text=render(k);drift=total-len(tok.encode_ordinary(text))
        if not drift:break
        k+=drift
    else:raise ValueError("Failed to size prompt")
    return text,question,{t[0]:t[2] for t in targets}
def retrieve(text,question,aliases):
    rows=[line for line in text.splitlines() if HEADER.match(line)]
    seeds={x.casefold() for x in QUOTED.findall(question)}
    selected={i for i,l in enumerate(rows) if any(t in {q.casefold() for q in QUOTED.findall(l)} for t in seeds)}
    rid=[set(ID.findall(l[HEADER.match(l).end():])) for l in rows]
    strings=[{s.casefold() for s in QUOTED.findall(l)} for l in rows]
    for _ in range(5):
        ids=set().union(*(rid[i] for i in selected));qs=set().union(*(strings[i] for i in selected)) if aliases else set()
        nxt={i for i in range(len(rows)) if rid[i]&ids or strings[i]&qs}
        if not nxt-selected:break
        selected|=nxt
    ls=[rows[i] for i in sorted(selected)]
    return "Collected handoff records\n"+"\n".join(ls)+"\n\n"+question,[HEADER.match(x)[1] for x in ls],len(rows)
def score(answer,key):
    obj=f.json_obj(answer)
    if not isinstance(obj,dict):obj={}
    fields={}
    for title,ref in key.items():
        a=obj.get(title,{});a=a if isinstance(a,dict) else {}
        v={k:k in a and type(a[k])==type(y) and a[k]==y for k,y in ref.items() if k!="source_ids"}
        ids=a.get("source_ids");v["source_ids"]=isinstance(ids,list) and all(isinstance(s,str) for s in ids) and len(ids)==len(set(ids)) and set(ids)==set(ref["source_ids"])
        fields[title]=v
    return {"titles":sum(all(v.values()) for v in fields.values()),"out_of":len(key),"fields":sum(sum(v.values()) for v in fields.values()),"field_total":5*len(key),"by_title":fields}
def freeze():
    dst=OUT/"long-protocol.json"
    if dst.exists():raise FileExistsError(dst)
    DATA.mkdir(exist_ok=True);cal=f.read(HERE/"long-template.json");os.environ["TIKTOKEN_CACHE_DIR"]=str(HERE/"public-tokenizer-cache");enc=tiktoken.get_encoding("o200k_base");manifest={}
    for seed in SEEDS:
        text,q,key=build(seed,131072,cal["overhead"]["True"]);p=DATA/f"{seed}-full.txt.gz";p.write_bytes(gzip.compress(text.encode(),mtime=0))
        op=len(enc.encode_ordinary(text))+len(enc.encode_ordinary(cal["system"]))+50
        version="full"
        if op+CAP+512>128000:
            common,q2,k2=build(seed,108544,cal["overhead"]["True"]);assert q2==q and k2==key
            (DATA/f"{seed}-common.txt.gz").write_bytes(gzip.compress(common.encode(),mtime=0))
            version="common";common_est=len(enc.encode_ordinary(common))+len(enc.encode_ordinary(cal["system"]))+50
            assert common_est+CAP+512<128000
        else:common_est=op
        aa,ids,total=retrieve(text,q,False);bb,id2,_=retrieve(text,q,True)
        assert score(json.dumps(key),key)["titles"]==2 and score("{}",key)["fields"]==0
        required=set().union(*(set(v["source_ids"]) for v in key.values()))
        assert required<=set(id2) and (required<=set(ids))==(seed==SEEDS[0])
        info={"question":q,"gold":key,"full_sha256":f.sha(text),"full_high_input_tokens":131072,"full_reference_estimate":op,
              "common_version":version,"common_reference_estimate":common_est,"common_sha256":f.sha(text if version=="full" else common),
              "record_count":total,"required_sources":len(required),"id_coverage":len(required&set(ids)),"alias_coverage":len(required&set(id2))}
        f.put(DATA/f"{seed}.json",info);manifest[str(seed)]={k:v for k,v in info.items() if k not in ("question","gold")}
    f.put(dst,{"utc":f.now(),"source_sha256":f.sha(Path(__file__).read_bytes()),"seeds":list(SEEDS),"packets":manifest,
               "system":cal["system"],"template_overhead":cal["overhead"],"primary":"Two fresh data sets outside short development and transfer. Give byte-identical task text to neutral GPT-4o, GPT-4.1 and direct local Qwen wherever it fits each endpoint with output room. Count each provider's actual usage. In addition run local high thinking at exactly 131072 cold input tokens, then compare two input selectors against that full read.",
               "retrieval":"The first archive has numeric links for its name dictionary. The second needs a free-text cabinet name. Compare numeric-ID closure with the same procedure extended by quoted aliases. Both start from the user question and receive only archive lines. No gold or record positions go to either selector. Separately report selected sources, model input tokens, full-field correctness and elapsed seconds. Both archives share a generator and are controlled stress tests.",
               "cap":CAP,"qwen_high_budget":1000,"cloud_context_sizing":"Use o200k_base plus conservative framing and reserve the same completion cap. If identical full bytes do not fit GPT-4o, compare all three on a shorter common version and label 131072 results separately."})
    print("Frozen exact long inputs and common snapshot comparison",[(s,manifest[str(s)]["common_version"]) for s in SEEDS],flush=True)
def run(local):
    pr=f.read(OUT/"long-protocol.json");assert pr["source_sha256"]==f.sha(Path(__file__).read_bytes());records=[]
    d=HERE/"long-runs";d.mkdir(exist_ok=True)
    for seed in SEEDS:
        info=f.read(DATA/f"{seed}.json");text=gzip.decompress((DATA/f"{seed}-full.txt.gz").read_bytes()).decode()
        assert f.sha(text)==info["full_sha256"];shared=info["common_version"]
        plans=[("qwen","full","high"),("qwen","full","direct"),("qwen","ids","high"),("qwen","aliases","high")] if local else [("4o",shared,"direct"),("4.1",shared,"direct")]
        if local and shared!="full":plans.append(("qwen",shared,"direct"))
        if not local and shared!="full":plans.append(("4.1","full","direct"))
        for prov,kind,mode in plans:
            p=d/f"{seed}-{prov}-{kind}-{mode}.json"
            if p.is_file():records.append(f.read(p));continue
            start=time.monotonic();selected=None
            if kind=="full":s=text
            elif kind=="common":s=gzip.decompress((DATA/f"{seed}-common.txt.gz").read_bytes()).decode();assert f.sha(s)==info["common_sha256"]
            else:s,selected,_=retrieve(text,info["question"],kind=="aliases")
            selection_s=time.monotonic()-start
            if local:f.ex.post(f.LAB,"/slots/0?action=erase",{})
            msg=[{"role":"system","content":pr["system"]},{"role":"user","content":s}]
            from trials import retry
            a,meta=retry(lambda:f.chat(prov,msg,CAP,f"long-{seed}-{kind}-{mode}",toolset=[],high=mode=="high",timeout=900))
            actual=meta["usage"]["prompt_tokens"]
            if local and kind=="full":
                expected=131072+pr["template_overhead"][str(mode=="high")]-pr["template_overhead"]["True"];assert actual==expected and meta["timings"].get("cache_n",0)==0
            row={"seed":seed,"provider":prov,"version":kind,"mode":mode,"actual_input":actual,"selected_ids":selected,"selection_s":selection_s,
                 "answer":a["content"],"grade":score(a["content"],info["gold"]),"meta":meta,"request_sha256":f.sha(s),"finished":f.now()}
            f.put(p,row);records.append(row);print("Archive",seed,prov,kind,mode,actual,row["grade"]["titles"],row["grade"]["fields"],round(meta["time_s"],1),flush=True)
    f.put(OUT/("long-local.json" if local else "long-references.json"),{"runs":records})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("action",choices=("freeze","local","references"));a=p.parse_args()
    if a.action=="freeze":freeze()
    elif a.action=="local":
        with f.local_engine("long"):run(True)
    else:run(False)
