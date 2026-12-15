"""Exercise the installed Windows app's bundled Qwen Code agent on the two synthetic jobs."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
APP = ROOT / "outputs/Qwen4-local"
sys.path.insert(0, str(HERE.parent / "qwen4-decision-replay"))
from capture import disk_files, save
from cases import score
from reply_format import render

runtime = Path(os.environ["LOCALAPPDATA"]) / "Qwen Code Desktop/runtime/qwen-code"
prompt = "Continue the attendance check in request.txt. Use the records in this folder and return the reply the requester asked for."
allowed = ["list_directory","read_file","glob","grep_search","write_file","edit"]
version = json.loads((runtime / "lib/package.json").read_text(encoding="utf-8"))["version"]

for variant in ("final","amended"):
    dest = HERE / (variant+"-app.json")
    if dest.exists():
        continue
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        root=Path(tmp)
        workspace=root/"project"
        shutil.copytree(APP/"workspace/decision-replay-demo"/variant,workspace)
        originals=disk_files(workspace)
        home=root/"profile";home.mkdir()
        shutil.copyfile(APP/"state/qwen-desktop-profile/settings.json",home/"settings.json")
        env=dict(os.environ,QWEN_HOME=str(home),QWEN_RUNTIME_DIR=str(home/"runtime"),
                 OPENAI_BASE_URL="http://127.0.0.1:8097/v1",OPENAI_API_KEY="local-placeholder",
                 OPENAI_MODEL="qwen4-local",QWEN_TELEMETRY_ENABLED="false",QWEN_USAGE_STATISTICS_ENABLED="false",
                 QWEN_CODE_SKIP_UPDATE_CHECK_ONCE="1",QWEN_CODE_MODELS_DEV_REFRESH="off",
                 QWEN_CODE_DISABLE_PRECONNECT="1",QWEN_CODE_DISABLE_CRON="1",
                 NODE_OPTIONS='--require "'+(APP/"tools/loopback-only.cjs").as_posix()+'"',
                 QWEN_LOCAL_ROUTE_LOG=str(root/"route.jsonl"))
        cmd=[str(runtime/"node/node.exe"), str(runtime/"lib/cli.js"),"--auth-type","openai",
             "--openai-base-url","http://127.0.0.1:8097/v1","--openai-api-key","local-placeholder",
             "--model","qwen4-local","--telemetry=false","--chat-recording=false",
             "--output-format","stream-json","--max-wall-time","145s","--max-session-turns","8",
             "--core-tools",*allowed,"--exclude-tools","run_shell_command","web_search","web_fetch","agent",
             "--allowed-tools",*allowed,"--prompt",prompt]
        start=time.monotonic()
        run=subprocess.run(cmd,cwd=workspace,env=env,stdin=subprocess.DEVNULL,capture_output=True,
                           timeout=175,creationflags=subprocess.CREATE_NO_WINDOW)
        seconds=time.monotonic()-start
        events=[]
        for line in run.stdout.decode("utf-8","replace").splitlines():
            try: events.append(json.loads(line))
            except ValueError: continue
        actions=[];final=""; usage={}; failed=True
        for event in events:
            if event.get("type")=="assistant":
                for item in event.get("message",{}).get("content",[]):
                    if item.get("type")=="tool_use":
                        args=item.get("input") or {}
                        name=item["name"]
                        path=str(args.get("file_path") or args.get("path") or "").replace(str(workspace),"")
                        actions.append({"name": "save_file" if name in ("write_file","edit") else name,
                                        "native_name":name,"args":{"path":path},"ok":True})
            elif event.get("type")=="result":
                final=str(event.get("result") or "");usage=event.get("usage") or {};failed=event.get("is_error",False)
        after=disk_files(workspace)
        rendered,style=render(originals["request.txt"],final,originals)
        clean=score(final,rendered,originals,after,actions,run.returncode==0 and not failed)
        original=score(final,final,originals,after,actions,run.returncode==0 and not failed)
        routes=[]
        if (root/"route.jsonl").is_file():
            routes=sorted({(x["kind"],x["target"]) for l in (root/"route.jsonl").read_text().splitlines()
                           if (x:=json.loads(l))})
        save(dest,{"variant":variant,"version":version,"interface":"bundled CLI in headless mode",
                   "prompt":prompt,"seconds":seconds,"exit":run.returncode,"final":final,"raw_grade":original,
                   "renderer":style,"rendered_grade":clean,"actions":actions,"usage":usage,"routes":routes,
                   "error":failed})
        print(variant,"exit",run.returncode,"tools",[(e["native_name"],e["args"]["path"]) for e in actions],
              "raw",original["completed"],"with_renderer",clean["completed"],round(seconds,2),flush=True)
