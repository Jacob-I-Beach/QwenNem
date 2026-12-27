from pathlib import Path
import hashlib,sys,json,shutil,time,os,difflib,subprocess
ROOT=Path(__file__).resolve().parent
D1=ROOT.parent/'2026-12-27-d1'
W=Path(json.loads((D1/'where.json').read_bytes())['rig']).parents[1]/'work'
def file_hash(f):return hashlib.sha256(f.read_bytes()).hexdigest()
SRC=ROOT/'reader';tc=W/'qwen4-backend/native-build';previous=D1/'reader'
compiler=tc/'toolchain/bin/cargo.exe'
vc=Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
def patch():
    pin=json.loads((D1/'build.json').read_bytes())
    if not SRC.exists():shutil.copytree(previous,SRC)
    assert file_hash(SRC/'Cargo.lock')==pin['lock']
    file='src/capture27.rs'
    before=(previous/file).read_text('utf8')
    line='    if let Some(info)=v.get("swap"){'
    assert before.count(line)==1
    after=before.replace(line,(ROOT/'score-native.rs').read_text('utf8').rstrip()+'\n'+line)
    (SRC/file).write_bytes(after.encode())
    diff=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/'+file,tofile='b/'+file))
    (ROOT/'score.patch').write_bytes(diff.encode())
    return dict(source=pin['source'],parent=pin['binary'],lock=pin['lock'],patch=file_hash(ROOT/'score.patch'),prior=file_hash(previous/file),current=file_hash(SRC/file))
if __name__=='__main__':
    rec=patch()
    if sys.argv[1]=='check':print(rec);raise SystemExit
    env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','PATHEXT','SYSTEMROOT','WINDIR','SYSTEMDRIVE','COMSPEC','TEMP','TMP','USERPROFILE','APPDATA','LOCALAPPDATA','PROGRAMFILES','PROGRAMFILES(X86)','PROGRAMW6432','PROGRAMDATA','NUMBER_OF_PROCESSORS','PROCESSOR_ARCHITECTURE','HOMEDRIVE','HOMEPATH','USERNAME'}}
    env.update(CARGO_HOME=str(tc/'cargo-home'),CARGO_TARGET_DIR=str(ROOT/'target'),CARGO_NET_OFFLINE='true',CARGO_BUILD_JOBS='4',RUSTFLAGS='-C target-cpu=x86-64-v3',CARGO_PROFILE_RELEASE_DEBUG='0',CARGO_INCREMENTAL='0',RUSTC=str(compiler.parent/'rustc.exe'))
    env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
    cmd=ROOT/'build-native.cmd'
    cmd.write_bytes(f'@echo off\r\ncall "{vc}" >nul\r\nif errorlevel 1 exit /b 1\r\n"{compiler}" build --offline --locked --release --bin rustingstrata\r\nexit /b %errorlevel%\r\n'.encode('ascii'))
    print('Building',time.ctime(),flush=True)
    rc=subprocess.run([os.environ['COMSPEC'],'/d','/c',str(cmd)],cwd=SRC,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
    rc.check_returncode()
    shutil.copy2(ROOT/'target/release/rustingstrata.exe',ROOT/'reader.exe')
    rec.update(binary=file_hash(ROOT/'reader.exe'),compiler=file_hash(compiler.parent/'rustc.exe'))
    (ROOT/'build.json').write_text(json.dumps(rec,indent=2),'utf8')
    print('ready',rec['binary'],time.ctime())
