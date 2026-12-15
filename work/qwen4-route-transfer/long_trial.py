"""Cold 128K cross-document jobs and a separate repeated-prefix latency experiment."""
import argparse
import bisect
import gzip
import json
from pathlib import Path
import random
import time
import study as st
import assistant_runtime as agent
import request_grade
import scoring
import route_policy as rp
from run_long import tok
from workspace_tools import TOOLS

TARGET=131072
SEEDS=(983451,668227)

def noise(rng,i):
    name=rng.choice(("Amber Row","Mere Gate","Hearth Lane","Bay Tile","Orbit Room","Copper Walk","Reed House","Willow Rise","North Green","Elm Annex","Canal Court","Market Loft"))
    unit=rng.choice(("registration","print","booking","floor","shipment","field","storage","accounts","proofing","event","map"))
    first=rng.randrange(110,870);second=rng.randrange(5,69);place=rng.choice(("north","west","garden","upper","river","east"))
    status=rng.choice(("draft","withdrawn","submitted","approved","closed","provisional"))
    entries=(
      f"Correspondence {i}. The {unit} clerk at {name} marked item ZN-{first} as {status}. The earlier request for {second} places at the {place} desk remains on that branch's own books.",
      f"Minutes from {name}, item BQ-{i}. Members discussed the {unit} estimate of {first} units, including {second} for the {place} Annex. The chair recorded the decision as {status}.",
      f"Field note {i}, {name}. For the {unit} review, the {place} team checked {second} records against box Q-{first}. The copy in the review room was stamped {status}.",
      f"Inventory letter {i}. {name} originally entered {first} for the {unit} account. A later {status} note requested a change of {second}; the signatures belong to the {place} office.",
      f"Register {i} for {name}. A {status} design was filed for the {place} wall under {unit} record BX-{first}. Its caption identifies the group by number {second}.",
      f"Desk ticket MX-{i} from {name}. The {place} office copied a {status} calendar entry for the {unit} meeting, identifier {first}. Attendance in that entry is {second}.")
    return rng.choice(entries)

def build(project,case,seed,overhead):
    rng=random.Random(seed);files=dict(project["files"]);names=sorted(files)
    # Interleave bundles before, between and after the genuine document filenames.
    extra=["000_collection_notes.txt"]+[p+"-correspondence.txt" for p in names]
    for p in extra:assert p not in files
    originals=agent.assemble(case["question"],files,"think")[0]
    room=TARGET-overhead-len(tok.encode_ordinary(originals))-700
    weights=[.045]+[.91/max(1,len(names)-1)]*(len(names)-1)+[.045]
    index=0
    for path,weight in zip(extra,weights):
        lines=[];count=0;goal=int(room*weight)
        while count<goal:
            index+=1;line=noise(rng,index);count+=len(tok.encode_ordinary(line+"\n\n"));lines.append(line)
        files[path]="\n\n".join(lines)
    # Finish exact sizing with normal correspondence. Limit the final repeated filler to a single sentence's worth.
    def length():
        return len(tok.encode_ordinary(agent.assemble(case["question"],files,"think")[0]))+overhead
    dest=extra[-1];count=length()
    if count>TARGET:
        while count>TARGET:
            files[dest]=files[dest].rsplit("\n\n",1)[0];count=length()
    more=[]
    while TARGET-count>120:
        index+=1;line=noise(rng,index);more.append(line);count+=len(tok.encode_ordinary("\n\n"+line))
    if more:files[dest]+="\n\n"+"\n\n".join(more)
    n=TARGET-length()
    if n<0:
        files[dest]=files[dest].rsplit("\n\n",1)[0];n=TARGET-length()
    plain=files[dest]
    for _ in range(8):
        files[dest]=plain+" ok"*n
        gap=TARGET-length()
        if gap==0:break
        n+=gap
    assert length()==TARGET and 0<=n<250,(length(),n)
    text=agent.assemble(case["question"],files,"think")[0]
    places=[]
    for e in case["evidence"]:
        k=text.index(e["needle"],text.index("["+e["path"]+"]"))
        places.append({"file":e["path"],"fraction":round((overhead+len(tok.encode_ordinary(text[:k])))/TARGET,4)})
    return files,{"seed":seed,"noise_entries":index,"padding_tokens":n,"evidence_positions":places,"raw_input_expected":TARGET,"input_sha256":agent.digest(text)}

