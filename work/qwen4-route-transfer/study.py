"""Lock, run and audit the local assistant transfer study."""
import argparse
from contextlib import contextmanager
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import threading
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=ROOT/"outputs/Qwen4-route-transfer"
sys.path.insert(0,str(ROOT/"work/qwen4-field-study"))
import field as previous
import assistant_runtime as agent
import route_policy as rp
import scoring
from local_client import LocalClient
from workspace_tools import calculate,query_tables,safe_path

ARMS=["direct","model","check","think","cheap","focus"]
SOURCES=["route_policy.py","local_client.py","workspace_tools.py","assistant_runtime.py","scoring.py","outward_question.py","study.py"]
def now():return datetime.now(timezone.utc).isoformat()
def put(p,x):previous.put(p,x)
def get(p):return previous.read(p)
def filehash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def items():
    for path in sorted((HERE/"examiners").glob("*.json")):
        data=get(path)
        for proj in data["projects"]:
            for case in proj["cases"]:yield data["author"],proj,case
def key(proj,case):return proj["name"]+"--"+case["id"]

def method_lock():
    dest=OUT/"design.json"
    if dest.exists():raise FileExistsError(dest)
    assert calculate("round((40.25-30.25)/2,2)")==5
    assert query_tables("SELECT SUM(value) FROM sample",{"sample.csv":"value\n2\n4\n"})["rows"][0][0]==6
    for command in ("DELETE FROM sample","SELECT load_extension('foo')"):
        try:query_tables(command,{"sample.csv":"value\n4\n"})
        except Exception:continue
        raise AssertionError(command)
    assert scoring.value_ok({"sources":["b","a"],"x":1.0},{"x":1,"sources":["a","b"]})
    assert not scoring.value_ok({"sources":["a","a"]},{"sources":["a","b"]})
    assert not scoring.value_ok(True,1)
    assert not scoring.matches("My answer is 14",{"format":"scalar","answer":14})
    assert rp.cheap_route("Calculate the total number of hours and round it.",[{"file":"data.csv","characters":80,"header":"label,value"}])=="check"
    assert not previous.ex.get(previous.ex.PUBLIC,"/health").get("waiting",0)
    model=previous.ex.get(previous.ex.PUBLIC,"/v1/models")["data"][0]
    assert model["meta"]["n_ctx"]>=131072
    put(dest,{"frozen_utc":now(),"model":model,"release":"SC117 abliterated UD-IQ4_XS, RTX 4060 8 GB, i7-13700F, 32 GB RAM. Same GGUF for all conditions.",
     "question":"Does paying for a routing decision buy more correct work per minute on whole new projects? Does a learned route utility or verified teacher example transfer to additional projects?",
     "design":"Two independent Codex examiner instances author six fictional projects each without the policy, answers from other authors, or student results. Eight projects and 32 jobs form the primary test. Four projects and 16 jobs are reserved for replication and the first curriculum test. A third examiner independently audits the keys. The examiners share a model family and task specification.",
     "visibility":"The only model inputs are the actual request, public file manifest, supplied evidence, tools, a user reply when requested, and any declared lesson. Task types, gold answers, decisive span labels and the test split never reach the student or selector.",
     "arms":{"direct":"Full short project, direct generation.","think":"Same project, high thinking.","focus":"Lexical evidence selection with rare-identifier expansion and high thinking. All underlying files remain accessible.","check":"Same focused evidence, a direct model turn proposing SQL/arithmetic/read or skip, real CPU execution, then high thinking.","cheap":"Live frozen CPU rules choose one of the four routes.","model":"Same local Qwen chooses a route using question and manifest only. Invalid labels fall back to direct and are recorded."},
     "budgets":{"calls_including_router_and_planner":9,"completion_tokens_per_job":3200,"work_max_per_call":1000,"seconds_per_short_job":230,"max_tool_events":12},
     "outcomes":"First-pass user-request completion requires the declared reply or actual file content, scope compliance and any necessary user decision before writing. Report true readback separately except where the user requires it. File-state replay checks every run. Unrequested questions are measured separately. Wall time includes retrieval, route inference, local execution, and all model calls but excludes initial model loading, fixture creation and slot erasure. First visible text/tool event excludes internal selector and planner output. Record tool errors, tokens, cache counters and sampled GPU-board power; this omits CPU and system power.",
     "selection":"Compare all four fixed routes and both live selectors on every primary job. Primary fixed winner and selector winner use most complete jobs, then fewer avoidable questions, then least total task time. A candidate merits deployment only with at least 3 extra jobs per 32 at <=110% wall time or equal-or-higher correct count with >=20% lower time, no increase in avoidable questions and no new out-of-scope writes. Require an independent-project repeat (>=2 extra jobs per 16 for the quality branch). Retain exact counts and project-paired uncertainty rather than inferring population skill.",
     "replication":"Repeat four fixed routes and both simple selectors on the 16 sealed jobs. Fit a small CPU route policy on the primary matched outcomes after publication of the primary result, and test it and the same policy with a short eligible teacher note on replication. Grade same-budget fresh executions including all learning/inference overhead disclosed separately. No training of GGUF weights or paid call.",
     "source_stage":"After the original routing experiment, select a public development slice in light of observed errors, inspect and independently check teacher examples, then lock those demonstrations before the replication/teaching comparison. No held-out project answers go into the lessons. Test public examples only as development evidence.",
     "long":"Separately test the lexicographically first primary project from each examiner on its evidence task. Place source documents at spread depths in two distinct, fresh free-form archives. Compare full high, focused high, plus the primary winning selector on cold local inputs at or above 131072 tokens with output room. Distinguish source archive length from tokens actually seen by each model. Long items are diagnostic repeats of a task at new length.",
     "source_sha256":{s:filehash(HERE/s) for s in SOURCES},"privacy":"Only local Qwen inference. No hosted reference run for this wave."})

