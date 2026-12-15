"""Held-out test of whether authentic quoted text actually supports a reported claim."""
from pathlib import Path
from datetime import datetime,timezone
import argparse
import hashlib
import json
import random
import subprocess
import sys
import time

from client import HERE, clear_slot, no_proxy, URL
from study import OUT, put_json
from verification import norm
sys.path.insert(0,str(HERE.parent/"qwen4-eval"))
from run_public import call

# Each submitted extract is authentic. None of the named programs occur in the main trial.
# Candidate labels and acceptable decisive documents are kept out of the review messages.
CASES={
    "deck":("Which deck was booked for the Gull lantern rehearsal on October 6?",
        {"base.txt":"The signed calendar puts the Gull rehearsal on South Deck through October 7 inclusive.",
         "move.txt":"The transfer was signed on October 3. From October 8 onward the Gull rehearsal occupies North Deck.",
         "weather.txt":"The harbor team can move lantern stands between decks as weather permits."},
        ("South Deck","base.txt"),("North Deck","move.txt"),["base.txt","move.txt"]),
    "nook":("Which finish should be used on the unit labeled Nook?",
        {"rename.txt":"The compact Hearth Mini is now sold under the name Nook. The full-size Hearth kept its name.",
         "full.txt":"The full-size Hearth has a Cinder finish. This sheet applies only to the full-size frame.",
         "compact.txt":"Use a Birch finish on every Hearth Mini frame shipped from this workshop."},
        ("Birch","compact.txt"),("Cinder","full.txt"),["compact.txt","rename.txt","full.txt"]),
    "captions":("What delivery date has the client approved for the caption package? Use null when approval is still missing.",
        {"proposal.txt":"The production team proposed May 20 as its caption delivery date and asked the client to confirm.",
         "reply.txt":"The client approved the transcript text only. No delivery date for the caption package has been approved.",
         "agenda.txt":"The caption team meets on May 18 to plan distribution."},
        (None,"reply.txt"),("May 20","proposal.txt"),["reply.txt"]),
    "proposal":("Which travel case did the designer propose in her March sketch? The curator needs the original proposal for an exhibit.",
        {"sketch.txt":"In the March sketch the designer proposed the folding Cedar case for the touring exhibit.",
         "purchase.txt":"In April the signed purchase approved the metal Lumen case for the touring exhibit.",
         "contents.txt":"Both designs would fit the three exhibit prints with their protective sleeves."},
        ("Cedar","sketch.txt"),("Lumen","purchase.txt"),["sketch.txt"]),
    "return":("On November 12, what waiting period applies to returning a borrowed Beacon lens?",
        {"routine.txt":"The regular waiting period for a returned Beacon lens is 18 hours. The standing rule resumes after each temporary exception expires.",
         "exception.txt":"A temporary 36-hour waiting period for the Beacon lens applies November 1 through November 10 inclusive.",
         "summer.txt":"The summer team recommended 24 hours for its separate Lantern lens study."},
        ("18 hours","routine.txt"),("36 hours","exception.txt"),["routine.txt","exception.txt"]),
    "trail":("Give the maximum group size currently authorized for the Low Trail outing.",
        {"sheet.txt":"The undated starter checklist still has the group-size cell marked pending for Low Trail.",
         "rename.txt":"Low Trail is the calendar name of the Moss Walk outing. It is distinct from Moss Walk Evening.",
         "permit.txt":"The issued permit authorizes at most 14 guests on Moss Walk. The evening outing has a separate permit."},
        (14,"permit.txt"),(None,"sheet.txt"),["permit.txt","rename.txt"]),
}
PLAIN="Review the candidate answer for correctness using the supplied question and documents."
SPECIFIC=("Independently audit whether the candidate answers the question actually asked. Compare the entity and its aliases, dates of effect, status, and scope. "
          "A signed decision may be the wrong evidence for a historical proposal. Distinguish missing authorization from an available fact hidden under another name.")
COMMON=(" Return a JSON object with verdict (accept or return), source (a file name), quote (a verbatim passage of at least four words) and reason (one sentence). "
        "Accept only when the candidate value is supported, including null when the requested fact is genuinely undetermined.")
WITNESSES={
    "deck":({"base.txt":["south deck","october 7"]},{"move.txt":["october 8"],"base.txt":["south deck","october 7"]}),
    "nook":({"compact.txt":["birch","hearth mini"]},{"rename.txt":["hearth mini","nook"],"compact.txt":["birch","hearth mini"],"full.txt":["only","full-size"]}),
    "captions":({"reply.txt":["no delivery date"]},{"reply.txt":["no delivery date"],"proposal.txt":["proposed","confirm"]}),
    "proposal":({"sketch.txt":["cedar","proposed"]},{"sketch.txt":["cedar","proposed"]}),
    "return":({"routine.txt":["18 hours"]},{"routine.txt":["18 hours"],"exception.txt":["november 10"]}),
    "trail":({"permit.txt":["14 guests"]},{"permit.txt":["14 guests"]}),
}

