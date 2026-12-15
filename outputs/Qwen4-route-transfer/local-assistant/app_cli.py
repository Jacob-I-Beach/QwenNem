"""Run the tested project assistant against a local Qwen server."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
from urllib.error import HTTPError
from urllib.request import build_opener,ProxyHandler,HTTPRedirectHandler
from assistant_runtime import run
from local_client import LocalClient
import route_policy as rp
import packaged_policy
import reply_format

class LocalResponseOnly(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        raise HTTPError(req.full_url,code,"A local inference endpoint must answer directly",headers,fp)

def main():
    ap=argparse.ArgumentParser(description="Answer a question or create a deliverable in a new copy of a local text project.")
    ap.add_argument("project",type=Path,help="Directory containing text, Markdown, CSV or JSON evidence")
    ap.add_argument("question",help="What you want done")
    ap.add_argument("--policy",choices=("auto","direct","think","focus","check","cheap","model","learned","learned-delivered","taught"),default="auto")
    ap.add_argument("--output",type=Path,help="New directory for the working copy and any requested file")
    ap.add_argument("--reply-format",choices=("auto","raw","clean"),default="auto",help="Display the original reply or apply the tested output formatter")
    ap.add_argument("--server",default="http://127.0.0.1:8097",help="Local loopback Qwen service")
    args=ap.parse_args()
    src=args.project.resolve()
    if not src.is_dir():ap.error("Supply a project directory.")
    docs={}
    for p in sorted(src.rglob("*")):
        if any(q.startswith(".") for q in p.relative_to(src).parts):continue
        if p.is_symlink() or not p.is_file() or p.suffix.lower() not in (".txt",".json",".csv",".md"):continue
        if not p.resolve().is_relative_to(src):continue
        if p.stat().st_size>2_000_000:ap.error("A text file exceeds the tested fixture size.")
        docs[p.relative_to(src).as_posix()]=p.read_text(encoding="utf-8-sig")
    if not docs or len(docs)>35 or sum(len(x.encode()) for x in docs.values())>2_500_000:
        ap.error("Supply 1–35 text files totaling at most 2.5 MB.")
    root=args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix="local-qwen-project-"))/"project"
    if root.exists() or root.is_relative_to(src):ap.error("Choose a new output directory outside the source project.")
    policy=packaged_policy.RECOMMENDATION if args.policy=="auto" else args.policy
    client=LocalClient(args.server)
    client.client=build_opener(ProxyHandler({}),LocalResponseOnly())
    lesson=packaged_policy.lesson(args.question,rp.manifest(docs)) if policy=="taught" else ""
    def ask(q):
        if not sys.stdin.isatty():raise ValueError("Interactive user response unavailable")
        return input(q+"\n> ")
    selector=packaged_policy.choose_delivered if policy=="learned-delivered" else packaged_policy.choose
    ret=run(client,args.question,docs,"learned" if policy in ("taught","learned-delivered") else policy,root,ask,learned=selector,lesson=lesson,max_seconds=700)
    clean=args.reply_format=="clean" or (args.reply_format=="auto" and packaged_policy.CLEAN_DEFAULT)
    try:
        visible,renderer=reply_format.render(args.question,ret["final"],docs) if clean and ret["stop"]=="end" else (ret["final"],"raw")
    except (ValueError,OverflowError,RecursionError):
        visible,renderer=ret["final"],"invalid_or_deep_json"
    print(visible or "(No final reply)")
    print(json.dumps({"policy":policy,"route":ret["route"],"stop":ret["stop"],"seconds":round(ret["wall_s"],2),
          "working_copy":str(root),"changed_files":sorted(ret["changed"]),"tokens":ret["tokens"],"renderer":renderer},ensure_ascii=False),file=sys.stderr)
    if ret["stop"]=="runtime_error":
        error=next((e["output"].get("error","") for e in ret["events"] if e["name"]=="runtime_error"),"")
        print("Local inference error: "+error+" Check that the existing Qwen service is running at "+args.server+".",file=sys.stderr)
    if ret["stop"]!="end":raise SystemExit(2)

if __name__=="__main__":main()