def freeze():
    dest=OUT/"fixtures.json"
    if dest.exists():raise FileExistsError(dest)
    rows=list(items());names=set();sets={"primary":[],"replication":[]}
    for author,proj,c in rows:
        k=key(proj,c);assert k not in names;names.add(k);sets[proj["split"]].append(k)
        assert c["format"] in ("scalar","json") and c["type"] in ("brief","reason","evidence","deliver") and c["question"].strip()
        assert c.get("rationale") and isinstance(proj["files"],dict)
        for p in proj["files"]:safe_path(HERE,p)
        if c.get("target"):assert c["target"] not in proj["files"] and c["target"] in c["question"]
        for e in c["evidence"]:assert e["needle"] in proj["files"][e["path"]],(k,e)
        if c.get("clarification"):assert c["clarification"]["terms"] and c["clarification"]["reply"]
        txt=json.dumps(c["answer"]) if c["format"]=="json" else str(c["answer"])
        assert scoring.matches(txt,c),k
        assert not scoring.matches("wrong-answer-993x",c),k
    assert len(sets["primary"])==32 and len(sets["replication"])==16
    for split,n in (("primary",8),("replication",4)):
        ps={p["name"]:p for _,p,_ in rows if p["split"]==split};assert len(ps)==n
        assert all({c["type"] for c in p["cases"]}=={"brief","reason","evidence","deliver"} for p in ps.values())
    assert len({p["name"] for _,p,_ in rows})==12
    put(dest,{"locked_utc":now(),"design_sha256":filehash(OUT/"design.json"),"jobs":sets,"hashes":{p.name:filehash(p) for p in sorted((HERE/"examiners").glob("*.json"))}})

def validated():
    d=get(OUT/"design.json");fixtures=get(OUT/"fixtures.json")
    assert fixtures["design_sha256"]==filehash(OUT/"design.json")
    assert all(filehash(HERE/s)==h for s,h in d["source_sha256"].items())
    assert all(filehash(HERE/"examiners"/s)==h for s,h in fixtures["hashes"].items())

