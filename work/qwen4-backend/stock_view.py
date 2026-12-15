"""Mount a verified read-only stock GGUF view over the installed model and public difference ranges."""
from contextlib import contextmanager
from pathlib import Path
import mmap
import os
import subprocess
import tempfile
import time
from weight_audit import HERE

ASSETS=HERE/"stock-view"
WSL=["wsl.exe","-d","Ubuntu","--exec"]
WINDOWS_BRIDGE=["wsl.exe","-d","Ubuntu","-u","root","--exec"]
def path_in_linux(path):
    path=Path(path).resolve()
    return "/mnt/"+path.drive[0].lower()+"/"+"/".join(path.parts[1:])
def wsl(*args,**kwargs):
    return subprocess.run(WSL+list(args),check=True,capture_output=True,timeout=30,**kwargs)

@contextmanager
def mount(first,second,data,index,windows_bridge=True):
    # The Windows bridge can present mixed Unix credentials. Restrict traversal to
    # the user's private parent and expose only these four read-only public GGUFs.
    launcher=WINDOWS_BRIDGE if windows_bridge else WSL
    parent=wsl("mktemp","-d","/tmp/qwen-weights.XXXXXXXX").stdout.decode().strip()
    if not parent.startswith("/tmp/qwen-weights.") or len(parent.split("/"))!=3:raise ValueError("Unexpected WSL temporary mount name")
    point=parent+"/view";wsl("mkdir",point)
    unc=Path(r"\\wsl.localhost\Ubuntu")/point.lstrip("/").replace("/","\\")
    cmd=launcher+["env","QWEN_VIEW_FIRST="+path_in_linux(first),"QWEN_VIEW_SECOND="+path_in_linux(second),
              "QWEN_VIEW_DATA="+path_in_linux(data),"QWEN_VIEW_INDEX="+path_in_linux(index),
              path_in_linux(ASSETS/"weight_view"),point,"-f","-o","ro,default_permissions,allow_other" if windows_bridge else "ro,default_permissions"]
    with tempfile.TemporaryFile() as log:
        p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(40):
                if p.poll() is not None:
                    log.seek(0);raise RuntimeError("View startup: "+log.read().decode(errors="replace"))
                if subprocess.run(launcher+["mountpoint","-q",point],capture_output=True,timeout=7).returncode==0:break
                time.sleep(.25)
            else:raise RuntimeError("View did not mount")
            yield unc,point
        finally:
            subprocess.run(launcher+["fusermount3","-u",point],capture_output=True,timeout=20)
            try:p.wait(timeout=7)
            except subprocess.TimeoutExpired:p.terminate();p.wait(timeout=5)
            subprocess.run(WSL+["rmdir",point,parent],capture_output=True,timeout=8)

def smoke():
    with tempfile.TemporaryDirectory(dir=ASSETS) as t:
        f=Path(t)
        for name,data in (("first",b"0123456789abcdef"),("second",b"unchanged"),("patch",b"XYabc"),("index",b"2 4 0\n9 12 2\n")):(f/name).write_bytes(data)
        with mount(f/"first",f/"second",f/"patch",f/"index") as (unc,linux):
            target=unc/"Control-00001-of-00002.gguf"
            if subprocess.run(WINDOWS_BRIDGE+["cat",linux+"/Control-00001-of-00002.gguf"],check=True,capture_output=True,timeout=12).stdout!=b"01XY45678abccdef":raise RuntimeError("Linux stock view differs")
            with target.open("rb") as data,mmap.mmap(data.fileno(),0,access=mmap.ACCESS_READ) as mapped:
                assert mapped[:]==b"01XY45678abccdef"
            assert (unc/"Edited-00001-of-00002.gguf").read_bytes()==(f/"first").read_bytes()
            assert (unc/"Control-00002-of-00002.gguf").read_bytes()==b"unchanged"
            print("Windows mapped the read-only WSL stock view and verified shared and replaced regions.",flush=True)
if __name__=="__main__":smoke()
