"""Run the same installed model with reversible native tensor bindings."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import requests

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/"outputs/Qwen4-weight-transfer"
APP=ROOT/"outputs/Qwen4-local"
SOURCE=next((APP/"models").glob("*00001-of-00002.gguf"))
PUBLIC="http://127.0.0.1:8097"
EXE=HERE/"rustingstrata-weight-capture.exe"
TARGET="output_hc_up.weight"
OUT.mkdir(exist_ok=True)

def get(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    t=p.with_name(p.name+f".{os.getpid()}.part");t.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");t.replace(p)
def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def http():
    s=requests.Session();s.trust_env=False
    return s
def post(url,data,timeout=180):
    with http() as s:
        r=s.post(url,json=data,timeout=timeout);r.raise_for_status();return r.json()
def readurl(url):
    with http() as s:
        r=s.get(url,timeout=6);r.raise_for_status();return r.json()

def environment(binding=None):
    rt=APP/"runtime"
    e=dict(os.environ,STRATA_NO_UPDATE_CHECK="1",STRATA_NVRTC=str(rt/"nvrtc64_130_0.dll"),
           PATH=str(rt)+os.pathsep+os.environ["PATH"])
    e.pop("STRATA_TENSOR_OVERLAY_MANIFEST",None);e.pop("STRATA_LOCAL_WEIGHT_JOB",None)
    if binding:e["STRATA_TENSOR_OVERLAY_MANIFEST"]=str(Path(binding).resolve())
    return e

def engine_options():
    return ["--model",str(SOURCE),"--gpu","--backend","cuda","--ctx","135168","--kv","q8","--threads","8",
            "--chunk","2048","--vram-margin","512","--fixed-experts","--think","false"]

@contextmanager
def gpu_slot(label):
    """Exclusively use the GPU temporarily; restore the original localhost service on exit."""
    lease=HERE/"gpu-owner.lock"
    with lease.open("x") as f:f.write(f"{os.getpid()} {label}")
    try:
        until=time.monotonic()+120
        while time.monotonic()<until:
            h=readurl(PUBLIC+"/health")
            if h.get("status")=="ok" and not h.get("waiting",0):break
            time.sleep(1)
        else:raise RuntimeError("The ordinary local service has an active request")
        ans=post(PUBLIC+"/api/unload",{})
        if not ans.get("success"):raise RuntimeError("Could not release the loaded local model")
        try:yield
        finally:
            original=post(PUBLIC+"/v1/chat/completions",{"model":"qwen4-local","messages":[{"role":"user","content":"Reply with READY."}],
                "max_tokens":8,"temperature":0,"reasoning_effort":"none","chat_template_kwargs":{"enable_thinking":False}},240)
            put(HERE/("restored-"+label+".json"),{"time":time.time(),"health":readurl(PUBLIC+"/health"),
                "model":original.get("model"),"reply":original["choices"][0]["message"].get("content")})
    finally:
        try:lease.unlink()
        except FileNotFoundError:pass

def capture(items,dest,*,sample=True,binding=None,positions=20):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    job={"items":str(Path(items).resolve()),"directory":str(dest.resolve()),"capture":sample,"max_positions":positions}
    put(dest/"request.json",job)
    env=environment(binding);env["STRATA_LOCAL_WEIGHT_JOB"]=str((dest/"request.json").resolve())
    args=[str(EXE),"chat",*engine_options(),"--mtp","0","-n","8"]
    with (dest/"stderr.log").open("wb") as err,(dest/"stdout.log").open("wb") as out:
        r=subprocess.run(args,cwd=HERE,env=env,stdout=out,stderr=err,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode or not (dest/"complete.json").is_file():raise RuntimeError((dest/"stderr.log").read_text(errors="replace")[-1900:])
    return get(dest/"complete.json")

def weights_setup():
    rows=get(ROOT/"outputs/Qwen4-divergence-study/tensor-atlas.json")["rows"]
    info=next(r for r in rows if r["name"]==TARGET)
    assert info["shape_gguf"]==[256,8192] and info["encoding"]=="Q8_0" and info["byte_span_including_padding"]==8192*8*34
    with SOURCE.open("rb") as f:
        f.seek(info["byte_offset_in_shard"]);base=f.read(info["byte_span_including_padding"])
    d=HERE/"initial";d.mkdir(exist_ok=True);(d/"mixer.q8").write_bytes(base)
    def manifest(path,reference,offset):
        put(path,{"format":"same-layout-gguf-v1","source":str(reference),"tensors":{TARGET:{"offset":offset,
            "span":len(base),"dims":info["shape_gguf"],"ty":int(info["ggml_type"])}}})
    manifest(d/"identity.json",SOURCE,info["byte_offset_in_shard"])
    manifest(d/"zero.json","mixer.q8",0)
    return base,info
