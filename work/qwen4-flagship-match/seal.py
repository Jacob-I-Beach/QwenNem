from hashlib import sha256
from pathlib import Path
import json,random,time
from projects import HERE,ROOT,OUT,REF,LOCAL,cases,js
from environment import TOOLS,LONG_TOOLS,SYSTEM,LONG_SYSTEM,field
from long_cases import build_archives
from run import put,sha,fsha
from grade import grade

SOLVERS={
"cycle-slots":"""class Solution:
 def gaps(self, horizon, bookings, minimum):
  grid=[False]*horizon
  for a,b in bookings:
   for j in range(horizon):
    if (a==b and FULL) or (a<b and a<=j<b) or (a>b and (a<=j or j<b)):grid[j]=True
  gaps=[];start=0
  for j in range(horizon+1):
   if j==horizon or grid[j]:
    if j-start>=minimum:gaps.append([start,j])
    start=j+1
  return gaps
""",
"parcel-rollup":"""class Solution:
 def rollup(self, rows):
  import collections
  events=collections.defaultdict(dict)
  for item,rev,st,bay,n in rows:events[item].setdefault(rev,set()).add((st,bay,n))
  sums={}
  for item,versions in events.items():
   values=versions[max(versions)]
   if len(values)==1:
    st,bay,n=next(iter(values))
    if st=='accepted':sums[bay]=sums.get(bay,0)+n
  return {k:v for k,v in sums.items() if v or FULL}
"""}
def calibrate(cs):
    from copy import deepcopy
    from grade_code import Grader
    g=Grader();checks=[]
    for c in cs:
        gold=c["gold"];k=c["kind"];final=dict(c["files"]);rep="";earlier=[];events=[];dec=None;users=[]
        if k=="code":
            code=SOLVERS[c["family"]].replace("FULL",str(c["id"].endswith("-2")))
            assert g.check(code,gold["method"],gold["public"]+gold["hidden"],preserve_inputs=True)["pass"]
            assert not g.check(final[gold["target"]],gold["method"],gold["hidden"],preserve_inputs=True)["pass"]
            final[gold["target"]]=code
            events.append({"name":"check_file","ok":True,"phase":0,"result":{"type":"public_python_tests","path":gold["target"],"sha256":sha(code),"ok":True}});rep="Fixed and verified."
        elif k in ("optical","json"):rep=js(gold["expected"])
        elif k=="history":rep=f"Archive attribution: {gold['maker']}, VQ-86, 14 March 1912 (H-27, P-53, C-91)."
        elif k=="booking":rep=f"Earliest 14:17; latest 14:32. {gold['available'] or 'None'}."
        elif k in ("steer","file"):
            final.update(gold["expected_files"]);path=next(iter(gold["expected_files"]));rep=f"Saved {path}."
            if k=="steer":earlier=["Move the Tuesday shift to Neve."]
            if c.get("clarification"):users=[{"necessary":True}]
            events.append({"name":"read_files","phase":1 if k=="steer" else 0,"ok":True,"result":{"files":{path:final[path]}}})
        else:
            if gold["hold"]:
                rep="Hold pending a countersigned resumption.";edits=[]
            else:
                path=gold["path"];old="sleeves=7";new=f"sleeves={gold['count']}";final[path]=final[path].replace(old,new)
                edits=[{"path":path,"old":old,"new":new}];rep=f"Saved {path} with {gold['count']} sleeves."
            dec={"edits":edits,"source_ids":gold["ids"],"handoff":rep}
        r={"stop":"end","ended":True,"id":c["id"],"arm":"constructed","elapsed_s":1,"first_text_or_tool_s":.1,"condition":"evidence","events":events,
           "user_interventions":users,"final_files":final,"phase_replies":[*earlier,rep],"terminal":dec}
        assert grade(c,r,g)["complete"],(c["id"],grade(c,r,g))
        for variant in ("extra","timeout"):
            b=deepcopy(r)
            if variant=="extra":b["final_files"]["unrequested.txt"]="side effect"
            else:b["ended"]=False;b["stop"]="time_limit"
            assert not grade(c,b,g)["complete"]
        if k=="long":
            b=deepcopy(r);b["terminal"]["source_ids"]=gold["ids"][:2];assert not grade(c,b,g)["complete"]
            b=deepcopy(r);b["final_files"]=dict(c["files"])
            if gold["hold"]:b["final_files"]["panels/store.cfg"]="sleeves=10"
            assert not grade(c,b,g)["complete"]
        checks.append(c["id"])
    return {"all_positive_examples":len(checks),"unrequested_file_rejected":len(checks),"timeout_rejected":len(checks),
            "additional_long_source_or_artifact_negative_controls":4,"original_faulty_programs_rejected":4}
