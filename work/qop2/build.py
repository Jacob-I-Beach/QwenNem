"""Offline rebuild against a clean tree at the exact release revision. Never write to the daily install."""
from pathlib import Path
import difflib,zipfile,subprocess,os,shutil,json,hashlib,sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];ENGINE=HERE/'engine'
SOURCE=ROOT/'work/qwen4-divergence/engine'
BUILD=ROOT/'work/qwen4-backend/native-build'
OUT=ROOT/'outputs/Qwen4-routing-observer'
REV='b53d6db13f420be53b160add1aae7c4763d2f278'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def once(s,x,y):
    if s.count(x)!=1:raise ValueError((x,s.count(x)))
    return s.replace(x,y,1)
def patch():
    OUT.mkdir(parents=True,exist_ok=True)
    assert subprocess.check_output(['git','-C',str(SOURCE),'rev-parse','HEAD'],text=True).strip()==REV
    archive=HERE/'base.zip'
    if not archive.exists():subprocess.run(['git','-C',str(SOURCE),'archive','--format=zip','-o',str(archive),REV],check=True)
    with zipfile.ZipFile(archive) as z:
        if not ENGINE.exists():
            for p in z.namelist():assert (ENGINE/p).resolve().is_relative_to(ENGINE.resolve())
            z.extractall(ENGINE)
        def get(f):return z.read('src/'+f).decode('utf-8').replace('\r\n','\n') if 'src/'+f in z.namelist() else ''
        code={'observer.rs':(HERE/'observer.rs').read_text(encoding='utf8'),'lib.rs':get('lib.rs')+'\npub mod observer;\n'}
        s=get('gpu_model.rs')
        s=once(s,'    pub cache: Option<ExpertCache>,','''    pub cache: Option<ExpertCache>,
    // Separate storage for single-device research only. The router still runs at native k.
    observer_scores: Option<Buf>,''')
        s=once(s,'        Ok(GpuModel { m, gpu, layers,','''        let observer_scores=if std::env::var_os("LOCAL_ROUTER_SHADOW").is_some() {
            anyhow::ensure!(c.n_expert==256 && c.n_expert_used==8 && c.n_layer==40,"Unexpected research model");
            Some(gpu.alloc(4*TMAX*256*40)?)
        } else {None};
        Ok(GpuModel { observer_scores, m, gpu, layers,''')
        s=once(s,'                    if fast { route()?; }','''                    if fast { route()?; }
                    // Copy on the same stream only after the native route consumed its input.
                    if il<c.n_layer && let Some(dst)=&self.observer_scores {
                        let span=4*nt*c.n_expert;
                        g.dtod(&self.bufs["rl"],0,dst,il*span,span)?;
                    }''')
        s=once(s,'    fn verify_greedy(&mut self, tokens:', '''    pub fn observer_begin(&self,logits:&[f32],mtp:bool)->anyhow::Result<()> {
        if std::env::var_os("LOCAL_ROUTER_OBSERVE").is_none(){return Ok(())}
        let c=&self.m.cfg;
        let cache=self.cache.as_ref().ok_or_else(||anyhow::anyhow!("No expert cache"))?;
        anyhow::ensure!(c.n_expert==256 && c.n_expert_used==8 && c.n_layer==40 && self.first==0 && self.next.is_none() && !cache.fully_resident(),"Unsupported observation geometry");
        let placement:Vec<Vec<usize>>=(0..=c.n_layer).map(|i|{
            if cache.layer(i).is_none(){return Vec::new()}
            (0..c.n_expert).filter(|&e| cache.resident(i,e)).collect()
        }).collect();
        crate::observer::begin(self.pos,logits,mtp,&placement,self.observer_scores.is_some(),c.router_sigmoid,c.expert_weights_scale)
    }

    fn verify_greedy(&mut self, tokens:''')
        s=once(s,'''        let n = keep(&am);
        let t3 = prof.then(std::time::Instant::now);
        self.after_forward(nt)?;''','''        let n = keep(&am);
        if crate::observer::enabled(){
            let scores=g.get::<f32>(&t.logits,0,(n+1)*nvoc)?;
            let gates=if let Some(b)=&self.observer_scores {
                Some(g.get::<f32>(b,0,40*256*nt)?)
            }else{None};
            crate::observer::verified(self.pos,nt,n,&scores,nvoc,gates.as_deref())?;
        }
        let t3 = prof.then(std::time::Instant::now);
        self.after_forward(nt)?;
        crate::observer::clear();''')
        s=once(s,'                let r = w.routing(il);\n                self.mailbox_reads','''                let r = w.routing(il);
                if crate::observer::enabled(){crate::observer::observe_layer(count-nt,nt,il,k,&r)?;}
                self.mailbox_reads''')
        code['gpu_model.rs']=s
        m=get('main.rs')
        m=once(m,"    let eos = tok.eos_ids();\n    // " + chr(96)+"ahead"+chr(96)+":",'''    if let Runner::Gpu(g)=r {g.observer_begin(&logits,mtp)?;}
    let eos = tok.eos_ids();
    // '''+chr(96)+"ahead"+chr(96)+":")
        m=once(m,'    Ok((out, stopped))\n}', '    rusting_strata::observer::end(&out)?;\n    Ok((out, stopped))\n}')
        code['main.rs']=m
        diff=[]
        for name,data in code.items():
            path=ENGINE/'src'/name;old=get(name)
            path.write_bytes(data.encode())
            diff.extend(difflib.unified_diff(old.splitlines(keepends=True),data.splitlines(keepends=True),fromfile=('a/src/'+name if old else '/dev/null'),tofile='b/src/'+name))
        (OUT/'observer.patch').write_bytes(''.join(diff).encode())
        shutil.copyfile(ENGINE/'LICENSE.md',OUT/'LICENSE.md')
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
    print('Building pinned observer using local offline toolchain',flush=True)
    with (HERE/'build.log').open('wb') as log:
        status=subprocess.run([os.environ['ComSpec'],'/d','/c',str(cmd)],cwd=ENGINE,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    if status.returncode:raise RuntimeError((HERE/'build.log').read_text(encoding='utf8',errors='replace')[-3000:])
    exe=HERE/'observer.exe';shutil.copyfile(target/'release/rustingstrata.exe',exe)
    save(OUT/'build.json',{'release':'1.8.0','commit':REV,'license':'RustingStrata License 1.0','original_author':'Vasyl Trefilov',
        'patch_sha256':sha(OUT/'observer.patch'),'binary_sha256':sha(exe),'source_archive_sha256':sha(HERE/'base.zip'),
        'cargo_lock_sha256':sha(ENGINE/'Cargo.lock'),'rustc':subprocess.check_output([str(tool/'rustc.exe'),'--version'],text=True).strip(),
        'modifications':'Read-only copying of pre-normalization router scores into a private buffer. Optional numeric observations for single-device greedy decode. No model choice or compiled CUDA source edits.'})
    print('Ready',sha(exe),flush=True)
if __name__=='__main__':
    patch();build()
