"""Two test-only RustingStrata hooks. The app installation and original checkpoint stay read-only."""
from base27 import *
import compile19 as cc,build19 as parent
# All these are Q8_0 and outside the original edited range.
NAMES=[native(i,n)for i in [38,39]for n in ['ffn_down_shexp','ffn_gate_shexp']]+[native(38,'ssm_out')]+[native(39,'attn_'+s)for s in ['q','k','v','output']]
def build():
    cc.H=H;cc.SRC=H/'engine';cc.OUT=OUT
    cc.extract()
    assert all(IDX[n]['ggml_type']==8 and not IDX[n]['differs_from_stock']for n in NAMES)
    for fn in ['expert_cache.rs','gpu_model.rs','main.rs','run18.rs','gguf.rs']:
        t=parent.check(P/'qop19/engine/src'/fn,O/'Qwen4-daily-controls','paired')
        if fn=='gguf.rs':
            line=next(x for x in t.splitlines()if 'unrecognized trial tensor'in x)
            spec=' || '.join('name=="'+k+'"'for k in NAMES)
            t=t.replace(line,'            anyhow::ensure!(('+spec+') && binding.ty==8,"unrecognized trial tensor");')
        if fn=='main.rs':
            match="            let tpl = template(&g);"
            assert t.count(match)==1
            t='mod capture27;\n'+t.replace(match,'''            let tpl = template(&g);
            if let Some(file)=std::env::var_os("RS27_JOB"){
                let Runner::Gpu(ref mut gpu)=r else {anyhow::bail!("GPU required")};
                return capture27::run(gpu,&tok,&tpl,std::path::Path::new(&file));
            }''')
        (cc.SRC/'src'/fn).write_bytes(t.encode())
    shutil.copyfile(H/'capture27.rs',cc.SRC/'src/capture27.rs')
    p=cc.SRC/'src/gpu_model/prefill.rs'
    import zipfile
    with zipfile.ZipFile(cc.ARCH)as ar:
        s=ar.read('src/gpu_model/prefill.rs').decode('utf8').replace('\r\n','\n')
    key='            pp.mark(&**g, pf_prof::MOE)?;\n            probe(&mut tr, "| ffn", &pf.slab, x, d, t)?;'
    assert s.count(key)==1
    # fixed layer boundary after a complete prefix. Only the dedicated job mode gets a path.
    s=s.replace(key,key+'''
            if il>=37 && il<=39 && std::env::var_os("RS27_JOB").is_some() && let Some(dir)=std::env::var_os("RS27_DEST") {
                use std::io::Write as _;
                anyhow::ensure!(d==8192 && pos0==0 && t<=1024 && x==base, "boundary shape or chunk mismatch");
                let mut bytes=vec![0u8;4*d*t];
                g.dtoh(&pf.slab,0,&mut bytes)?;
                std::fs::OpenOptions::new().append(true).create(true).open(std::path::Path::new(&dir).join(format!("x{il}.f32")))?.write_all(&bytes)?;
            }''')
    assert s.count('RS27_DEST')==1
    p.write_bytes(s.encode())
    cc.build('r3')
    meta=read(OUT/'r3-build.json');meta['changes']='In explicit synthetic job mode only, capture the four native residual streams after layers 37, 38 and 39. Read-only overlay restricted to nine Q8 targets. No router changes.';save(OUT/'r3-build.json',meta)
if __name__=='__main__':build()
