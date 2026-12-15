"""Keep the first campaign intact before reusing the same workspace path for the clean repeat."""
from datetime import datetime
from pathlib import Path
import shutil
from common import HERE,LAB,get,put,sha
from study_design import validate,verify_run

def epoch(s):return datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()

def main():
    plan=validate()
    check=get(LAB/"answers/014-continue.json")
    assert check.get("ok") and check["result"]["completed"]==48
    report=get(HERE/"game-observation.json")
    cutoff=epoch(report["game_confirmed_present_utc"]); absent=epoch(report["observed_at_utc"])
    archive=(HERE/"campaigns/game-mixed").resolve()
    assert archive.parent.parent==HERE.resolve() and not archive.exists()
    archive.mkdir(parents=True)
    evidence=[]
    for item in plan["order"]:
        r=get(HERE/"runs"/(item["trial"]+".json"));verify_run(r,item)
        bracket=("process present" if r["frozen_at"]<=cutoff else
                 "after absence confirmed" if r["start"]>=absent else "exit interval overlaps or is unresolved")
        evidence.append({"trial":r["trial"],"case":r["case"],"arm":r["arm"],"start":r["start"],"elapsed_s":r["elapsed_s"],
                         "terminal":r["terminal"].get("stopReason"),"process_observation":bracket})
    put(archive/"game-timing.json",{"observation":report,"trials":evidence,"use":"Historical mixed-load campaign; excluded from primary clean results."})
    methods=archive/"methods";methods.mkdir()
    for n in plan["inputs"]:
        if "/" not in n:shutil.copyfile(HERE/n,methods/n)
    for n in ("runs","lab","grading","invalid","amendments","lock.json"):
        src=(HERE/n).resolve();dst=(archive/n).resolve()
        assert src.parent==HERE.resolve() and dst.parent==archive and not dst.exists()
        src.rename(dst)
    print("Archived all 48 first-pass receipts.",{k:sum(x["process_observation"]==k for x in evidence) for k in sorted({x["process_observation"] for x in evidence})})

if __name__=="__main__":main()
