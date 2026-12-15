"""Follow up the archive failures on four freshly seeded archives of the same format."""
import argparse
import gzip
import json
from pathlib import Path
from statistics import median
import time
import archive as ar
import content
import field as f
import verify_archive as va


SEEDS=(428673,609142,724839,857103)
ROOT=f.HERE/"ledger-followup"


def controls():
    rows=[
        '[RC-10001] Intake ledger. The collection "Oak Reel" uses authorization OR-33112. Its reporting cutoff is day 7.',
        '[RC-10002] Signed dispatch effective day 6. Authorization OR-33112 now uses counter "Room 2" and inventory batch BX-90001.',
        '[RC-10003] Inventory statement for batch BX-90001. Of 24 units received, 3 are defective and 5 are separately reserved. One complete kit requires 5 usable units.',
        '[RC-10004] Public-name dictionary. The counter formerly called "Room 2" is now listed as "Green Desk".',
        '[RC-10005] Personnel sheet for batch BX-90001. A duty coordinator may release it. The signed sheets contain no individual name for this batch.',
        '[RC-10006] Signed dispatch effective day 9. Authorization OR-33112 will use counter "Future" and inventory batch BX-90002.'
    ]
    expected={"approval":"RC-10002","counter":"Green Desk","kits":3,"releaser":None,"source_ids":["RC-10001","RC-10002","RC-10003","RC-10004","RC-10005"]}
    assert va.resolve("\n".join(reversed(rows)),["Oak Reel"])=={"Oak Reel":expected}
    cases={"missing_personnel":rows[:4]+rows[5:],"missing_dictionary":rows[:3]+rows[4:],
           "tied_signed_dispatch":rows+[rows[1].replace("RC-10002","RC-20002").replace("Room 2","Room 3")],
           "duplicate_id":rows+[rows[0]],"unknown_inventory_units":[s.replace("5 usable units","five usable units") for s in rows],
           "invalid_divisor":[s.replace("5 usable units","0 usable units") for s in rows],
           "wrong_authorization":[s.replace('as "Green Desk".','as "Green Desk". The directory entry pertains to authorization OR-99999.') for s in rows]}
    for name,values in cases.items():
        try:va.resolve("\n".join(values),["Oak Reel"])
        except va.Incomplete:continue
        raise AssertionError(name)
    return {"positive_reordering_future_instruction_and_explicit_unnamed":1,"abstention":list(cases)}


def freeze():
    dest=f.OUT/"ledger-protocol.json"
    if dest.exists():raise FileExistsError(dest)
    before=f.read(f.OUT/"long-protocol.json");manifest={}
    for seed in SEEDS:
        text,q,gold=ar.build(seed,131072,before["template_overhead"]["True"])
        assert set(gold)==set(ar.QUOTED.findall(q))
        manifest[str(seed)]=f.sha(text)
        ROOT.mkdir(exist_ok=True)
        (ROOT/(str(seed)+".txt.gz")).write_bytes(gzip.compress(text.encode(),mtime=0))
        f.put(ROOT/(str(seed)+".json"),{"question":q,"key":gold})
    f.put(dest,{"utc":f.now(),"status":"Diagnostic follow-up after seeing failures and the known archive grammar. Titles, identifiers and numeric records are fresh random draws using the same generator. No unseen domain or free-form transfer is claimed.",
        "code":{n:f.sha((f.HERE/n).read_bytes()) for n in ("ledger_trial.py","verify_archive.py")},"packets":manifest,
        "hypothesis":"An explicit interpreter of the published ledger types, with date comparisons, identifier and alias joins, integer arithmetic and provenance, can recover every requested field locally. A compressed Qwen-only read may omit a link or arithmetic step even when retrieval has collected the sources.",
        "arms":"Give both routes the same byte-identical original archive and titles. Baseline uses the existing neutral, high-thinking local Qwen after ID-and-alias retrieval. CPU route scans all source lines, returns values and the five original record IDs, and fails the query if required records are missing or ambiguous. The interpreter is specialized to this synthetic schema and receives no answer key. No LLM is involved in that route.",
        "controls":controls(),"metrics":"Match final whole object, every source ID, each all-correct collection and individual fields. Treat unsupported text format as an abstention. Report processing times on the desktop excluding generation of the fixture, and compare specialized and general work separately."})


def run():
    lock=f.read(f.OUT/"ledger-protocol.json")
    assert all(f.sha((f.HERE/n).read_bytes())==h for n,h in lock["code"].items())
    rows=[]
    with f.local_engine("ledger-followup"):
        for seed in SEEDS:
            stem=ROOT/str(seed);text=gzip.decompress(stem.with_suffix(".txt.gz").read_bytes()).decode()
            data=f.read(stem.with_suffix(".json"));q=data["question"];assert f.sha(text)==lock["packets"][str(seed)]
            titles=ar.QUOTED.findall(q)
            start=time.perf_counter();packet,ids,_=ar.retrieve(text,q,True);lookup=time.perf_counter()-start
            for method in (("cpu","qwen") if SEEDS.index(seed)%2==0 else ("qwen","cpu")):
                dst=ROOT/(str(seed)+"-"+method+"-receipt.json")
                if dst.exists():rows.append(f.read(dst));continue
                if method=="cpu":
                    times=[]
                    for _ in range(7):
                        start=time.perf_counter();obj=va.resolve(text,titles);times.append(time.perf_counter()-start)
                    answer=json.dumps(obj,ensure_ascii=False);first=times[0];wall=median(times);usage={}
                else:
                    f.ex.post(f.LAB,"/slots/0?action=erase",{})
                    messages=[{"role":"system","content":f.read(f.OUT/"long-protocol.json")["system"]},{"role":"user","content":packet}]
                    a,m=f.chat("qwen",messages,ar.CAP,"followup-archive-"+str(seed),toolset=[],high=True,timeout=300)
                    answer=a["content"] or "";first=m["first_visible_or_tool_s"]+lookup;wall=m["time_s"]+lookup;usage=m["usage"]
                key=data["key"]
                r={"seed":seed,"method":method,"text_sha256":f.sha(text),"answer":answer,"strict":ar.score(answer,key),
                   "content":content.archive_score(answer,key),"first_s":first,"wall_s":wall,"usage":usage,
                   "selected_ids":ids if method=="qwen" else None,"selected_s":lookup if method=="qwen" else None}
                f.put(dst,r);rows.append(r);print("Fresh ledger",seed,method,r["content"]["titles"],r["content"]["fields"],round(wall,2),flush=True)
        f.put(f.OUT/"ledger-results.json",{"runs":rows,"controls":controls(),"utc":f.now()})


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("freeze","run"))
    if p.parse_args().stage=="freeze":freeze()
    else:run()
