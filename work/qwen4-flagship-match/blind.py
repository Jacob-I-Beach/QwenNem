"""Produce auditable outcomes and a blinded review of project answers; no model calls."""
from collections import Counter
import hashlib,json,re,secrets,sys
from grade import grade
from projects import HERE,OUT
from run import read,put,sha
from grade_code import Grader
def canonical(raw):return json.dumps(raw,sort_keys=True,ensure_ascii=False,separators=(",",":"))
def normalize_native(r):
    # The prior Desktop study stores actual tool receipts. Present them through the common grader.
    return r
def make():
    cases={v["id"]:v for v in read(HERE/"sealed/cases.json")}
    dst=HERE/"blind";dst.mkdir(exist_ok=True)
    f=dst/"salt.txt"
    if not f.exists():f.write_text(secrets.token_hex(30),encoding="ascii")
    salt=f.read_text();cards=[];scores={};mapping={};grader=Grader()
    cache=read(dst/"mechanical-cache.json") if (dst/"mechanical-cache.json").exists() else {}
    for path in sorted((HERE/"runs").glob("*/*/*.json")):
        if path.parents[1].name in ("public_math","headroom"):continue
        r=read(path)
        if r.get("id") not in cases:continue
        c=cases[r["id"]];key=sha(salt+path.relative_to(HERE).as_posix())[:10].upper()
        mapping[key]={"condition":r["condition"],"arm":r["arm"],"id":c["id"],"source":path.relative_to(HERE).as_posix()}
        stamp=sha(path.read_bytes())
        if key in cache and cache[key]["sha256"]==stamp:s=cache[key]["score"]
        else:s=grade(c,r,grader);cache[key]={"sha256":stamp,"score":s}
        scores[key]=s
        cards.append({"ticket":key,"case":c["id"],"kind":c["kind"],"user":c["turns"],"gold":{k:v for k,v in c["gold"].items() if k not in ("public","hidden")},
          "reply":r["phase_replies"],"stop":r["stop"],"proposed":r.get("terminal"),"received_evidence":s["evidence"],
          "touched":s["changes"],"scope":s["scope"],"details":s["details"],
          "mechanical":{k:s[k] for k in ("substantive","format_or_delivery","evidence","scope","complete")}})
    cards.sort(key=lambda x:x["ticket"]);put(dst/"packet.json",cards);put(dst/"key.json",mapping);put(dst/"mechanical.json",scores);put(dst/"mechanical-cache.json",cache)
    print("Scored",len(cards),"receipts. Review packet hides model and arm.")
if __name__=="__main__":make()
