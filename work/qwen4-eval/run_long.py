"""Three linked dossiers at separated depths, with a short all-evidence control."""
from pathlib import Path
import base64
import gzip
import hashlib
import json
import random
import re
import sys
import time

from run_public import BASE, DATA, HERE, call
import requests

ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"work/qwen4-live/tokenizer-check"))
sys.path.insert(0,str(HERE/"deps"))
import tiktoken

def vocabulary():
    path=ROOT/"work/qwen4-context/tiktoken.model"
    if not path.exists():
        path=DATA/"tiktoken.model"
    if not path.exists():
        url="https://huggingface.co/Qwen/Qwen4-35B-A3B/resolve/e45bb9529f2e6c3f4c2c91984926a3e1619f296d/tiktoken.model"
        response=requests.get(url,timeout=45);response.raise_for_status();path.write_bytes(response.content)
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!="0962a705e31bbe4a227efd28017240ad97378a5aeb16ea0fa0b818048dda7315":raise ValueError("Tokenizer checksum mismatch")
    ranks={base64.b64decode(word):int(rank) for word,rank in (line.split() for line in raw.splitlines() if line)}
    pattern=r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?[\p{L}\p{M}]+|\p{N}| ?[^\s\p{L}\p{M}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+"
    return tiktoken.Encoding(name="qwen4-ordinary",pat_str=pattern,mergeable_ranks=ranks,special_tokens={})
tok=vocabulary()
SYSTEM="You are an editor of fictional municipal records. Read the supplied text carefully and answer in English. Use only the information in the request."

# Fractions denote placements in a common, otherwise irrelevant municipal record.
CASES=[
    ("Amber Sluice","D-729","W-431","T-468","L-557","R-816","S-683","P-192","G-748",
     "Keira Vale",347,34,19,12,28,(.023,.865,.261,.651,.131,.935)),
    ("Juniper Arcade","D-513","W-927","T-295","L-386","R-142","S-414","P-870","G-356",
     "Omar Chen",516,48,31,17,37,(.912,.057,.734,.197,.584,.425)),
    ("Violet Terrace","D-842","W-618","T-713","L-492","R-605","S-934","P-321","G-287",
     "Mira Sol",429,22,41,16,52,(.463,.969,.084,.808,.344,.627)),
]
QUESTION="""At the decision day specified in each directory entry, resolve Amber Sluice, Juniper Arcade, and Violet Terrace using only the record. The latest SIGNED amendment on or before that day overrides the base allocation. Drafts and later amendments have no authority. Available units equal inspected minus quarantined minus already committed. Count complete crates and round down. Resolve the duty lead through the roster.
Return only JSON with a "cases" array. For each project give "project", governing "amendment" record ID, "lot", "lead", integer "crates", and "sources", an array of the six IDs for directory, base order, governing amendment, stock, packing and roster. Read the identifiers exactly.
End of request."""

def records():
    entries=[];gold={}
    for ix,c in enumerate(CASES):
        project,d,order,change,lot,role,stock,pack,roster,lead,ins,quar,held,per,cut,pos=c
        branch=318+ix*143
        effective=cut-3
        lines=[
            f"[{d}] Public directory. The project called {project} uses order {order}. Its decision cutoff is day {cut}.",
            f"[{order}] Base order. The initial lot is B-{branch}. Amendments to this order take effect by signature date; use the last signed entry effective at the directory cutoff.",
            f"[{change}] Amendment register. Order {order}; status SIGNED; effective day {effective}. Replacement lot {lot}. Duty post {role}.",
            f"[{stock}] Inventory ledger. Lot {lot} has {ins} inspected units, {quar} quarantined, and {held} already committed. Apply packing rule {pack}.",
            f"[{pack}] Packing circular. A complete crate under this rule contains {per} units. Ignore incomplete crates.",
            f"[{roster}] Duty roster. Post {role} is held by {lead} during the entire reporting period."
        ]
        entries.extend(zip(pos,lines))
        for jump,status,day in ((1,"SIGNED",cut-12),(2,"DRAFT",cut-1),(3,"SIGNED",cut+4)):
            entries.append((((.18+ix*.263+jump*.177)%0.92)+.025,
                f"[Z-{branch+jump}] Amendment register. Order {order}; status {status}; effective day {day}. Replacement lot X-{branch+jump}. Duty post F-{branch+jump}."))
        entries.append((.11+ix*.29,f"[N-{branch}] Inventory ledger. Lot X-{branch+2} has {ins+27} inspected units, 1 quarantined and 0 already committed. Apply packing rule ALT-{branch}."))
        gold[project]={"amendment":change,"lot":lot,"lead":lead,"crates":(ins-quar-held)//per,
                       "sources":[d,order,change,stock,pack,roster]}
    return sorted(entries),gold

def background():
    rng=random.Random(517092)
    protected="\n".join(text for _,text in records()[0])
    banks={}
    for prefix in "DWTLRSPGZN":
        used=set(re.findall(r"\b"+prefix+r"-(\d{3})\b",protected))
        bank=[f"{prefix}-{n}" for n in range(100,1000) if str(n) not in used]
        rng.shuffle(bank);banks[prefix]=bank
    rows=[]
    colors=["Amber","Juniper","Violet","Willow","Hazel","Sable","Alder","Ivory","Cedar","Silver","Ochre","Cobalt","Linden","Laurel","Copper","Rowan"]
    places=["Spur","Bridge","Walk","Landing","Depot","Arcade","Drive","Slade","Grove","Sluice","Court","Crescent","Terrace","Meadow"]
    for n in range(740):
        d,w,t,l,r,s,p,g,z,k=[banks[x].pop() for x in "DWTLRSPGZN"]
        site=f"{rng.choice(colors)} {rng.choice(places)}, district {n+1}"
        if any(v[0] in site for v in CASES):site="Brook Field, district "+str(n+1)
        cutoff=rng.randrange(20,65)
        rows.extend([
            f"[{d}] Public directory. The project called {site} uses order {w}. Its decision cutoff is day {cutoff}.",
            f"[{w}] Base order. The initial lot is B-{1000+n}. The last signed amendment in force at cutoff governs allocation.",
            f"[{t}] Amendment register. Order {w}; status SIGNED; effective day {cutoff-2}. Replacement lot {l}. Duty post {r}.",
            f"[{s}] Inventory ledger. Lot {l} has {rng.randrange(180,600)} inspected units, {rng.randrange(3,47)} quarantined, and {rng.randrange(3,50)} already committed. Apply packing rule {p}.",
            f"[{p}] Packing circular. A complete crate under this rule contains {rng.randrange(5,24)} units. Ignore incomplete crates.",
            f"[{g}] Duty roster. Post {r} is held by {rng.choice(['Nora','Kai','Lane','Ari','Alma','Ivor'])} {rng.choice(['West','Osei','Feng','Marin','Bell','Fenn'])} during the entire reporting period.",
            f"[{z}] Amendment register. Order {w}; status DRAFT; effective day {cutoff-1}. Replacement lot X-{1000+n}. Duty post F-{1000+n}.",
            f"[{k}] Audit. The unsigned proposal for order {w} remains in the register for historical review."
        ])
    rng.shuffle(rows)
    return "\n".join(rows)

def index_records(document,question):
    # Index and traverse public textual IDs. The answer key is never an input.
    rows=[line for line in document.splitlines() if re.match(r"^\[[A-Z]-\d{3}\]",line)]
    mentioned=set()
    for i,line in enumerate(rows):
        alias=re.search(r"project called (.+?) uses order",line)
        if alias and alias[1].casefold() in question.casefold():mentioned.add(i)
    ids=[set(re.findall(r"\b[A-Z]-\d+\b",line)) for line in rows]
    picked=set(mentioned)
    for _ in range(6):
        keys=set().union(*(ids[i] for i in picked)) if picked else set()
        expanded={i for i,links in enumerate(ids) if links&keys}
        if expanded<=picked:break
        picked|=expanded
    return [rows[i] for i in sorted(picked)],len(rows)

def build(overhead=None):
    entries,gold=records()
    if overhead is None:return "Notebook:\n"+"\n".join(t for _,t in entries)+"\n\n"+QUESTION, gold
    ids=tok.encode_ordinary(background())
    overhead_text="\n".join(t for _,t in entries)+"\n"+QUESTION
    budget=131072-overhead-len(tok.encode_ordinary(overhead_text))-180
    parts=["Notebook:"];start=0
    for fraction,line in entries:
        end=int(budget*fraction)
        parts.extend([tok.decode(ids[start:end]),line]);start=end
    parts.append(tok.decode(ids[start:budget]));base="\n".join(parts)
    def fmt(n):return base+"\nPagination checks:"+" ok"*n+"\n\n"+QUESTION
    pad=131072-overhead-len(tok.encode_ordinary(fmt(0)))
    for _ in range(5):
        prompt=fmt(pad);drift=131072-overhead-len(tok.encode_ordinary(prompt))
        if drift==0:return prompt,gold
        pad+=drift
        if pad<0:raise ValueError("Invalid padding")
    raise ValueError("Unable to size prompt")

def score(answer,gold):
    cases={}
    for m in re.finditer(r"\{",answer):
        try:
            data=json.JSONDecoder().raw_decode(answer[m.start():])[0]
            if "cases" in data:
                cases={c["project"]:c for c in data["cases"]}
        except (ValueError,TypeError,KeyError,IndexError):continue
    out={}
    for name,w in gold.items():
        actual=cases.get(name,{})
        fields={k:actual.get(k)==w[k] for k in ("amendment","lot","lead","crates")}
        evidence=actual.get("sources",[])
        exact=isinstance(evidence,list) and len(evidence)==6 and set(evidence)==set(w["sources"])
        out[name]={"fields":fields,"sources_correct":len(set(evidence)&set(w["sources"])) if isinstance(evidence,list) else 0,
                   "exact_evidence":exact,"strict_pass":all(fields.values()) and exact}
    return out

def main():
    s=requests.Session();s.trust_env=False
    assert s.get(BASE+"/v1/models",timeout=5).json()["data"][0]["meta"]["n_ctx"]>=135168
    p=DATA/"long-results.jsonl"
    existing={(r["format"],r["thinking"]) for r in (json.loads(l) for l in p.read_text(encoding="utf-8").splitlines())} if p.exists() else set()
    for fmt,on in [("indexed",True),("indexed",False),("128k",False),("128k",True)]:
        if (fmt,on) in existing:continue
        def msgs(text):return [{"role":"system","content":SYSTEM},{"role":"user","content":text}]
        offset=None
        if fmt=="128k":
            pilot="Notebook:\nReply with the word Ready.\nEnd of request."
            probe=call(msgs(pilot),on,cap=64,budget=24)
            offset=probe["usage"]["prompt_tokens"]-len(tok.encode_ordinary(pilot))
        evidence_meta={}
        if fmt=="indexed":
            full,gold=build(55)
            start=time.perf_counter()
            extracted,available=index_records(full,QUESTION)
            elapsed=time.perf_counter()-start
            prompt="Notebook:\n"+"\n".join(extracted)+"\n\n"+QUESTION
            evidence_meta={"indexed_record_count":available,"selected_record_count":len(extracted),"index_and_lookup_seconds":round(elapsed,4)}
        else:prompt,gold=build(offset)
        print("Start",fmt,"thinking",on,"sizing offset",offset,flush=True)
        rec=call(msgs(prompt),on,cap=3584,budget=2304)
        if fmt=="128k" and rec["usage"]["prompt_tokens"]!=131072:raise ValueError(f"Actual template length {rec['usage']}")
        rec.update({"format":fmt,"thinking":on,"prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest(),"score":score(rec["answer"],gold),**evidence_meta})
        with p.open("a",encoding="utf-8") as f:f.write(json.dumps(rec,ensure_ascii=False)+"\n")
        (DATA/f"dossier-{fmt}-{'on' if on else 'off'}.txt.gz").write_bytes(gzip.compress(prompt.encode(),mtime=0))
        print("Done",fmt,on,rec['usage'],round(rec['wall_s']),[v['strict_pass'] for v in rec['score'].values()],flush=True)
    (DATA/"dossier-key.json").write_text(json.dumps(records()[1],indent=2),encoding="utf-8")

if __name__=="__main__":main()
