"""Isolated offline diagnostic. No modification of Studio or its cached reader."""
from inventory import *
import subprocess,shutil,difflib
SRC=ROOT/'reader';tc=W/'qwen4-backend/native-build';previous=W/'qop28/engine'
compiler=tc/'toolchain/bin/cargo.exe'
vc=Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
def patch():
    if not SRC.exists():shutil.copytree(previous,SRC)
    pin=json.loads((O/'Qwen4-student-r4/r4-build.json').read_bytes())
    assert file_hash(SRC/'Cargo.lock')==pin['lock']
    name='src/gpu_model/prefill.rs'
    cur=(previous/name).read_text('utf8')
    a=cur.index('            if (il==35 || (il>=36')
    b=cur.index('            if trace {',a)
    txt=cur[:a]+'''            if std::env::var_os("RS27_JOB").is_some() && let Some(dir)=std::env::var_os("RS27_DEST") {
                use std::io::Write as _;
                anyhow::ensure!(d==8192 && pos0==0 && t<=1024 && t>0 && x==base, "boundary shape or chunk mismatch");
                let full=matches!(il, 7 | 15 | 23 | 24 | 27 | 31 | 35 | 38 | 39) || std::env::var_os("D1_FULL").is_some();
                let mut bytes=vec![0u8;4*d*(if full {t} else {1})];
                g.dtoh(&pf.slab,if full {0} else {4*d*(t-1)},&mut bytes)?;
                std::fs::OpenOptions::new().append(true).create(true).open(std::path::Path::new(&dir).join(format!("x{il}.f32")))?.write_all(&bytes)?;
            }
'''+cur[b:]
    at=txt.index('            if trace {',a)
    txt=txt[:at]+'''            if let Some((row,data))=crate::d1::take(il as usize,t) {
                anyhow::ensure!(d==8192 && pos0==0 && x==base && t<=1024);
                g.htod(&data,&pf.slab,row*d*4)?;
            }
'''+txt[at:]
    (SRC/name).write_bytes(txt.encode())
    diff=''.join(difflib.unified_diff(cur.splitlines(True),txt.splitlines(True),fromfile='a/'+name,tofile='b/'+name))
    extra=(ROOT/'d1.rs').read_text('utf8')
    main=(previous/'src/capture27.rs').read_text('utf8')
    before="    let logits=g.prefill(&ids)?;"
    assert main.count(before)==1
    main=main.replace(before,"""    if let Some(info)=v.get("swap"){
        let q: [u64;4]=serde_json::from_value(info.clone())?;
        rusting_strata::d1::prepare(Path::new(&std::env::var("D1_SOURCE")?),q[0]as usize,q[1],q[2]as usize,q[3]as usize,ids.len())?;
    }
    let logits=g.prefill(&ids)?;
    ensure!(rusting_strata::d1::empty(),"patch not applied");""")
    at=main.index('    writeln!(out,')
    main=main[:at]+"""    let one=tok.encode("1")?;let two=tok.encode("2")?;
    ensure!(one==vec![16] && two==vec![17],"unexpected label tokens");
"""+main[at:]
    main=main.replace('"probe":pref','"pair":[logits[16],logits[17]],"probe":pref')
    lib=(previous/'src/lib.rs').read_text('utf8')+"\npub mod d1;\n"
    for file,contents in [('src/d1.rs',extra),('src/capture27.rs',main),('src/lib.rs',lib)]:
        before=(previous/file).read_text('utf8') if (previous/file).exists()else ''
        (SRC/file).write_bytes(contents.encode())
        diff+=''.join(difflib.unified_diff(before.splitlines(True),contents.splitlines(True),fromfile=('a/'+file if before else '/dev/null'),tofile='b/'+file))
    file="src/gguf.rs"
    before=(previous/file).read_text("utf8")
    orig=next(line for line in before.splitlines()if "unrecognized trial tensor" in line)
    names=sorted(r['name']for r in meta['rows'] if r['layer']in range(32,40) and r['storage_family'].split('.')[0] in ("attn_output","attn_q","attn_k","attn_v","ssm_out","ffn_down_shexp","ffn_gate_shexp"))
    assert len(names)==30
    new=" || ".join('name=="'+n+'"'for n in names)
    contents=before.replace(orig,'            anyhow::ensure!(('+new+') && binding.ty==8,"unrecognized trial tensor");')
    (SRC/file).write_bytes(contents.encode())
    diff+=''.join(difflib.unified_diff(before.splitlines(True),contents.splitlines(True),fromfile='a/'+file,tofile='b/'+file))
    (ROOT/'boundaries.patch').write_bytes(diff.encode())
    return dict(source=pin['commit'],parent=pin['digest'],source_before=file_hash(previous/name),source_after=file_hash(SRC/name),lock=pin['lock'],patch=file_hash(ROOT/'boundaries.patch'))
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
