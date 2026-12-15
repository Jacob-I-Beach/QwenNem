"""No change to the installed engine or model. Build only from the locked archive."""
from paths17 import *
import compile17 as build,zipfile
def once(s,a,b):
    assert s.count(a)==1,(s.count(a),a)
    return s.replace(a,b,1)
def stage():
    build.extract()
    with zipfile.ZipFile(ARCH)as z:
        source=lambda n:z.read('src/'+n).decode().replace('\r\n','\n')
        g=source('gpu_model.rs')
        a='    pub cache: Option<ExpertCache>,'
        g=once(g,a,a+'\n    signal17: Option<Probes17>,')
        a='        Ok(GpuModel { m, gpu, layers,'
        g=once(g,a,'''        let signal17=if std::env::var_os("Q17_JOB").is_some(){
            anyhow::ensure!(c.hc_n==4 && c.n_embd==2048 && c.hc_rank==256 && c.n_ff_shexp==512 && c.n_layer==40 && c.n_expert==256 && c.n_expert_used==8 && gpu.name()=="cuda" && ns==1,"unsupported intervention geometry");
            Some(Probes17{state:gpu.alloc(4*SIZE17*DEPTH17.len())?,staged:gpu.alloc(4*SIZE17)?,action:std::cell::Cell::new((0,0))})
        }else{None};
        Ok(GpuModel {signal17, m, gpu, layers,''')
        a='        if !self.lora_host {\n            // The RoPE path'
        g=once(g,a,'''        if self.signal17.as_ref().is_some_and(|q|q.action.get().0!=0){return self.forward(nt,gq,None);}
        if !self.lora_host {
            // The RoPE path''')
        a='                match (&l.post_norm, &l.hc) {'
        g=once(g,a,'                self.point17(il,0,nt)?;\n'+a)
        a='            rot_h()?;\n        }\n        {\n            match &l.ffn {'
        g=once(g,a,'            self.point17(il,1,nt)?;\n'+a)
        a='                    let (sh, sg) = match shared'
        g=once(g,a,'                    self.point17(il,2,nt)?;\n'+a)
        a="                    // Deferred into the next layer's hc_read"
        g=once(g,a,'                    self.point17(il,3,nt)?;\n'+a)
        g+='\n'+(H/'points17.rs').read_text('utf8')
        m=source('main.rs')
        a="            let tpl = template(&g);\n            // The video's vision tokens"
        m=once(m,a,'''            let tpl = template(&g);
            if let Some(path)=std::env::var_os("Q17_JOB"){
                let Runner::Gpu(ref mut gpu)=r else {anyhow::bail!("GPU required")};
                return run17::run(gpu,&tok,&tpl,std::path::Path::new(&path));
            }
            // The video's vision tokens''')
        for key,at in [('            let mut prefilled = false;','before'),('                _live.prefill_cached(cached);','prefilled'),('            let mut last = serve::Last { at: created,','after')]:
            m=once(m,key,'            if let Runner::Gpu(g) = &*r { g.expert_fingerprint17("'+at+'"); }\n'+key)
        m=once(m,'decode(r, tok, e.mtp() > 0, &mut smp, logits, n, think_cap,','decode(r, tok, e.mtp() > 0 && std::env::var_os("Q17_NODRAFT").is_none(), &mut smp, logits, n, think_cap,')
        for path,s in [('main.rs','mod run17;\n'+m),('gpu_model.rs',g),('run17.rs',(H/'run17.rs').read_text(encoding='utf8'))]:
            (SRC/'src'/path).write_bytes(s.encode())
    build.patchlog('experiment')
if __name__=='__main__':stage();build.build('experiment')
