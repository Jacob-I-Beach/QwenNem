"""Generate with the installed image pipelines on the local Vulkan GPU."""
import argparse
from contextlib import contextmanager
import datetime
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import time
import zlib
from urllib.request import build_opener, ProxyHandler, Request

BASE=Path(__file__).resolve().parent
MODELS=BASE/"models"
DAILY="http://127.0.0.1:8097"

@contextmanager
def local_image_lease(wait_seconds=0):
    import msvcrt
    p=BASE/"image-device.lock"
    with p.open("a+b") as f:
        if p.stat().st_size==0:f.write(b"0");f.flush()
        f.seek(0)
        until=None if wait_seconds is None else time.monotonic()+wait_seconds
        while True:
            try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1);break
            except OSError as e:
                if until is not None and time.monotonic()>=until:raise RuntimeError("Another local model operation is using the device.") from e
                time.sleep(.25)
        try:yield
        finally:
            f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)

def request(route,data=None,timeout=8,base=DAILY):
    body=None if data is None else json.dumps(data).encode()
    r=Request(base+route,data=body,headers={"Content-Type":"application/json"})
    with build_opener(ProxyHandler({})).open(r,timeout=timeout) as f:return json.load(f)

def png_variation(path,width,height):
    """Validate the renderer's non-interlaced RGB/RGBA PNG without user-site dependencies."""
    png=path.read_bytes()
    if png[:8]!=b"\x89PNG\r\n\x1a\n":raise ValueError("Invalid PNG signature")
    pos=8;channels=0;encoded=[];ended=False
    while pos+12<=len(png):
        n=int.from_bytes(png[pos:pos+4],"big");kind=png[pos+4:pos+8];body=png[pos+8:pos+8+n]
        if pos+n+12>len(png) or zlib.crc32(kind+body)&0xffffffff!=int.from_bytes(png[pos+8+n:pos+12+n],"big"):
            raise ValueError("Invalid PNG chunk")
        if kind==b"IHDR":
            w,h,bits,color,compress,filter_method,interlace=struct.unpack(">IIBBBBB",body)
            if (w,h)!=(width,height) or bits!=8 or color not in (2,6) or (compress,filter_method,interlace)!=(0,0,0):
                raise ValueError("Unexpected PNG shape or encoding")
            channels={2:3,6:4}[color]
        elif kind==b"IDAT":encoded.append(body)
        elif kind==b"IEND":ended=True;break
        pos+=n+12
    if not (ended and channels and encoded):raise ValueError("Incomplete PNG")
    data=zlib.decompress(b"".join(encoded));stride=channels*width
    if len(data)!=(stride+1)*height:raise ValueError("Incorrect decompressed PNG length")
    previous=bytearray(stride);sums=[0,0,0];squares=[0,0,0];count=0
    for y in range(height):
        off=y*(stride+1);method=data[off];row=bytearray(data[off+1:off+1+stride])
        if method not in (0,1,2,3,4):raise ValueError("Unknown PNG row filter")
        if method:
            for x in range(stride):
                a=row[x-channels] if x>=channels else 0;b=previous[x];c=previous[x-channels] if x>=channels else 0
                if method==1:pred=a
                elif method==2:pred=b
                elif method==3:pred=(a+b)//2
                else:
                    p=a+b-c;pa,pb,pc=abs(p-a),abs(p-b),abs(p-c)
                    pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
                row[x]=(row[x]+pred)&255
        if y%4==0:
            for x in range(0,stride,4*channels):
                for i in range(3):
                    v=row[x+i];sums[i]+=v;squares[i]+=v*v
                count+=1
        previous=row
    return [max(0,q/count-(s/count)**2)**.5 for s,q in zip(sums,squares)]

def generate(model,prompt,filename,seed,width,height,steps=None,manage_text=True,announce=True,warm_text=True):
    with local_image_lease():
        if manage_text and (BASE.parents[1]/"work/qwen4-weight-transfer/gpu-owner.lock").exists():
            raise RuntimeError("A local weight experiment is currently using the GPU.")
        return _generate(model,prompt,filename,seed,width,height,steps,manage_text,announce,warm_text)

