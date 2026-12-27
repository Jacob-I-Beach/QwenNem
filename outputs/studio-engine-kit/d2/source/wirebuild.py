"""Prepare a separate research reader preserving the tool schema's field order."""
from build import file_hash,vc,compiler,tc,ROOT,SRC
import difflib,sys,os,shutil,json,subprocess
location=ROOT/'wire-reader'
def prepare():
    if not location.exists():shutil.copytree(SRC,location)
    f='src/capture27.rs'
    old=(SRC/f).read_text('utf8')
    original='    let q=serve::chat_request(&serde_json::to_vec(v)?)?;'
    assert old.count(original)==1
    new=old.replace(original,'''    // JSON Value sorts object fields when the preserve_order feature is absent.
    // Parse original wire bytes so the client order reaches the template unchanged.
    let q=if let Some(raw)=v["ordered_request"].as_str() {
        let check:Value=serde_json::from_str(raw)?;
        ensure!(check["messages"]==v["messages"] && check["tools"]==v["tools"],"wire mismatch");
        serve::chat_request(raw.as_bytes())?
    }else{serve::chat_request(&serde_json::to_vec(v)?)?};''')
    (location/f).write_bytes(new.encode())
    delta=difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+f,tofile='b/'+f)
    (ROOT/'client-order.patch').write_bytes(''.join(delta).encode())
    return dict(parent=file_hash(ROOT/'reader.exe'),patch=file_hash(ROOT/'client-order.patch'),prior=file_hash(SRC/f),current=file_hash(location/f),lock=file_hash(location/'Cargo.lock'))
if __name__=='__main__':
    ledger=prepare()
    env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','PATHEXT','SYSTEMROOT','WINDIR','SYSTEMDRIVE','COMSPEC','TEMP','TMP','PROGRAMFILES','PROGRAMFILES(X86)','PROGRAMW6432','PROGRAMDATA','NUMBER_OF_PROCESSORS','PROCESSOR_ARCHITECTURE','HOMEDRIVE','HOMEPATH','USERNAME','USERPROFILE','APPDATA','LOCALAPPDATA'}}
    env.update(CARGO_HOME=str(tc/'cargo-home'),CARGO_TARGET_DIR=str(ROOT/'target'),CARGO_NET_OFFLINE='true',CARGO_BUILD_JOBS='4',RUSTFLAGS='-C target-cpu=x86-64-v3',CARGO_PROFILE_RELEASE_DEBUG='0',CARGO_INCREMENTAL='0',RUSTC=str(compiler.parent/'rustc.exe'))
    env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
    subprocess.run([os.environ['COMSPEC'],'/d','/c',str(ROOT/'build-native.cmd')],cwd=location,env=env,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
    dest=ROOT/'ordered.exe'
    shutil.copy2(ROOT/'target/release/rustingstrata.exe',dest)
    ledger.update(binary=file_hash(dest),compiler=file_hash(compiler.parent/'rustc.exe'))
    (ROOT/'wire-build.json').write_text(json.dumps(ledger,indent=2),'utf8')
    print('Built ordered reader',ledger['binary'])
