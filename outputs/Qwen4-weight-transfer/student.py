"""Run the learned native Q8 weight overlay in a local terminal or Qwen Code Desktop."""
import argparse
from contextlib import contextmanager,ExitStack,nullcontext
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import build_opener,ProxyHandler,Request

HERE=Path(__file__).resolve().parent
OUTPUTS=HERE.parent;ROOT=OUTPUTS.parent
APP=OUTPUTS/"Qwen4-local";CAND=HERE/"candidate";DAILY="http://127.0.0.1:8097"
URL="http://127.0.0.1:18187";ALIAS="qwen4-student-r1"
ENGINE=OUTPUTS/"Qwen4-backend-study/runtime/rustingstrata-research.exe"

def request(base,route,body=None,timeout=10):
    data=None if body is None else json.dumps(body).encode()
    req=Request(base+route,data=data,headers={"Content-Type":"application/json"})
    with build_opener(ProxyHandler({})).open(req,timeout=timeout) as r:return json.load(r)

def load(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def put(p,d):
    tmp=p.with_name(p.name+f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");tmp.replace(p)
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def verify(full=False):
    k=load(HERE/"candidate-lock.json")
    if digest(CAND/"mixer.q8")!=k["candidate_sha256"]:raise ValueError("Candidate tensor checksum mismatch")
    for name,checksum in k["original_shards"].items():
        path=APP/"models"/name
        if not path.is_file() or (full and digest(path)!=checksum):raise ValueError("Base checkpoint mismatch: "+name)
    return k

@contextmanager
def serving(desktop_session=False):
    verify()
    if (ROOT/"work/qwen4-weight-transfer/gpu-owner.lock").exists():
        raise RuntimeError("A research trial currently has the GPU.")
    with socket.socket() as sock:sock.bind(("127.0.0.1",18187))
    if not ENGINE.is_file():raise FileNotFoundError(ENGINE)
    image_dir=OUTPUTS/"Local-image-models"
    if (image_dir/"generate.py").is_file():
        sys.path.insert(0,str(image_dir))
        from generate import local_image_lease as device_lease
    else:device_lease=lambda wait_seconds=0:nullcontext()
    phase=ExitStack();phase.enter_context(device_lease());handoff=False
    released=False;proc=None;restored=None
    try:
        try:health=request(DAILY,"/health",timeout=3)
        except OSError:health=None
        if health:
            if health.get("waiting",0):raise RuntimeError("Let the active local text request finish before switching candidates.")
            released=bool(request(DAILY,"/api/unload",{},180).get("success"))
            if not released:raise RuntimeError("Could not release the original model's GPU allocation")
        runtime=HERE/"local-runtime";runtime.mkdir(exist_ok=True);(runtime/"slots").mkdir(exist_ok=True)
        put(runtime/"mcp.json",{"mcpServers":{}})
        base=next((APP/"models").glob("*00001-of-00002.gguf"));rt=APP/"runtime"
        env=dict(os.environ,STRATA_NO_UPDATE_CHECK="1",STRATA_NVRTC=str(rt/"nvrtc64_130_0.dll"),STRATA_EXPERT_MB="1600",
                 STRATA_TENSOR_OVERLAY_MANIFEST=str(CAND/"binding.json"),PATH=str(rt)+os.pathsep+os.environ["PATH"])
        cmd=[str(ENGINE),"serve","--model",str(base),"--mmproj",str(base.parent/"mmproj-BF16.gguf"),
             "--models-dir",str(base.parent),"--gpu","--backend","cuda",
             "--addr","127.0.0.1:18187","--max-body","64","--alias",ALIAS,"--ctx","135168","--kv","q8","--chunk","2048",
             "--threads","8","--mtp","1","--fixed-experts","--vram-margin","512","--cache-ram","0","--auto-unload","120","--think","false",
             "--mcp",str(runtime/"mcp.json"),"--slot-save-path",str(runtime/"slots"),"--usage-log",str(runtime/"usage.jsonl")]
        with (runtime/"last.log").open("wb") as log:
            proc=subprocess.Popen(cmd,env=env,cwd=runtime,stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
            until=time.monotonic()+180
            while time.monotonic()<until:
                if proc.poll() is not None:raise RuntimeError("Candidate stopped. See "+str(runtime/"last.log"))
                try:
                    models=request(URL,"/v1/models",timeout=2)["data"]
                    if models and models[0]["id"]==ALIAS:break
                except (OSError,KeyError,ValueError):pass
                time.sleep(.4)
            else:raise RuntimeError("Student endpoint startup timed out")
            request(URL,"/v1/chat/completions",{"model":ALIAS,"messages":[{"role":"user","content":"Reply READY."}],
                    "temperature":0,"reasoning_effort":"none","chat_template_kwargs":{"enable_thinking":False},"max_tokens":6},220)
            if "research tensor overlay: 1 validated bindings" not in (runtime/"last.log").read_text(errors="replace"):
                raise RuntimeError("Candidate binding not confirmed at load")
            put(HERE/"candidate-device.json",{"pid":proc.pid,"alias":ALIAS,"url":URL,"active":True,"started":time.time()})
            phase.close();handoff=True
            yield
    finally:
        if handoff:phase.enter_context(device_lease(None))
        try:
            if proc is not None and proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=20)
                except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)
            if (HERE/"candidate-device.json").exists():put(HERE/"candidate-device.json",{"active":False})
            if released and (not desktop_session or desktop_process() is not None):
                result=request(DAILY,"/v1/chat/completions",{"model":"qwen4-local","messages":[{"role":"user","content":"Reply READY."}],
                        "max_tokens":6,"temperature":0,"reasoning_effort":"none","chat_template_kwargs":{"enable_thinking":False}},240)
                restored=result.get("model")
            put(HERE/"local-runtime/last-restore.json",{"time":time.time(),"original_was_released":released,
                "restored_model":restored,"candidate_process_exited":proc is None or proc.poll() is not None})
        finally:phase.close()

def desktop_process():
    if str(APP/"tools") not in sys.path:sys.path.insert(0,str(APP/"tools"))
    from qwen_host import desktop
    return desktop()


def native():
    existing=desktop_process()
    if existing is not None:
        import msvcrt
        print("In the open Qwen Code Desktop app, choose Local Qwen student R1 in the model picker for a new chat.\nKeep this terminal open while using the student.")
        print("Press Enter here to return to the regular model, or close Desktop to end the session.", flush=True)
        while existing.is_running():
            if sys.stdin.isatty() and msvcrt.kbhit() and msvcrt.getwch() in ("\r","\n"):break
            time.sleep(.35)
        return
    exe=Path(os.environ["LOCALAPPDATA"])/"Qwen Code Desktop/qwen-code-desktop.exe"
    profile=HERE/"desktop-profile";profile.mkdir(exist_ok=True)
    settings=load(APP/"state/qwen-desktop-profile/settings.json")
    settings["model"]={**settings.get("model",{}),"name":ALIAS,"catalogRefresh":False}
    provider=next(x for x in settings["modelProviders"]["openai"] if x["id"]==ALIAS)
    settings["modelProviders"]={"openai":[provider]}
    if "local_workbench" in settings.get("mcpServers",{}):
        settings["mcpServers"]["local_workbench"]["env"]["QWEN_HOME"]=str(profile)
    put(profile/"settings.json",settings)
    sys.path.insert(0,str(APP/"tools"))
    from desktop_runtime import prepare_runtime
    guard=(APP/"tools/loopback-only.cjs").as_posix()
    env=dict(os.environ,QWEN_HOME=str(profile),QWEN_DESKTOP_RUNTIME_DIR=str(prepare_runtime()),
             QWEN_DESKTOP_WORKSPACE=str(APP/"workspace"),QWEN_DESKTOP_DISABLE_UPDATES="1",
             QWEN_CODE_SKIP_UPDATE_CHECK_ONCE="1",QWEN_CODE_MODELS_DEV_REFRESH="off",QWEN_USAGE_STATISTICS_ENABLED="false",
             QWEN_TELEMETRY_ENABLED="false",QWEN_LOCAL_DESKTOP="1",OPENAI_API_KEY="local-placeholder",OPENAI_BASE_URL=URL+"/v1",
             OPENAI_MODEL=ALIAS,NODE_OPTIONS=f'--require "{guard}"')
    print("Opening the native student profile. Closing its window ends this local session.",flush=True)
    subprocess.run([str(exe)],env=env,cwd=APP/"workspace",check=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("mode",choices=["desktop","ask","verify"])
    ap.add_argument("prompt",nargs="?");ap.add_argument("--high",action="store_true");a=ap.parse_args()
    if a.mode=="verify":print(json.dumps(verify(True),indent=2));return
    if a.mode=="ask" and not a.prompt:ap.error("ask needs a prompt")
    if a.mode=="desktop":
        helper=APP/"tools/qwen_host.py"
        subprocess.Popen([str(Path(sys.executable).with_name("pythonw.exe")),"-I","-B",str(helper),"run"],
                         stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        subprocess.run([sys.executable,"-I","-B",str(helper),"claim-local"],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    with serving(desktop_session=a.mode=="desktop"):
        if a.mode=="desktop":native()
        else:
            body={"model":ALIAS,"messages":[{"role":"user","content":a.prompt}],"temperature":0,"seed":731204,
                  "max_tokens":2048,"reasoning_effort":"high" if a.high else "none",
                  "chat_template_kwargs":{"enable_thinking":a.high},"thinking_budget":768 if a.high else 0}
            result=request(URL,"/v1/chat/completions",body,240)
            print(result["choices"][0]["message"]["content"])

if __name__=="__main__":main()
