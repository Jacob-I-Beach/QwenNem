"""Uses RustingStrata by Vasyl Trefilov. Opt-in paths for independent, single-user research."""
from paths18 import *
import compile18 as b,zipfile
def once(t,a,v):
    assert t.count(a)==1,(a,t.count(a))
    return t.replace(a,v,1)
def stage():
    b.extract()
    with zipfile.ZipFile(ARCH)as z:
        def source(n):return z.read('src/'+n+'.rs').decode().replace('\r\n','\n')
        def addition(n):return (H/(n+'18.rs')).read_text(encoding='utf8')
        ec=source('expert_cache')
        ec=once(ec,'pub struct ExpertCache {','pub struct ExpertCache {\n    anchor18: Option<Snapshot18>,')
        ec=once(ec,'= ExpertCache { pools, specs:','= ExpertCache { anchor18:None, pools, specs:')
        ec=ec.replace('ExpertCache {\n            pools','ExpertCache {\n            anchor18:None, pools')
        ec=once(ec,'        for p in 0..self.pools.len() {\n            let mut hot:', '''        let locked=self.anchor18.as_ref().map_or(0,|a|a.locked);
        for p in 0..self.pools.len() {
            let mut hot:''')
        ec=once(ec,'.filter(|&i| self.layers[i / n].as_ref().is_some_and(|l| l.pool == p && l.table[i % n] < 0))','.filter(|&i| (locked==0 || (locked>>(i/n))&1==0) && self.layers[i / n].as_ref().is_some_and(|l| l.pool == p && l.table[i % n] < 0))')
        ec=once(ec,'            let cnt = |s: usize, me: &Self|','            if locked!=0{cold.retain(|&s| (locked>>self.pools[p].owner[s].0)&1==0);}\n            let cnt = |s: usize, me: &Self|')
        ec+='\n'+addition('cache')
        gpu=source('gpu_model')+'\n'+addition('gpu')
        m=source('main')
        a='            let tpl = template(&g);\n            // The video'
        m=once(m,a,'''            let tpl = template(&g);
            if let Some(path)=std::env::var_os("Q18_JOB"){
                let Runner::Gpu(ref mut gpu)=r else {anyhow::bail!("GPU required")};
                return run18::run(gpu,&tok,&tpl,std::path::Path::new(&path));
            }
            // The video''')
        a='                let logits;\n                if serve::gone(&w)'
        m=once(m,a,'''                let logits;
                if std::env::var_os("Q18_PROFILE").is_some(){
                    let Runner::Gpu(g)=&mut *r else{anyhow::bail!("GPU required")};
                    g.begin18()?;g.placement18("before");
                }
                if serve::gone(&w)''')
        a='                _live.prefill_cached(cached);'
        m=once(m,a,'''                if std::env::var_os("Q18_PROFILE").is_some(){
                    if let Runner::Gpu(g)=&*r {g.placement18("prefilled");}
                    let mut sig=14695981039346656037u64;
                    let mut best=0;
                    for (j,&v)in logits.iter().enumerate(){
                        sig=(sig^(v.to_bits()as u64)).wrapping_mul(1099511628211);
                        if v>logits[best]{best=j;}
                    }
                    eprintln!("Q18LOGIT {sig} {best}");
                }
'''+a)
        a='            let mut last = serve::Last { at: created,'
        m=once(m,a,'            if std::env::var_os("Q18_PROFILE").is_some() && let Runner::Gpu(g)=&*r { g.placement18("after"); }\n'+a)
        for n,txt in [('expert_cache',ec),('gpu_model',gpu),('main','mod run18;\n'+m),('run18',addition('run'))]:
            (SRC/'src'/(n+'.rs')).write_bytes(txt.encode())
    b.patchlog('study')
if __name__=='__main__':
    stage();b.build('study')
