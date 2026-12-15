"""Two synthetic, independently seeded edit-room ledgers and a compact evidence control."""
from pathlib import Path
import gzip
import hashlib
import json
import random
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"qwen4-eval"))
from run_long import tok

SYSTEM="Read the film archive as its editor. Use the provided evidence and give the requested report."
SEEDS=(87101,39463)
DEPTHS=((.035,.89,.28,.76,.415),(.945,.12,.70,.215,.595),(.51,.855,.078,.635,.325))
SPEED={
    "code":"Write a Python module of at least 600 words of runnable code and docstrings to summarize a color-grading timeline, group adjacent equal labels, and export a fixed-column table. Begin directly with Python code.",
    "prose":"Write a detailed 800-word guide for a volunteer sound editor about organizing a film archive by reel, version, language and approval date. Include examples of actual handoffs.",
    "table":"List integers from 101 through 270, one line per integer, followed by its double and triple in the same row. Do not skip any row and start directly with the rows."
}
def compact_json(x):
    return json.dumps(x,sort_keys=True,separators=(",",":")).encode()

def rows(rng,ids,names):
    doc,order,authorization,reel,note,operator,roster,draft,expired,alternate=[f"{p}-{next(ids)}" for p in "FWTREVGPXZ"]
    label=next(names)
    deadline=rng.randint(26,75);total=rng.randint(143,610);held=rng.randint(5,35);damaged=rng.randint(2,22);size=rng.randint(6,21)
    name=rng.choice(["Alex","Suri","Jules","Noel","Harper","Sam","Ravi","Eli","Wren"])+" "+rng.choice(["Flores","Chen","Morel","Lane","Rao","Berg","Kato","Silva"])
    facts=[f"[{doc}] Title directory. {label} takes delivery order {order}; reporting closes on day {deadline}.",
           f"[{authorization}] Signed register, day {deadline-3}. Delivery order {order} assigns reel {reel} and duty badge {operator}.",
           f"[{note}] Reel inventory {reel}. {total} cuts logged; {held} on hold; {damaged} damaged. A packet has {size} eligible cuts.",
           f"[{roster}] Staffing. Badge {operator} is held by {name} throughout the reporting period.",
           f"[{order}] Delivery order. Use the latest signed entry at or before the directory cutoff, and count only complete packets."]
    decoys=[f"[{draft}] Draft register, day {deadline-1}. Delivery order {order} proposes reel {alternate} and badge V-010101; approval pending.",
            f"[{expired}] Signed register, day {deadline+2}. Delivery order {order} assigns reel {alternate} and badge V-020202."]
    gold={"reel":reel,"editor":name,"packets":(total-held-damaged)//size,"approval":authorization,"sources":[doc,order,authorization,note,roster]}
    return label,facts,decoys,gold

def generate(seed,template_overhead):
    rng=random.Random(seed)
    ids=iter(rng.sample(range(100000,999999),15000))
    adjectives=["Coral","Velvet","Amber","Copper","Indigo","Ivory","Moss","Cobalt","Ruby","Silver","Lunar","Tidal","Aster","Pale","Mica","Sable","Linen","Violet","Ochre","Cedar","Willow","Birch","Iron","Flint"]
    nouns=["Mirror","Arcade","Garden","Stair","Fox","Violin","Circle","Library","Orchard","Sparrow","Station","Harbor","Lantern","Compass","Valley","Mill","Window","River","Bridge","Island","Pond","Rain","Cove","Basin"]
    labels=[f"{a} {b}" for a in adjectives for b in nouns];rng.shuffle(labels);names=iter(labels)
    targets=[rows(rng,ids,names) for _ in range(3)]
    background=[]
    for _ in range(560):
        _,facts,decoys,_=rows(rng,ids,names);background.extend(facts+decoys)
    rng.shuffle(background)
    gold={title:values for title,_,_,values in targets}
    question=("At each title's directory cutoff, settle "+", ".join(gold)+". Use only the latest signed assignment already in effect. "
              "Eligible cuts equal logged cuts minus held and damaged cuts. For every title give reel, editor, complete packets (integer), "
              "approval (the governing signed record ID) and sources (the five record IDs for directory, order, governing signed record, inventory and roster). "
              "Return a single JSON object keyed by the exact title with those five fields.\nEnd of request.")
    entries=[]
    for i,(_,facts,decoys,_) in enumerate(targets):
        entries.extend(zip(DEPTHS[i],facts))
        entries.extend(zip((.145+.19*i,.95-.20*i),decoys))
    entries.sort()
    short="Delivery ledger\n"+"\n".join(t for _,t in entries)+"\n\n"+question
    source=tok.encode_ordinary("\n".join(background))
    target=131072-template_overhead
    allotment=target-len(tok.encode_ordinary(short))-140
    if len(source)<allotment:raise ValueError(f"Insufficient filler: {len(source)}, need {allotment}")
    chunks=["Delivery ledger"];at=0
    for frac,line in entries:
        end=round(allotment*frac);chunks.extend((tok.decode(source[at:end]),line));at=end
    chunks.append(tok.decode(source[at:allotment]));body="\n".join(chunks)
    def render(n):return body+"\nPagination marks:"+" ok"*n+"\n\n"+question
    pad=target-len(tok.encode_ordinary(render(0)))
    for _ in range(8):
        if pad<0:raise ValueError("Negative padding")
        long=render(pad);drift=target-len(tok.encode_ordinary(long))
        if not drift:break
        pad+=drift
    else:raise ValueError("Token alignment")
    return {"short":short,"long":long,"gold":gold}

def grade(answer,gold):
    result={}
    for match in re.finditer(r"\{",answer):
        try:obj=json.JSONDecoder().raw_decode(answer[match.start():])[0]
        except (ValueError,TypeError):continue
        if isinstance(obj,dict) and set(gold)&set(obj):result=obj;break
    grades={}
    for title,rule in gold.items():
        item=result.get(title,{});item=item if isinstance(item,dict) else {}
        fields={k:item.get(k)==v and type(item.get(k)) is type(v) for k,v in rule.items() if k!="sources"}
        src=item.get("sources");fields["sources"]=isinstance(src,list) and len(src)==len(rule["sources"]) and set(str(x) for x in src)==set(rule["sources"])
        grades[title]={"fields":fields,"all":all(fields.values())}
    return {"strict":sum(v["all"] for v in grades.values()),"out_of":len(gold),"fields":sum(sum(v["fields"].values()) for v in grades.values()),"field_total":5*len(gold),"by_title":grades}

def save(seed,packet,dest):
    dest.mkdir(parents=True,exist_ok=True)
    for kind in ("short","long"):
        (dest/f"{seed}-{kind}.txt.gz").write_bytes(gzip.compress(packet[kind].encode(),mtime=0))
    (dest/f"{seed}-key.json").write_bytes(compact_json(packet["gold"]))
    return {k:hashlib.sha256(packet[k].encode() if k!="gold" else compact_json(packet[k])).hexdigest() for k in packet}