def _generate(model,prompt,filename,seed,width,height,steps,manage_text,announce,warm_text):
    if not prompt.strip() or any(n%64 or n<256 or n>1536 for n in (width,height)):
        raise ValueError("Use a prompt and dimensions between 256 and 1536 in multiples of 64")
    filename=Path(filename).resolve();filename.parent.mkdir(parents=True,exist_ok=True)
    if filename.suffix.lower()!=".png" or filename.exists():raise ValueError("Choose an unused PNG filename")
    exe=next((BASE/"runtime").rglob("sd-cli.exe"))
    common=["--backend","vulkan0","--offload-to-cpu","--attn-type","off,diffusion=flash","--vae-tiling","-t","8"]
    if model=="photo":
        files=[MODELS/"z-image-turbo-Q4_K.gguf",MODELS/"z-image-qwen3-4b-abliterated-Q4_K_M.gguf",MODELS/"z-image-ae.safetensors"]
        args=["--diffusion-model",str(files[0]),"--llm",str(files[1]),"--vae",str(files[2]),"--cfg-scale","1","--sampling-method","euler"]
        steps=steps or 8
    elif model=="wai":
        files=[MODELS/"WAI-Nsfw-Illustrious-17.safetensors"]
        args=["-m",str(files[0]),"--cfg-scale","6","--sampling-method","euler_a"]
        steps=steps or 24
    else:raise ValueError("Unknown image pipeline")
    if not 1<=steps<=80 or not all(p.is_file() for p in files):raise ValueError("Check the step count and installed models")
    tmp=filename.with_name(filename.stem+".working.png");log=filename.with_suffix(".log")
    args=[str(exe),*args,*common,"-W",str(width),"-H",str(height),"--steps",str(steps),"-s",str(seed),"-p",prompt,"-o",str(tmp)]
    restored=None;restore_error=None;released=False;text_url=DAILY;text_alias="qwen4-local"
    if manage_text:
        device=BASE.parent/"Qwen4-weight-transfer/candidate-device.json"
        if device.is_file():
            status=json.loads(device.read_text(encoding="utf-8-sig"))
            if status.get("active") and status.get("url")=="http://127.0.0.1:18187" and status.get("alias")=="qwen4-student-r1":
                try:names=[v["id"] for v in request("/v1/models",base=status["url"],timeout=3).get("data",[])]
                except OSError:names=[]
                if status["alias"] in names:text_url=status["url"];text_alias=status["alias"]
        try:health=request("/health",base=text_url)
        except OSError:health=None
        if health:
            if health.get("waiting",0):raise RuntimeError("The local text server is busy. Let the current text request finish.")
            released=bool(request("/api/unload",{},180,base=text_url).get("success"))
            if not released:raise RuntimeError("The text server could not release GPU memory")
    started=time.perf_counter()
    try:
        with log.open("wb") as output:
            proc=subprocess.run(args,cwd=exe.parent,stdout=output,stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        elapsed=time.perf_counter()-started
        if proc.returncode or not tmp.is_file():raise RuntimeError(f"Image renderer exit {proc.returncode}. See {log}.")
        variation=png_variation(tmp,width,height)
        if max(variation)<3:raise ValueError("Image is nearly blank")
        tmp.replace(filename)
    finally:
        if released and warm_text:
            try:
                result=request("/v1/chat/completions",{"model":text_alias,"messages":[{"role":"user","content":"Reply READY."}],
                               "max_tokens":6,"temperature":0,"reasoning_effort":"none","chat_template_kwargs":{"enable_thinking":False}},240,base=text_url)
                restored=result.get("model")
            except (OSError,ValueError) as exc:restore_error=str(exc)[:220]
    with filename.open("rb") as f:checksum=hashlib.file_digest(f,"sha256").hexdigest()
    info={"model":model,"weights":[p.name for p in files],"backend":"Vulkan GPU 0","resolution":[width,height],"steps":steps,
          "text_restore_mode":"on_next_text_request" if released and not warm_text else "eager" if released else "not_needed",
          "seed":seed,"prompt":prompt,"wall_s_including_model_load":round(elapsed,3),"rgb_stddev":variation,
          "sha256":checksum,"text_model_reloaded":restored,"text_restore_error":restore_error,"file":filename.name}
    filename.with_suffix(".json").write_text(json.dumps(info,indent=2)+"\n",encoding="utf-8")
    if announce:print(json.dumps(info,ensure_ascii=False),flush=True)
    return info

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("model",choices=["photo","wai"])
    p.add_argument("prompt");p.add_argument("--width",type=int,default=1024);p.add_argument("--height",type=int,default=1024)
    p.add_argument("--steps",type=int);p.add_argument("--seed",type=int,default=617293);p.add_argument("--output",type=Path)
    a=p.parse_args();path=a.output or BASE/"generations"/(a.model+"-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".png")
    generate(a.model,a.prompt,path,a.seed,a.width,a.height,a.steps)