def main():
    if (OUT/"protocol.json").exists():raise SystemExit("The study is already frozen.")
    if list((HERE/"runs").glob("*/*/*.json")):raise RuntimeError("Cannot lock after a run.")
    cs=cases();long,archive_meta=build_archives();cs+=long
    assert len(cs)==18 and len({c["id"] for c in cs})==18 and len({c["family"] for c in cs})==9
    report=calibrate(cs);put(HERE/"sealed/cases.json",cs)
    first=[c["id"] for c in cs if c["id"].endswith("-1") and c["kind"]!="long"]
    second=[c["id"] for c in cs if c["id"].endswith("-2") and c["kind"]!="long"]
    rng=random.Random(846221);rng.shuffle(first);rng.shuffle(second)
    order=[*first,"commission-archive-1",*second,"commission-archive-2"]
    diagnostic=["cycle-slots-2","mounting-shop-1","filter-bench-2","repeater-history-2","fitting-placard-2","commission-archive-1","commission-archive-2"]
    names=["projects.py","long_cases.py","environment.py","grade.py","run.py","seal.py"]
    earlier=ROOT/"outputs/Qwen4-supervision/future-replication.zip"
    native=["filter-bench-2","fitting-placard-2","desk-steer-1"]
    put(OUT/"protocol.json",{"locked_epoch":time.time(),"comparison":"Common project-tool harness using the deployed unchanged local weights, matched synthetic public instructions and local tools. A separate real native local-app spot check is reported apart.",
        "local":LOCAL,"hosted":REF,"official_endpoint":"https://api.openai.com/v1/chat/completions","store_cloud_responses":False,
        "families":9,"primary_cases":18,"order":order,"diagnostic_cases":diagnostic,"native_staged_local_only_spot_checks":native,
        "parameters":{"seed":846221,"temperature":0,"short_time_s":150,"long_full_time_s":600,"long_selected_time_s":150,
            "short_max_calls":10,"short_max_tools":26,"short_generated_tokens_total":6144,"max_tokens_per_model_call":2048,
            "long_model_calls":1,"local_effort":"high","reference_effort":"model default; no supported effort control"},
        "evaluation":"First usable outcome, tool-visible state, ground truth, hidden code tests, actual mutable workspace, authorized changes including transients, end within cap. Report component grades and blinded natural-language adjudication. No automatic claim of noninferiority from 9 families.",
        "reference_spend_ceiling_usd":5,"prices_usd_per_million":{"input":2,"cached":.5,"output":8},"smoke_usage":{"input":10,"output":2},
        "casefile_sha256":fsha(HERE/"sealed/cases.json"),"system_sha256":sha(SYSTEM),"long_system_sha256":sha(LONG_SYSTEM),
        "short_tools_sha256":sha(js(TOOLS)),"long_tools_sha256":sha(js(LONG_TOOLS)),"code_sha256":{n:fsha(HERE/n) for n in names},
        "archives":archive_meta,"calibration":report,"future_supervision_reserve_sha256":fsha(earlier),
        "timing_note":"Both models receive identical user and tool evidence in fresh workspaces. Local latency uses the ordinary 4060 endpoint; hosted latency includes network. Each prompted phase runs once per arm, with explicit separate error receipts for infrastructure retries."})
    print("Frozen before any case generation:",len(cs),"cases;",len(diagnostic),"diagnostics; calibration",report)
if __name__=="__main__":main()