@contextmanager
def laboratory(tag):
    state=previous.ex.get(previous.ex.PUBLIC,"/health")
    if state.get("waiting",0):raise RuntimeError("The daily endpoint has queued work.")
    engine_dir=HERE/"engines"/(tag+"-"+str(time.time_ns()))
    try:
        assert previous.ex.post(previous.ex.PUBLIC,"/api/unload",{},240)["success"]
        with previous.ex.engine("q8",engine_dir,static=False) as mem:
            put(engine_dir/"layout.json",mem)
            yield LocalClient(previous.ex.LAB)
    finally:
        restored=previous.ex.production_warm()
        put(OUT/("restored-"+tag+".json"),restored)

@contextmanager
def telemetry(tag):
    log=HERE/"telemetry"/(tag+"-"+str(time.time_ns())+".jsonl");log.parent.mkdir(exist_ok=True)
    try:
        proc=subprocess.Popen(["nvidia-smi","--query-gpu=power.draw,utilization.gpu,memory.used","--format=csv,noheader,nounits","-lms","1000"],
             stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    except OSError:
        yield;return
    def record():
        with log.open("w",encoding="utf8") as f:
            for ln in proc.stdout:
                try:
                    watts,util,mib=map(float,ln.strip().split(","))
                except ValueError:continue
                f.write(json.dumps([time.time(),watts,util,mib])+"\n");f.flush()
    reader=threading.Thread(target=record,daemon=True);reader.start()
    try:yield
    finally:
        proc.terminate();proc.wait(timeout=8);reader.join(timeout=4);proc.stdout.close()

def receipt_path(split,proj,c,policy):
    return HERE/"runs"/split/key(proj,c)/policy/"receipt.json"

def one(client,split,author,p,c,arm,policy,learned=None,lesson=""):
    dst=receipt_path(split,p,c,arm)
    if dst.exists():return get(dst)
    dst.parent.mkdir(parents=True,exist_ok=True)
    marker=dst.parent/"started.json"
    if marker.exists():raise RuntimeError("Unclosed first attempt; audit before retrying: "+str(marker))
    client.reset()
    user=scoring.User(c.get("clarification"));put(marker,{"utc":now(),"epoch":time.time()})
    epoch=time.time()
    v=agent.run(client,c["question"],p["files"],policy,dst.parent/"project",user,learned=learned,lesson=lesson)
    v["grade"]=scoring.grade(v,c,user.events);v["user_events"]=user.events
    v.update(arm=arm,job=key(p,c),project=p["name"],examiner=author,task_type=c["type"],split=split,start_epoch=epoch,
             finished_utc=now(),shown_sha256=agent.digest(v["shown"]))
    del v["shown"]
    put(dst,v)
    print(split,v["job"],arm,"via",v["route"],"pass",int(v["grade"]["pass"]),"s",round(v["wall_s"],1),flush=True)
    return v

def run(split):
    validated()
    rs=sorted((x for x in items() if x[1]["split"]==split),key=lambda x:agent.digest("route-v1|"+key(x[1],x[2])))
    options=ARMS.copy();fn=None;teaching=None
    if split=="replication":
        import transfer_learning
        fn,teaching=transfer_learning.locked();options+=["learned","taught"]
    with laboratory(split) as client,telemetry(split):
        for i,(author,p,c) in enumerate(rs):
            ordered=options[i%len(options):]+options[:i%len(options)]
            if (i//len(options))%2:ordered.reverse()
            for arm in ordered:
                lesson=teaching(c["question"],agent.visible_manifest(p["files"])) if arm=="taught" else ""
                one(client,split,author,p,c,arm,"learned" if arm=="taught" else arm,fn,lesson)
    allrows=[get(receipt_path(split,p,c,arm)) for a,p,c in rs for arm in options]
    put(OUT/(split+"-receipts.json"),{"split":split,"trials":allrows,"utc":now()})

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("design","freeze","primary","replication"));s=p.parse_args().stage
    if s=="design":method_lock()
    elif s=="freeze":freeze()
    else:run(s)
