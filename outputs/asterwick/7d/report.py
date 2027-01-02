"""Generate the data for the offline viewer by replaying the measured fixtures."""
import csv
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from attention import smoke
from composition import survey_project
from continuity import demo, matrix
from replay import historical, recorded
from progress import demo as progress_demo
from test_journal import positive_controls


def read(name):
    return json.loads((HERE/name).read_bytes())


def dashboard():
    summary=read("assessment/audit.json")
    groups=summary["handoff"]["groups"]
    cost={}
    with (HERE/"research/scenarios.csv").open("r",encoding="utf-8",newline="") as f:
        for row in csv.DictReader(f):
            if (row["helper"],row["capacity"],row["tax"])!=("beta","5","1"):
                continue
            if row["stream"] in ("AACBADA","AACBBDB") and row["policy"] in ("eager","gated"):
                cost[row["policy"]+"_"+row["stream"][-3:]]=[int(row[k]) for k in ("cost","alpha","beta")]
    teaching=read("teaching/audit.json")
    learned=read("learning/results.json")
    return dict(journal=demo(),matrix=matrix(),equal_controls=positive_controls(),
                preserved=historical()["total"],first=historical(False)["total"],
                readback=survey_project(), statuses=smoke(), milestones=progress_demo(),
                replay=recorded(HERE/"example.json"), cost=cost,
                policies=read("research/summary.json")["gated"]["wins_ties_losses"]["all"],
                outcomes={k:sum(g[k] for g in groups.values())
                          for k in ("file_only","strict","allow_precheck","verified_creates","blocked")},
                mutations={k:[v[n]for n in ("false_accept","false_reject","review")]
                           for k,v in summary["mutations"]["rules"].items()},
                targets=summary["prospective"]["target"],
                sample=summary["prospective"]["selected"],
                lessons=teaching["replay"],
                transfer={k:v["passed"]for k,v in learned["transfer"].items()})


def packed():
    return json.dumps(dashboard(),ensure_ascii=False,separators=(",",":"),sort_keys=True).replace("<",r"\u003c")


if __name__=="__main__":
    print(packed())
