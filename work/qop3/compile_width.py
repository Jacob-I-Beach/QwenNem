from pathlib import Path
import shutil,os,subprocess,sys,hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=ROOT/"work/qop2"
sys.path.insert(0,str(PREV))
from build import REV,BUILD,save,sha
OUT=ROOT/"outputs/Qwen4-routing-observer/width-pilot"
ENGINE=HERE/"engine"
def build():
    tool=BUILD/'toolchain/bin'
    compiler=tool/'cargo.exe'
    vc=Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
    assert compiler.is_file() and vc.is_file()
    target=HERE/'target'
    env=dict(os.environ,CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(target),CARGO_HOME=str(BUILD/'cargo-home'),CARGO_BUILD_JOBS='4',
        RUSTFLAGS='-C target-cpu=x86-64-v3',CARGO_PROFILE_RELEASE_DEBUG='0',CARGO_INCREMENTAL='0',RUSTC=str(tool/'rustc.exe'))
    env['PATH']=str(tool)+os.pathsep+env['PATH']
    cmd=HERE/'build.cmd'
    cmd.write_text(f'@echo off\ncall "{vc}" >nul\nif errorlevel 1 exit /b 1\n"{compiler}" build --offline --locked --release --bin rustingstrata\nexit /b %errorlevel%\n',encoding='ascii')
    print('Building research routing variants using local offline toolchain',flush=True)
    with (HERE/'build.log').open('wb') as log:
        status=subprocess.run([os.environ['ComSpec'],'/d','/c',str(cmd)],cwd=ENGINE,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    if status.returncode:raise RuntimeError((HERE/'build.log').read_text(encoding='utf8',errors='replace')[-3000:])
    exe=HERE/'width.exe';shutil.copyfile(target/'release/rustingstrata.exe',exe)
    save(OUT/'build.json',{'release':'1.8.0','commit':REV,'license':'RustingStrata License 1.0','original_author':'Vasyl Trefilov',
        'patch_sha256':sha(OUT/'width.patch'),'binary_sha256':sha(exe),'source_archive_sha256':sha(PREV/'base.zip'),
        'cargo_lock_sha256':sha(ENGINE/'Cargo.lock'),'rustc':subprocess.check_output([str(tool/'rustc.exe'),'--version'],text=True).strip(),
        'modifications':'Controlled Qwen4 routed count and separate reference denominator in CUDA. Optional read-only measurement. Single-device CUDA research only. No changes to model files.'})
    print('Ready',sha(exe),flush=True)

if __name__=='__main__':build()
