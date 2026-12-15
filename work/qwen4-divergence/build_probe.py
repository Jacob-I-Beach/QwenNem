"""Build the local, opt-in diagnostic. The ordinary server uses its original executable."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREVIOUS=HERE.parent/"qwen4-backend"
OUT=ROOT/"outputs/Qwen4-divergence-study"
def main(shared=False):
    build=PREVIOUS/"native-build";tool=build/"toolchain";engine=HERE/("shared-prefix-engine" if shared else "engine")
    vc=Path("C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat")
    commit=subprocess.check_output(["git","-C",str(engine),"rev-parse","HEAD"],text=True).strip()
    assert commit=="b53d6db13f420be53b160add1aae7c4763d2f278" and vc.is_file()
    cargo=tool/"bin/cargo.exe"
    if not cargo.is_file():
        subprocess.run([os.sys.executable,str(PREVIOUS/"portable_rust.py")],check=True)
    env=dict(os.environ,CARGO_HOME=str(build/"cargo-home"),CARGO_TARGET_DIR=str(build/"target"),RUSTFLAGS="-C target-cpu=x86-64-v3",
             CARGO_PROFILE_RELEASE_DEBUG="0",CARGO_BUILD_JOBS="4",RUSTC=str(tool/"bin/rustc.exe"),CARGO_INCREMENTAL="0")
    env["PATH"]=str(tool/"bin")+os.pathsep+env.get("PATH","")
    cmd=HERE/("build-shared.cmd" if shared else "build-probe.cmd")
    cmd.write_text(f'@echo off\ncall "{vc}" >nul\nif errorlevel 1 exit /b 1\n"{cargo}" build --release --locked --bin rustingstrata\nexit /b %errorlevel%\n',encoding="ascii")
    logfile=HERE/("build-shared.log" if shared else "build.log")
    with logfile.open("wb") as log:
        status=subprocess.run([os.environ["ComSpec"],"/d","/c",str(cmd)],cwd=engine,env=env,stdout=log,stderr=subprocess.STDOUT)
    if status.returncode:raise RuntimeError(logfile.read_text(encoding="utf8",errors="replace")[-2600:])
    dest=OUT/"runtime";dest.mkdir(parents=True,exist_ok=True)
    binary=dest/("rustingstrata-replay.exe" if shared else "rustingstrata-probe.exe")
    shutil.copy2(build/"target/release/rustingstrata.exe",binary);shutil.copy2(engine/"LICENSE.md",dest/"LICENSE.md")
    subprocess.run(["git","-C",str(engine),"add","-N","--","src/decision_probe.rs"],check=True)
    patch=subprocess.check_output(["git","-C",str(engine),"diff","--no-ext-diff","--","src"])
    (dest/("shared-prefix-and-tensors.patch" if shared else "decision-probe.patch")).write_bytes(patch)
    (dest/"README.txt").write_text("Uses RustingStrata by Vasyl Trefilov. Vasyl Trefilov is the author of RustingStrata. These modified research builds use the included RustingStrata License 1.0. They are based on release 1.8.0, commit "+commit+". The first patch instruments observed target logits and existing expert-routing mailboxes. Optional experimental controls bypass the draft during decode or replace one chosen token. The second patch adds shared-prefix replay and the separately verified read-only tensor bindings. The diagnostics are enabled through the research process environment and matching input length. Everyday chat uses its separate released executable. See the study harness and frozen protocols for the measured configurations.\n",encoding="utf-8")
    with binary.open("rb") as f:print("Diagnostic built",hashlib.file_digest(f,"sha256").hexdigest(),flush=True)
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument("--shared",action="store_true")
    main(parser.parse_args().shared)
