"""User-owned, read-only FUSE mount for the Linux-native research path."""
from contextlib import contextmanager
from pathlib import Path
import subprocess
import tempfile
import time
from weight_audit import HERE
ASSETS=HERE/"stock-view"
WSL=["wsl.exe","-d","Ubuntu","--exec"]
def path_in_linux(path):
    p=Path(path).resolve()
    return "/mnt/"+p.drive[0].lower()+"/"+"/".join(p.parts[1:])
def wsl(*args,**kwargs):
    return subprocess.run(WSL+list(args),check=True,capture_output=True,timeout=30,**kwargs)
@contextmanager
def mount(first,second,data,index,windows_bridge=False):
    if windows_bridge:raise ValueError("Use the Linux-native comparison runner.")
    parent=wsl("mktemp","-d","/tmp/qwen-weights.XXXXXXXX").stdout.decode().strip()
    if not parent.startswith("/tmp/qwen-weights.") or len(parent.split("/"))!=3:raise ValueError("Unexpected temporary mount directory")
    point=parent+"/view";wsl("mkdir",point)
    args=WSL+["env","QWEN_VIEW_FIRST="+path_in_linux(first),"QWEN_VIEW_SECOND="+path_in_linux(second),
              "QWEN_VIEW_DATA="+path_in_linux(data),"QWEN_VIEW_INDEX="+path_in_linux(index),path_in_linux(ASSETS/"weight_view"),
              point,"-f","-o","ro,default_permissions"]
    with tempfile.TemporaryFile() as log:
        proc=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(40):
                if proc.poll() is not None:
                    log.seek(0);raise RuntimeError(log.read().decode(errors="replace"))
                if subprocess.run(WSL+["mountpoint","-q",point],capture_output=True,timeout=7).returncode==0:break
                time.sleep(.25)
            else:raise RuntimeError("Temporary model view did not mount")
            yield None,point
        finally:
            subprocess.run(WSL+["fusermount3","-u",point],capture_output=True,timeout=20)
            try:proc.wait(timeout=7)
            except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=5)
            subprocess.run(WSL+["rmdir",point,parent],capture_output=True,timeout=8)
