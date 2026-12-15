"""Fresh contract invariants computed from public examples. Never sent to the main trial."""
import json
import hashlib
from pathlib import Path
import sys
from datetime import datetime,timezone

from fixtures import CODING, checks, public_case
from study import LAB, OUT, put_json
from validate import REFS
from verification import Checks

def probes(name):
    items=[]
    def add(label,args,want):
        items.append({"property":label,"args":args,"want":want})
    for row in public_case(name)["examples"]:
        args=row["args"];expected=row["want"]
        if name=="overlap":
            left,right,records=args
            add("Bookings wholly outside the shift add no occupancy",[left,right,records+[[right+23,right+29,"occupied"]]],expected)
            add("Outside bookings and repeated visits leave the union unchanged",[left,right,records+[[left-17,left-9,"turnaround"]]+records],expected)
            add("Relabeling every time by the same offset leaves duration unchanged",
                [left+157,right+157,[[a+157,b+157,k] for a,b,k in records]],expected)
        elif name=="queue":
            original,limit=args
            renamed={k:["relay/"+x for x in v] for k,v in original.items()}
            want=["relay/"+x for x in expected]
            doubled={k:[x for job in v for x in (job,job)] for k,v in renamed.items()}
            add("Adjacent copies consume no extra turns",[doubled,limit],want)
            if want:
                add("A shorter dispatch is a prefix",[renamed,max(0,len(want)-1)],want[:-1])
            add("An explicit empty lane is equivalent to a missing lane",
                [{k:renamed.get(k,[]) for k in ("render","preview","audio")},limit],want)
        elif name=="dial":
            modulus,messages=args
            shifted=[[t*11+101,k,(v+7)%modulus] for t,k,v in messages]
            add("Rotating the dial origin preserves travel",[modulus,shifted],expected)
            add("Dropped messages cannot replace an earlier accepted row",
                [modulus,shifted+[[t,"drop",(v+1)%modulus] for t,k,v in shifted]],expected)
            reverse_groups=sorted(shifted,key=lambda m:-m[0])
            add("Reordering different timestamps preserves travel",[modulus,reverse_groups],expected)
        else:
            durations,groups=args
            add("Changing time units preserves optimal cut positions",[[11*v for v in durations],groups],expected)
    if name=="chapters":
        for n,g in ((8,4),(13,2),(13,11)):
            add("All-zero ties use earliest nonempty boundaries",[[0]*n,g],list(range(1,g)))
        add("Every boundary is forced for singleton groups",[[2,9,0,0,3,7,3],7],list(range(1,7)))
    public={json.dumps(x["args"],sort_keys=True) for x in public_case(name)["examples"]}
    unique={}
    for c in items:
        k=json.dumps(c["args"],sort_keys=True)
        if k not in public:unique.setdefault(k,c)
    return list(unique.values())

def freeze():
    path=OUT/"property-protocol.json"
    design={"development":"The occupied-minutes case exposed the clipping bug before this addendum was written.",
        "transfer":"The queue, dial and chapters outcomes were not inspected when the probes were specified. These cases test transfer to different contracts.",
        "purpose":"Check whether new examples derived from stated invariants can flag bad submitted code that passed its visible example suite. No model repair is credited in this offline replay.",
        "cases":{n:probes(n) for n in CODING},"source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if path.exists():
        old=json.loads(path.read_text());old.pop("frozen_utc",None)
        if old!=design:raise RuntimeError("Property addendum changed")
    else:
        design["frozen_utc"]=datetime.now(timezone.utc).isoformat();put_json(path,design)
    return design

def main():
    design=freeze();grader=Checks();rows=[]
    for name in CODING:
        bank=probes(name)
        assert bank and grader.python.check(REFS[name],CODING[name]["method"],bank,preserve_inputs=True)["pass"]
        if "--freeze" in sys.argv:continue
        result=json.loads((LAB/name/"result.json").read_text(encoding="utf-8"))
        for arm,v in result["scores"].items():
            raw=LAB/name/"outbox"/arm/"solution.py"
            if not raw.exists():continue
            new=grader.python.check(raw.read_text(encoding="utf-8-sig"),CODING[name]["method"],bank,preserve_inputs=True)
            rows.append({"case":name,"arm":arm,"artifact_sha256":v["artifact_sha256"],"public_pass":v["public_pass"],
                         "hidden_correct":v["grade"]["pass"],"new_pass":new["pass"],"passed":new["passed"],"total":new["total"]})
    if "--freeze" not in sys.argv:put_json(OUT/"property-audit.json",rows)
    print("Contract probes",[(n,len(probes(n))) for n in CODING],flush=True)

if __name__=="__main__":main()
