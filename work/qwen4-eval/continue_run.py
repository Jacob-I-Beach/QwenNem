"""Single-run coordinator for the exact machine under test. No scheduled work is created."""
from pathlib import Path
import json
import secrets
import subprocess
import sys
import time
import requests

from run_public import BASE,DATA,HERE

APP=HERE.parents[1]/"outputs/Qwen4-local"
FLAGS=subprocess.CREATE_NO_WINDOW

def run(script,*args):
    print("START",script,*args,flush=True)
    subprocess.run([sys.executable,"-u",str(HERE/script),*args],check=True,creationflags=FLAGS)
    print("FINISHED",script,flush=True)

def restart(cache=0):
    prefix=["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File",str(APP/"Qwen4.ps1")]
    subprocess.run(prefix+["-Action","Stop"],check=True,creationflags=FLAGS)
    for attempt in range(3):
        path=DATA/("launcher-"+str(time.time_ns())+".log")
        with path.open("w",encoding="utf-8") as log:
            q=subprocess.run(prefix+["-Action","Start","-ContextTokens","135168","-ParkedCacheMiB",str(cache)],stdout=log,stderr=log,creationflags=FLAGS)
        if q.returncode==0:break
        error=path.read_text(encoding="utf-8",errors="replace")
        if "8097" not in error or attempt==2:raise RuntimeError(error[-1200:])
        time.sleep(3)
    s=requests.Session();s.trust_env=False
    for _ in range(150):
        try:
            if s.get(BASE+"/health",timeout=2).json().get("status")=="ok":
                assert s.get(BASE+"/v1/models",timeout=3).json()["data"][0]["meta"]["n_ctx"]==135168
                return
        except requests.RequestException:pass
        time.sleep(1)
    raise RuntimeError("The local full-window server did not become ready")

def qwen_code_probe():
    folder=APP/"workspace";folder.mkdir(exist_ok=True)
    fname="routing-check-"+secrets.token_hex(3)+".txt"
    canary="RIVER-"+secrets.token_hex(6).upper()
    file=folder/fname
    file.write_text("The route verification marker is "+canary+".\n",encoding="utf-8")
    question=f"Use the local file-reading tool to read {fname}. Return only the route verification marker it contains."
    log=DATA/("qwen-code-network-"+str(int(time.time()))+".jsonl")
    cmd=["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File",str(APP/"Local Qwen Code.ps1"),"-Prompt",question,"-RouteLog",str(log)]
    try:
        r=subprocess.run(cmd,capture_output=True,timeout=400,creationflags=FLAGS)
        stdout=r.stdout.decode("utf-8","replace");stderr=r.stderr.decode("utf-8","replace")
        (DATA/"qwen-code-raw.jsonl").write_text(stdout,encoding="utf-8")
        err=stderr.splitlines()[-12:]
        (DATA/"qwen-code-stderr.txt").write_text(stderr,encoding="utf-8")
        events=[]
        for l in stdout.splitlines():
            try:events.append(json.loads(l))
            except ValueError:continue
        route=[json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
        final=next((e.get("result") for e in reversed(events) if e.get("type")=="result"),None)
        called=[b["name"] for event in events if isinstance(event.get("message"),dict)
                for b in (event["message"].get("content") or []) if isinstance(b,dict) and b.get("type")=="tool_use" and "name" in b]
        advertised=next((v.get("tools",[]) for v in events if v.get("type")=="system"),[])
        ok=bool(r.returncode==0 and final and canary in str(final) and "read_file" in called and any(e["kind"]=="local-socket" for e in route))
        info={"ok":ok,"returncode":r.returncode,"canary":canary,"final":final,"event_types":[v.get("type") for v in events],"called_tools":called,"advertised_tools":advertised,
              "route":route,"stderr_tail":err}
        (DATA/"qwen-code-proof.json").write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding="utf-8")
        print("Qwen Code proof",ok,r.returncode,[v.get("type") for v in events],flush=True)
        return ok
    finally:
        file.unlink(missing_ok=True)

def main():
    status=DATA/"local-public.jsonl"
    while True:
        data=[json.loads(l) for l in status.read_text(encoding="utf-8").splitlines() if l] if status.exists() else []
        if len({(x["id"],x["thinking"]) for x in data})==66:break
        time.sleep(8)
    run("score_public.py")
    run("test_tools.py")
    if not (DATA/"live-notes-demo.json").exists():run("test_tools.py","--live")
    remaining()

def remaining(already_ready=False):
    if not already_ready:restart()
    run("run_long.py")
    try:qwen_code_probe()
    except Exception as exc:print("Qwen Code probe needs attention",repr(exc),flush=True)
    try:run("client_patch.py")
    except Exception as exc:print("Qwen Code edit needs attention",repr(exc),flush=True)
    run("graphwalks.py")
    run("test_repairs.py")
    restart(cache=4096)
    print("ALL STAGES RETURNED",flush=True)

if __name__=="__main__":
    if "--probe" in sys.argv:qwen_code_probe()
    elif "--ready" in sys.argv:remaining(True)
    elif "--remaining" in sys.argv:remaining()
    else:main()