def controls():
    out=st.OUT/"long-design.json"
    if out.exists():raise FileExistsError(out)
    st.put(out,{"frozen_utc":st.now(),"script_hash":st.filehash(Path(__file__)),"seeds":SEEDS,
        "case_selection":"First primary project by name for each author, evidence job. The visible documents were independently authored. New synthetic natural-language correspondence supplies background and lexical near-matches. Schema-free retrieval reads the complete collection without gold. The two diagnostic jobs reuse primary questions at a new length.",
        "arms":"full high, focused high, and actual primary winner among model and cheap selectors. Each receives the same available evidence, tools and user request. Maximum 700 seconds for a long job. Size first full-high work prompt to exactly 131072 real native input tokens via a measured chat/tool-template offset. A valid comparison requires clean slots and recorded prompt usage. Count selector time and retrieval time. Keep malformed answers, timeouts and conflicting evidence as failures.",
        "cache_probe":"Three 8192-token two-turn document pairs. Compare the identical second question after a slot reset and after an earlier question sharing its document prefix. Alternate order. Report prime cost and measured cached-token counts."})

def sample_cache(client):
    rows=[]
    for i in range(3):
        rng=random.Random(4116+i);lines=[noise(rng,j+1) for j in range(225)]
        label=("LARK","FENNEL","INDIGO")[i];system="Read the supplied reference and answer in one word."
        def message(q):
            doc=tok.decode(tok.encode_ordinary("\n".join(lines))[:8060])
            return [{"role":"system","content":system},{"role":"user","content":doc+"\nControl record. Folder tag "+label+", floor code JUNO.\n"+q}]
        prime=message("Which floor code is recorded?");follow=message("Which folder tag is recorded?")
        for kind in (("warm","cold") if i%2==0 else ("cold","warm")):
            client.reset();setup=None
            if kind=="warm":
                _,setup=client.chat(prime,[],False,24,120)
            ans,metrics=client.chat(follow,[],False,24,120)
            rows.append({"pair":i,"kind":kind,"answer":ans["content"],"correct":scoring.norm(scoring.scalar_text(ans["content"])).rstrip(".")==label.lower(),
                         "prime":setup,"metrics":metrics})
    return rows

def run():
    st.validated();assert st.get(st.OUT/"long-design.json")["script_hash"]==st.filehash(Path(__file__))
    primary=st.get(st.OUT/"primary-scorecard.json")
    selector=primary["selector_winner"];rows=[]
    authors=sorted({a for a,_,_ in st.items()});loc=st.HERE/"long";loc.mkdir(exist_ok=True)
    with st.laboratory("long-transfer") as client,st.telemetry("long-transfer"):
        for i,author in enumerate(authors):
            a,p,c=min((r for r in st.items() if r[0]==author and r[1]["split"]=="primary" and r[2]["type"]=="evidence"),key=lambda r:r[1]["name"])
            stub={"calibration.txt":"Ordinary paper label."}
            probe,_=agent.assemble(c["question"],stub,"think");client.reset()
            _,m=client.chat([{"role":"system","content":agent.SYSTEM},{"role":"user","content":probe}],TOOLS,True,1,45)
            offset=m["usage"]["prompt_tokens"]-len(tok.encode_ordinary(probe))
            files,record=build(p,c,SEEDS[i],offset)
            archive=loc/(p["name"]+".json.gz")
            archive.write_bytes(gzip.compress(json.dumps(files,ensure_ascii=False).encode(),mtime=0))
            st.put(loc/(p["name"]+"-record.json"),{**record,"source_archive_sha256":st.filehash(archive),"template_offset":offset})
            order=["think","focus",selector] if i==0 else [selector,"focus","think"]
            for arm in order:
                dst=loc/p["name"]/arm/"receipt.json"
                if dst.exists():rows.append(st.get(dst));continue
                client.reset();usr=scoring.User(c.get("clarification"));epoch=time.time()
                run=agent.run(client,c["question"],files,arm,dst.parent/"project",usr,max_seconds=700)
                run["grade"]=scoring.grade(run,c,usr.events);run["request_grade"]=request_grade.corrected(run,c)
                run.update(job=st.key(p,c),sources=record,start_epoch=epoch,user_events=usr.events,arm=arm)
                del run["shown"]
                if arm=="think":
                    assert run["calls"][0]["usage"]["prompt_tokens"]==TARGET,run["calls"][0]["usage"]
                st.put(dst,run);rows.append(run)
                print("128K",p["name"],arm,"pass",int(run["request_grade"]["pass"]),"wall",round(run["wall_s"],1),flush=True)
        cache=sample_cache(client)
    st.put(st.OUT/"long-results.json",{"trials":rows,"prefix_probe":cache,"utc":st.now()})

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("lock","run"));step=p.parse_args().stage
    controls() if step=="lock" else run()
