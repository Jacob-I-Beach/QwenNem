"""Rebuild RustingStrata by Vasyl Trefilov in an isolated directory from the verified local archive."""
from paths18 import *
import zipfile,subprocess,difflib
prior=read(O/'Qwen4-routing-observer/build.json')
tc=ROOT/'work/qwen4-backend/native-build'
compiler=tc/'toolchain/bin/cargo.exe'
vc=Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
def extract():
    assert sha(ARCH)==prior['source_archive_sha256']
    with zipfile.ZipFile(ARCH)as z:
        if not SRC.exists():
            for name in z.namelist():assert (SRC/name).resolve().is_relative_to(SRC.resolve())
            z.extractall(SRC)
    OUT.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(SRC/'LICENSE.md',OUT/'LICENSE.md')
def patchlog(tag):
    diff=[]
    with zipfile.ZipFile(ARCH)as z:
        for p in (SRC/'src').rglob('*'):
            if p.suffix not in ('.rs','.cu'):continue
            key=p.relative_to(SRC).as_posix()
            a=z.read(key).decode('utf8').replace('\r\n','\n')if key in z.namelist()else''
            b=p.read_text(encoding='utf8')
            if a!=b:diff.extend(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/'+key if a else '/dev/null',tofile='b/'+key))
    if tag=='original':assert not diff
    else:(OUT/(tag+'.patch')).write_bytes(''.join(diff).encode())
def build(tag):
    extract();patchlog(tag)
    assert vc.exists()and compiler.exists()and sha(SRC/'Cargo.lock')==prior['cargo_lock_sha256']
    env=dict(os.environ,CARGO_HOME=str(tc/'cargo-home'),CARGO_TARGET_DIR=str(H/'target'),CARGO_NET_OFFLINE='true',CARGO_BUILD_JOBS='4',RUSTFLAGS='-C target-cpu=x86-64-v3',CARGO_PROFILE_RELEASE_DEBUG='0',CARGO_INCREMENTAL='0',RUSTC=str(compiler.parent/'rustc.exe'))
    env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
    cmd=H/'native.cmd'
    cmd.write_text(f'@echo off\ncall "{vc}" >nul\nif errorlevel 1 exit /b 1\n"{compiler}" build --offline --locked --release --bin rustingstrata\nexit /b %errorlevel%\n',encoding='ascii')
    print('Building',tag,now(),'free MiB',shutil.disk_usage(ROOT).free//2**20,flush=True)
    filename=H/(tag+'-build.log')
    with filename.open('wb')as log:
        proc=subprocess.run([os.environ['COMSPEC'],'/d','/c',str(cmd)],cwd=SRC,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    if proc.returncode:raise RuntimeError(filename.read_text(encoding='utf8',errors='replace')[-2900:])
    dest=H/(tag+'.exe');shutil.copyfile(H/'target/release/rustingstrata.exe',dest)
    save(OUT/(tag+'-build.json'),dict(upstream='RustingStrata by Vasyl Trefilov',commit=prior['commit'],archive=sha(ARCH),lock=sha(SRC/'Cargo.lock'),release=prior['release'],compiler=prior['rustc'],name=tag,digest=sha(dest),patch=None if tag=='original'else sha(OUT/(tag+'.patch')),changes='Unmodified rebuild'if tag=='original'else 'Opt-in single expert execution path interventions, selective retention and project-level cache restoration in an isolated local research process, with no modified weight files. No modification to the deployed model or application.'))
    print('Built',tag,sha(dest),'free MiB',shutil.disk_usage(ROOT).free//2**20,now(),flush=True)
if __name__=='__main__':build(sys.argv[1])
