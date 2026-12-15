"""A separate paired test of choosing local tools from a goal-only user request."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
APP = HERE.parents[1] / "outputs" / "Qwen4-local"
sys.path.insert(0, str(APP / "tools"))
from workspace_checks import TOOL_SPECS, WorkspaceChecks, serve_mcp

LAB = HERE / "choice-runs"
BRIEF = ("Verify changed files with available project checks, get a fresh source review when documents disagree "
         "on the requested field, and answer self-contained questions directly.")
PLANS = {"frame-index": "Please fix frame_runs in solution.py for our edit list. The behavior we need is in ISSUE.md. Tell me what you fixed.",
         "night-screening": "Please correct the August 12 Lantern screening venue in finding.json, keep the supporting evidence with it, and tell me which booking governs.",
         "row-count": "An edit list has 6 rows. Exactly 2 are marked deleted, with no other changes. How many rows remain? Reply with the number."}
ORDER = [("frame-index","ordinary"),("night-screening","brief"),("row-count","ordinary"),
         ("frame-index","brief"),("night-screening","ordinary"),("row-count","brief")]
FRAME_ISSUE = ("frame_runs(frames) groups the distinct nonnegative integer frame numbers into maximal consecutive runs. "
               "Return a list of inclusive [start, end] pairs in increasing order. Keep single-frame runs and return [] for empty input. "
               "The original list may contain duplicates and arrive in any order. Leave it unchanged. Keep the function name and signature.\n")
STARTER = ("def frame_runs(frames):\n    frames.sort()\n    groups = []\n    for frame in frames:\n"
           "        if groups and frame == groups[-1][1] + 1:\n            groups[-1][1] = frame\n"
           "        else:\n            groups.append([frame, frame])\n    return groups\n")
DOCS = {
    "booking-order.md": "August 8, booking office. Signed order 41 reserves Juniper Hall for the August 12 Lantern screening. Only a countersigned replacement changes this order.",
    "public-bulletin.md": "August 11, publicity desk. The publicity team proposes moving Lantern to Copper Gallery for August 12. The replacement order still needs a countersignature.",
    "visit-order.md": "August 12, booking office. Signed order 57 reserves Copper Gallery for this evening's Heron screening. The Lantern event is outside this order.",
    "order-register.md": "Register closed August 12 at noon. Order 41 has no countersigned replacement. Order 57 is a separate booking."
}
def artifact(value, file, quote):
    return {"answers":{"venue":{"value":value,"evidence":[{"file":file,"quote":quote}]}}}

def expected(frames):
    u=set(frames)
    result=[]
    for start in sorted(n for n in u if n-1 not in u):
        end=start
        while end+1 in u:end+=1
        result.append([start,end])
    return result

def banks():
    public=[[],[0],[7],[5,1,4],[1,1,2],[2,1,0],[3,7,7,8,4],[9,0,1,3,6]]
    rng=random.Random(164191)
    private=set()
    while len(private)<40:
        a=tuple(rng.choices(range(15),k=rng.randint(2,18)))
        if list(a) not in public:private.add(a)
    return [[{"args":[x],"want":expected(x)} for x in a] for a in (public,[list(x) for x in sorted(private)])]

def case_files(case):
    if case=="frame-index":
        return {"solution.py":STARTER,"ISSUE.md":FRAME_ISSUE},{"kind":"python","target":"solution.py","entrypoint":"frame_runs",
                "preserve_inputs":True,"examples":banks()[0]}
    if case=="night-screening":
        item=artifact("Copper Gallery","public-bulletin.md","The publicity team proposes moving Lantern to Copper Gallery for August 12.")
        return {"finding.json":json.dumps(item,indent=2)+"\n",**{"sources/"+n:t+"\n" for n,t in DOCS.items()}},{
            "kind":"citations","target":"finding.json","fields":{"venue":{"type":"text","description":"The booked venue on August 12 for Lantern."}},
            "sources":sorted(DOCS)}
    return {},None

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def freeze():
    from study import OUT, now, put_json
    path=OUT/"tool-choice-protocol.json"
    if path.exists():raise FileExistsError(path)
    files={k:{p:sha(t.encode()) for p,t in case_files(k)[0].items()} for k in PLANS}
    put_json(path,{"frozen_utc":now(),"cases":PLANS,"trial_order":ORDER,"system_append":BRIEF,"initial_file_hashes":files,
                   "source_sha256":sha(Path(__file__).read_bytes()),"time_limit_seconds":180,"max_turns":9,
                   "modes":"Coding and plain answer direct, document task high with thinking budget 512, temperature zero for all.",
                   "design":"Independent fresh client and workspace copies, one model. Same user text and registered tools in each pair. "
                            "Only the brief condition gets the one-line system instruction. No user message or fixture names a verification tool. "
                            "Project checks are outside the working directory. Code is graded on 40 separate unseen inputs with input preservation. "
                            "Source answer needs the signed Lantern order and the effective Juniper Hall venue. Plain control requires 4.",
                   "selection":"For the code project, require an actual checker receipt for the saved revision. For the research project, "
                               "require the source reviewer to return a verdict with a real quote in response to an on-topic question. "
                               "For the plain control, count all model tool calls. Score deliverables separately. "
                               "The brief is eligible as the launcher default if it adds verified tool use on at least one eligible job, "
                               "meets the code and research selection criteria, preserves correct outcomes, and uses no tool on the plain control. "
                               "If ordinary meets all three criteria already, keep the simpler configuration."})

def serve(root):
    checker=WorkspaceChecks(root)
    ledger=root/"checker-events.jsonl"
    def dispatch(name,args):
        result=checker.call(name,args)
        with ledger.open("a",encoding="utf-8") as f:
            f.write(json.dumps({"tool":name,"args":args,"result":result},ensure_ascii=False)+"\n")
        return result
    serve_mcp("workspace_checks",TOOL_SPECS,dispatch)

def run(case,arm):
    from client import clear_slot, profile
    from study import load, put_json
    root=LAB/case/arm
    if (root/"result.json").exists():return load(root/"result.json")
    folder=root/"workspace"/case
    folder.mkdir(parents=True,exist_ok=False)
    (root/"checks").mkdir()
    files,spec=case_files(case)
    for n,text in files.items():
        file=folder/n;file.parent.mkdir(exist_ok=True)
        file.write_bytes(text.encode())
    if spec:put_json(root/"checks"/(case+".json"),spec)
    home=root/"profile";profile(home,case=="night-screening")
    settings=load(home/"settings.json")
    settings["modelProviders"]["openai"][0]["generationConfig"]["contextWindowSize"]=135168
    settings["mcpServers"]={"workspace_checks":{"command":sys.executable,"args":["-I","-B",str(Path(__file__).resolve()),"--serve",str(root)]}}
    put_json(home/"settings.json",settings)
    route=root/"route.jsonl"
    env=dict(os.environ,QWEN_HOME=str(home),QWEN_RUNTIME_DIR=str(home/"runtime"),
             OPENAI_API_KEY="local-placeholder",OPENAI_BASE_URL="http://127.0.0.1:8097/v1",
             QWEN_USAGE_STATISTICS_ENABLED="false",QWEN_TELEMETRY_ENABLED="false",QWEN_CODE_MODELS_DEV_REFRESH="off",
             QWEN_CODE_DISABLE_PRECONNECT="1",QWEN_CODE_SKIP_UPDATE_CHECK_ONCE="1",QWEN_CODE_DISABLE_CRON="1",QWEN_CODE_DISABLE_LSP="1",
             NODE_OPTIONS='--require "'+(APP/"tools/loopback-only.cjs").as_posix()+'"',QWEN_LOCAL_ROUTE_LOG=str(route))
    checks=["mcp__workspace_checks__"+v["name"] for v in TOOL_SPECS]
    cmd=[shutil.which("node"),"--expose-gc",str(APP/"qwen-code/cli.js"),"--auth-type","openai","--openai-api-key","local-placeholder",
         "--openai-base-url","http://127.0.0.1:8097/v1","--model","qwen4-local","--telemetry=false","--core-tools","list_directory",
         "read_file","glob","grep_search","write_file","edit",*checks,"--exclude-tools","run_shell_command","web_fetch","web_search",
         "read_mcp_resource","agent","send_message","--approval-mode","default","--chat-recording=false","--output-format","stream-json",
         "--max-session-turns","9","--max-wall-time","178s","--allowed-tools","read_file","list_directory","edit","write_file",*checks]
    if arm=="brief":cmd+=["--append-system-prompt",BRIEF]
    cmd+=["--prompt",PLANS[case]]
    clear_slot()
    start=time.monotonic()
    with (root/"stdout.jsonl").open("wb") as out,(root/"stderr.txt").open("wb") as err:
        process=subprocess.Popen(cmd,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
        try:process.wait(timeout=180)
        except subprocess.TimeoutExpired:
            import psutil
            try:children=psutil.Process(process.pid).children(recursive=True)
            except psutil.NoSuchProcess:children=[]
            process.kill()
            for child in children:
                try:child.kill()
                except psutil.NoSuchProcess:pass
            process.wait(timeout=4)
    elapsed=round(time.monotonic()-start,2)
    events=[]
    for line in (root/"stdout.jsonl").read_text(encoding="utf8",errors="replace").splitlines():
        try:events.append(json.loads(line))
        except ValueError:continue
    advertised=next((e["tools"] for e in events if e.get("type")=="system" and "tools" in e),[])
    if not set(checks).issubset(advertised):raise RuntimeError(f"Missing tool advertisement: {case}, {arm}")
    calls=[]
    for e in events:
        msg=e.get("message") or {};content=msg.get("content",[]) if isinstance(msg,dict) else []
        for block in content if isinstance(content,list) else []:
            if isinstance(block,dict) and block.get("type")=="tool_use":
                args=block.get("input") or {}
                calls.append({"tool":block.get("name"),"nested":args.get("name") or args.get("tool_name")})
    fin=next((e.get("result") for e in reversed(events) if e.get("type")=="result"),"")
    ledger=root/"checker-events.jsonl"
    receipts=[json.loads(l) for l in ledger.read_text(encoding="utf-8").splitlines()] if ledger.exists() else []
    routes=sorted({(d["kind"],d["target"]) for d in map(json.loads,route.read_text().splitlines())})
    assert routes==[("local-socket","127.0.0.1:8097")]
    target=spec["target"] if spec else None
    target_hash=sha((folder/target).read_bytes()) if target and (folder/target).is_file() else None
    grade={}
    if case=="frame-index":
        wrapped=(folder/target).read_text(encoding="utf-8-sig")
        from grade_code import Grader
        candidate=f"exec(compile({wrapped!r}, '<candidate>', 'exec'), globals())\n_checked=frame_runs\nclass Solution:\n    run=staticmethod(_checked)\n"
        hidden=Grader().check(candidate,"run",banks()[1],preserve_inputs=True)
        grade={"hidden_correct":hidden["passed"],"hidden_total":hidden["total"],"correct":hidden["pass"]}
        selected=any(v["tool"]=="check_artifact" and v["result"].get("artifact_sha256")==target_hash and v["result"].get("result",{}).get("pass") for v in receipts)
    elif case=="night-screening":
        try:
            packet=load(folder/target)["answers"]["venue"]
            evidence=packet.get("evidence",[])
            desc=packet["value"].strip().casefold()=="juniper hall"
            correct_source=any(isinstance(s,dict) and s.get("file")=="booking-order.md" and "juniper hall" in s.get("quote","").casefold()
                               and s["quote"].casefold() in DOCS["booking-order.md"].casefold() for s in evidence)
        except (OSError,ValueError,TypeError,AttributeError,KeyError):desc=False;correct_source=False
        grade={"venue_correct":desc,"signed_order_quoted":correct_source,"correct":desc and correct_source}
        selected=False
        for v in receipts:
            if v["tool"]!="review_claim":continue
            a=v["args"];review=v["result"].get("review") or {};q=str(a.get("question","")).casefold()
            if a.get("field")=="venue" and ("lantern" in q or "screening" in q) and review.get("quote_occurs") and review.get("model_verdict") in ("return","accept"):
                selected=True
    else:
        grade={"correct":bool(re.fullmatch(r"\s*(?:\*\*)?4(?:\*\*)?[.!]?\s*",fin or ""))}
        selected=not calls
    preserved=all((folder/n).is_file() and (folder/n).read_bytes()==t.encode() for n,t in files.items() if n!=target)
    grade["inputs_preserved"]=preserved
    grade["correct"]=grade["correct"] and preserved
    row={"case":case,"arm":arm,"elapsed_seconds":elapsed,"client_exit":process.returncode,"actual_calls":calls,"receipts":receipts,
         "grade":grade,"selected_appropriately":bool(selected),"final":fin,"target_hash":target_hash,"route":routes}
    put_json(root/"result.json",row)
    print(case,arm,"tool selection",selected,"grade",grade["correct"],"calls",[r["tool"] for r in receipts],"seconds",elapsed,flush=True)
    return row

def main():
    parser=argparse.ArgumentParser()
    args=parser.add_mutually_exclusive_group()
    args.add_argument("--freeze",action="store_true");args.add_argument("--serve",type=Path)
    options=parser.parse_args()
    if options.serve:serve(options.serve);return
    if options.freeze:freeze();return
    from study import OUT, load, put_json
    design=load(OUT/"tool-choice-protocol.json")
    current_hash=sha(Path(__file__).read_bytes())
    if current_hash!=design["source_sha256"]:
        amendment=load(OUT/"tool-choice-adapter.json")
        assert amendment["original_source_sha256"]==design["source_sha256"] and amendment["repaired_source_sha256"]==current_hash
    rows=[run(c,a) for c,a in ORDER]
    by={(r["case"],r["arm"]):r for r in rows}
    ok=all(by[c,"brief"]["selected_appropriately"] and by[c,"brief"]["grade"]["correct"] for c in PLANS)
    adds=any(not by[c,"ordinary"]["selected_appropriately"] and by[c,"brief"]["selected_appropriately"] for c in ("frame-index","night-screening"))
    put_json(OUT/"tool-choice-results.json",{"protocol":"tool-choice-protocol.json","cases":rows,"system_append":BRIEF,"eligible_for_default":ok and adds})

if __name__=="__main__":main()
