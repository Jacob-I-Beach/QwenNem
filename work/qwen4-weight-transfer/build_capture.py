"""Build a local read-only training probe using the existing pinned native engine and toolchain."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
WORK=HERE.parent
depot=WORK/"qwen4-backend/native-build"
source=WORK/"qwen4-backend/strata-research"
dest=HERE/"engine"
dest.mkdir(exist_ok=True)
for n in ("Cargo.toml","Cargo.lock","build.rs","LICENSE.md"):
    if (source/n).exists():shutil.copy2(source/n,dest/n)
for name in ("src",".cargo","tools","examples","tests"):
    if (source/name).is_dir():shutil.copytree(source/name,dest/name,dirs_exist_ok=True)
gpu=dest/"src/gpu_model.rs";gpu.write_bytes(gpu.read_bytes()+b'\ninclude!("weight_mix_gpu.rs");\n')
shutil.copy2(HERE/"mixer_gpu.rs",dest/"src/weight_mix_gpu.rs")
shutil.copy2(HERE/"collect.rs",dest/"src/weight_capture.rs")
main=dest/"src/main.rs";text=main.read_text(encoding="utf-8")
needle="            let tpl = template(&g);\n            // The video's vision tokens"
assert text.count(needle)==1
text=text.replace(needle,'''            let tpl = template(&g);
            if let Some(job)=std::env::var_os("STRATA_LOCAL_WEIGHT_JOB") {
                let Runner::Gpu(ref mut gpu)=r else {anyhow::bail!("Weight capture requires a GPU runner")};
                return weight_capture::run(gpu,&tok,&tpl,std::path::Path::new(&job));
            }
            // The video's vision tokens''')
main.write_text("mod weight_capture;\n"+text,encoding="utf-8")
tool=depot/"toolchain";cargo=tool/"bin/cargo.exe"
vc=Path("C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat")
script=HERE/"build.cmd";script.write_text(f'@echo off\ncall "{vc}" >nul\nif errorlevel 1 exit /b 1\n"{cargo}" build --release --locked --bin rustingstrata\nexit /b %errorlevel%\n',encoding="ascii")
env=dict(os.environ,CARGO_HOME=str(depot/"cargo-home"),CARGO_TARGET_DIR=str(depot/"target"),RUSTFLAGS="-C target-cpu=x86-64-v3",
         CARGO_PROFILE_RELEASE_DEBUG="0",CARGO_BUILD_JOBS="4",RUSTC=str(tool/"bin/rustc.exe"),CARGO_INCREMENTAL="0")
env["PATH"]=str(tool/"bin")+os.pathsep+env["PATH"]
with (HERE/"build.log").open("wb") as log:
    proc=subprocess.run([os.environ["ComSpec"],"/d","/c",str(script)],cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
if proc.returncode:raise RuntimeError((HERE/"build.log").read_text(errors="replace")[-2400:])
exe=HERE/"rustingstrata-weight-capture.exe";shutil.copy2(depot/"target/release/rustingstrata.exe",exe)
print("Capture engine built",hashlib.sha256(exe.read_bytes()).hexdigest(),flush=True)