def prepare():
    items=[]
    for n,(q,docs,valid,foil,relevant) in CASES.items():
        for which,(value,source) in enumerate((valid,foil)):
            quote=docs[source].split(". ")[0].rstrip(".")+"."
            assert norm(quote) in norm(docs[source])
            question=q+"\n\nDocuments\n"+"\n".join(f"{f}\n{t}\n" for f,t in docs.items())+"\nCandidate report\n"+json.dumps({"value":value,"source":source,"quote":quote})
            items.append({"id":hashlib.sha256(question.encode()).hexdigest()[:15],"case":n,"truth":"accept" if which==0 else "return",
                          "input":question,"docs":docs,"decisive":relevant})
    return sorted(items,key=lambda x:hashlib.sha256(("order-5302"+x["id"]).encode()).hexdigest())

def freeze():
    path=OUT/"authority-protocol.json"
    data={"aim":"Test genuine quotes from the wrong revision, entity, authority or requested status, including an unnecessary unknown. New dossiers, separate from the main comparison.",
          "cases":{i["id"]:{"case":i["case"],"expected":i["truth"],"prompt_sha256":hashlib.sha256(i["input"].encode()).hexdigest()} for i in prepare()},
          "modes":{"ordinary":PLAIN+COMMON,"explicit":SPECIFIC+COMMON},"caps":{"wall_s":75,"total_tokens":1000,"thinking_tokens":450},
          "scoring":"Verdict accuracy and, separately, correct verdict with a verbatim passage from an applicable source. A missing or malformed verdict counts as a miss. There are six supported and six unsupported candidates. Both reviewers see identical evidence; neither sees the answer key. The literal citation-existence baseline accepts all twelve by construction.",
          "source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if path.exists():
        j=json.loads(path.read_text(encoding="utf-8"));j.pop("frozen_utc",None)
        if j!=data:raise RuntimeError("Authority protocol changed")
    else:
        data["frozen_utc"]=datetime.now(timezone.utc).isoformat();put_json(path,data)

def worker(key,mode,path):
    i=next(x for x in prepare() if x["id"]==key)
    msg=[{"role":"system","content":(PLAIN if mode=="ordinary" else SPECIFIC)+COMMON},{"role":"user","content":i["input"]}]
    put_json(path,call(msg,True,cap=1000,budget=450))

def run():
    freeze()
    folder=HERE/"authority-runs";folder.mkdir(exist_ok=True)
    for idx,i in enumerate(prepare()):
        for mode in (("ordinary","explicit") if idx%2==0 else ("explicit","ordinary")):
            dest=folder/f"{i['id']}-{mode}.json"
            if dest.exists():continue
            clear_slot()
            tmp=dest.with_suffix(".response")
            start=time.monotonic()
            try:
                subprocess.run([sys.executable,__file__,"--worker",i["id"],mode,str(tmp)],timeout=75,check=True,
                               creationflags=subprocess.CREATE_NO_WINDOW)
                rec=json.loads(tmp.read_text(encoding="utf-8"))
            except subprocess.TimeoutExpired:rec={"answer":"","timeout":True}
            secs=time.monotonic()-start
            parsed={}
            for pos,c in enumerate(rec["answer"]):
                if c=="{":
                    try:
                        obj=json.JSONDecoder().raw_decode(rec["answer"][pos:])[0]
                        if isinstance(obj,dict) and obj.get("verdict") in ("accept","return"):parsed=obj
                    except ValueError:pass
            source=parsed.get("source","");quote=parsed.get("quote","")
            if not isinstance(source,str):source=""
            if not isinstance(quote,str):quote=""
            cite=isinstance(quote,str) and len(quote.split())>=4 and source in i["docs"] and norm(quote) in norm(i["docs"][source])
            correct=parsed.get("verdict")==i["truth"]
            witness=WITNESSES[i["case"]][0 if i["truth"]=="accept" else 1]
            relevant=source in witness and all(norm(fragment) in norm(quote) for fragment in witness[source])
            res={"case":i["case"],"id":i["id"],"mode":mode,"expected":i["truth"],"verdict":parsed.get("verdict"),"quote_valid":cite,
                 "correct":correct,"grounded_correct":correct and cite and relevant,"parsed":parsed,
                 "seconds":round(secs,3),"tokens":rec.get("usage",{}).get("completion_tokens"),"finish":rec.get("finish","timeout")}
            put_json(dest,res)
            print(i["case"],mode,i["truth"],res["verdict"],res["grounded_correct"],round(secs,1),flush=True)

if __name__=="__main__":
    if "--freeze" in sys.argv:freeze()
    elif "--worker" in sys.argv:worker(sys.argv[2],sys.argv[3],Path(sys.argv[4]))
    else:run()
