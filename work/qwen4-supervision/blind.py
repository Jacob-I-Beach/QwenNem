"""Keep treatment names out of the review of natural-language equivalents."""
import json
from pathlib import Path
import secrets
from curriculum import HERE,OUT,put,rows
from analysis_tables import ARMS
from grading import grade
from evidence import evidence
from transfer import reserve

def design():
    path=HERE/"blind-key.json"
    if not path.exists():
        rnd=secrets.SystemRandom();names=[f["family"]+"-"+str(i) for f in reserve() for i in (1,2)]
        pairs=[(n,a) for n in names for a in ARMS];rnd.shuffle(pairs)
        put(path,{"R"+str(101+i):{"id":n,"arm":a} for i,(n,a) in enumerate(pairs)})
    return json.loads(path.read_text(encoding="utf8"))
def packet():
    key=design();out=[]
    for code,d in key.items():
        p=HERE/"runs"/d["arm"]/(d["id"]+".json")
        if not p.is_file():continue
        r=json.loads(p.read_text(encoding="utf8"));s=grade(r)
        mutators={"write_file","edit","replace","save_note","save_memory"}
        operations={e["id"]:e for e in r["trace"] if e["event"]=="call" and e["name"].split("__")[-1] in mutators}
        writes=[{"tool":operations[e["id"]]["name"],"arguments":operations[e["id"]]["args"],"result":e.get("result")}
                for e in r["trace"] if e["event"]=="tool" and e.get("id") in operations]
        out.append({"code":code,"case":d["id"],"reply":r["reply"],"changed":r["changed"],
                    "saved":{k:r["after"][k]["text"] for k in r["changed"] if k in r["after"]},
                    "visible_source_results":[x["text"] for x in evidence(r)],"write_receipts_including_transient":writes,"timeout":r["timeout"],
                    "mechanical":{"substantive":s["substantive"],"evidence":s["evidence"],"scope":s["scope"],"delivery_format":s["delivery_format"]}})
    put(HERE/"blind-packet.json",out)
    print("Blinded",len(out),"project responses.")
if __name__=="__main__":packet()
