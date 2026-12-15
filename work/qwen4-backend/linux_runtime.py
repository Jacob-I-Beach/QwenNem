"""Prepare the pinned Linux edition in the study workspace. Nothing is installed system-wide."""
import hashlib
import io
import zipfile
from pathlib import Path
import requests
from stock_view import ASSETS,WSL,wsl,path_in_linux

RUNTIME=ASSETS/"linux-runtime"
ENGINE=RUNTIME/"rustingstrata"
def download(url,digest):
    response=requests.get(url,timeout=(16,135));response.raise_for_status()
    if hashlib.sha256(response.content).hexdigest()!=digest:raise ValueError("Downloaded public runtime failed its release hash")
    return response.content
def prepare():
    RUNTIME.mkdir(exist_ok=True)
    expected="a869c3a98a72d4346dab02f3dc69230656793c291acff26c930dd0d7bff0ccbb"
    if not ENGINE.exists():
        ENGINE.write_bytes(download("https://github.com/RustingStudio/RustingStrata/releases/download/v1.8.0/rustingstrata-linux-x86_64",expected))
    with ENGINE.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==expected
    libs=sorted(RUNTIME.glob("libnvrtc.so*"))
    if not libs:
        res=requests.get("https://pypi.org/pypi/nvidia-cuda-nvrtc/13.3.33/json",timeout=15);res.raise_for_status()
        wheel=next(a for a in res.json()["urls"] if "manylinux" in a["filename"] and "x86_64" in a["filename"])
        digest="82530788b8c6164a54d3fd9ae8bcca8893d397c4aeb998861982a03bbe41e204";assert wheel["digests"]["sha256"]==digest
        with zipfile.ZipFile(io.BytesIO(download(wheel["url"],digest))) as z:
            for name in z.namelist():
                base=Path(name).name
                if base.startswith(("libnvrtc.so","libnvrtc-builtins.so")) or base.upper().startswith("LICENSE"):
                    (RUNTIME/base).write_bytes(z.read(name))
        libs=sorted(RUNTIME.glob("libnvrtc.so*"))
    if not libs or not list(RUNTIME.glob("libnvrtc-builtins.so*")):raise RuntimeError("Missing local NVRTC library")
    wsl("chmod","u+x",path_in_linux(ENGINE))
    version=wsl(path_in_linux(ENGINE),"--version").stdout.decode().strip()
    assert "1.8.0" in version
    return version,libs[0]
if __name__=="__main__":print(prepare(),flush=True)
