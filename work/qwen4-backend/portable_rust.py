"""Extract a pinned official Rust toolchain into the experiment workspace only."""
from pathlib import Path
import hashlib
import shutil
import tarfile
import tomllib
import requests

HERE=Path(__file__).resolve().parent
DEST=HERE/"native-build/toolchain"
TARGET="x86_64-pc-windows-msvc"
VERSION="1.100.1"
def prepare():
    response=requests.get("https://static.rust-lang.org/dist/channel-rust-"+VERSION+".toml",timeout=20);response.raise_for_status()
    manifest=tomllib.loads(response.text)
    DEST.mkdir(parents=True,exist_ok=True)
    for package,prefix in (("rustc","rustc"),("rust-std","rust-std-"+TARGET),("cargo","cargo")):
        complete=DEST/("."+package+"-ready")
        if complete.exists():continue
        data=manifest["pkg"][package]["target"][TARGET]
        tmp=DEST.parent/(package+".tar.xz")
        with requests.get(data["xz_url"],stream=True,timeout=(15,120)) as r:
            r.raise_for_status()
            with tmp.open("wb") as f:
                for chunk in r.iter_content(1024*1024):f.write(chunk)
        with tmp.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==data["xz_hash"]
        with tarfile.open(tmp,"r|xz") as tar:
            for member in tar:
                parts=Path(member.name).parts
                if len(parts)<4 or parts[1]!=prefix or parts[2] not in ("bin","lib","libexec") or not member.isfile():continue
                if member.name.lower().endswith(".pdb"):continue
                out=DEST.joinpath(*parts[2:]);assert out.resolve().is_relative_to(DEST.resolve())
                out.parent.mkdir(parents=True,exist_ok=True)
                with tar.extractfile(member) as src,out.open("wb") as dst:shutil.copyfileobj(src,dst,2**20)
        complete.write_text(data["xz_hash"]+"\n",encoding="ascii");tmp.unlink()
        print("Extracted",package,VERSION,flush=True)
if __name__=="__main__":prepare()
