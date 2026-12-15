"""Maintain the experimental delta as an applyable patch against the trusted local release archive."""
from paths13 import *
import zipfile
from compile13 import extract,patchlog
def once(s,x,y):
    assert s.count(x)==1, (x,s.count(x))
    return s.replace(x,y,1)
def generate():
    extract()
    with zipfile.ZipFile(ARCH)as z:
        content=lambda p:z.read('src/'+p).decode('utf8').replace('\r\n','\n')
        s=content('gpu_model.rs')
        s=once(s,'mod prefill;','mod prefill;\nmod phase;')
        s=once(s,'    pf: Option<prefill::Scratch>,','    pf: Option<prefill::Scratch>,\n    phase: Option<phase::Plan>,')
        s=once(s,'        // Each slot\'s \x60save_state\x60 copy, before the expert plan so that it leaves room for them (one slot allocates it','''        // In the isolated CUDA text experiment, size persistent attention and mixer
        // workspaces for the full chunk but initialize the cache at the decode capacity.
        let (pf,phase)=if let Ok(size)=std::env::var("RS_PHASE_SMALL") {
            let small: usize=size.parse()?;
            ensure!(gpu.name()=="cuda" && !grow && ctx==135168 && chunk==4096 && ns==1 && range.start==0 && last &&
                qsa_on && c.n_layer==40 && c.n_expert==256 && c.n_expert_used==8 && m.loras.is_empty() &&
                c.eagle3.is_none() && c.dflash.is_none() && c.hc_n>0 && small<=2048 && small>=256,
                "phase test requires pinned single-slot Qwen4 text setup");
            gpu.sync_freed()?;
            let big=pf.expect("prefill scratch");
            let bytes=big.bytes();
            drop(big);
            gpu.sync_freed()?;
            let narrow=prefill::Scratch::new(m,&*gpu,small)?;
            let plan=phase::Plan::new(&narrow,chunk,bytes)?;
            eprintln!("PHASE13 setup small={} wide={} held_bytes={} wide_bytes={} available={} threshold={}",
                small,chunk,plan.minimum,plan.peak,plan.extra,plan.threshold);
            (Some(narrow),Some(plan))
        }else{(pf,None)};
        // Each slot's \x60save_state\x60 copy, before the expert plan so that it leaves room for them (one slot allocates it''')
        s=once(s,'        Ok(GpuModel { m, gpu, layers,','        Ok(GpuModel { phase, m, gpu, layers,')
        p=content('gpu_model/prefill.rs')
        p=once(p,'''        let reused = self.cache_begin(tokens, keep)?;
        if sys > reused {''','''        anyhow::ensure!(!self.phase.is_some_and(|z| z.failed),"restart the isolated phase worker after a device failure");
        let reused = self.cache_begin(tokens, keep)?;
        let previous=self.phase_in(tokens.len()-reused,reused)?;
        let outcome=(|| -> anyhow::Result<(Vec<f32>,usize)> {
        if sys > reused {''')
        p=once(p,'''        Ok((logits, reused))
    }

    /// The start of''','''        Ok((logits, reused))
        })();
        // The complete prompt has been evaluated and logits live on the host.
        // Restore the decode arrangement even on a returned prefill error.
        if let Some(budget)=previous { self.phase_out(budget)?; }
        outcome
    }

    /// The start of''')
        for name,text in [('gpu_model.rs',s),('gpu_model/prefill.rs',p),('gpu_model/phase.rs',(H/'phase.rs').read_text(encoding='utf8'))]:
            (SRC/'src'/name).write_bytes(text.encode())
    patchlog('flex')
if __name__=='__main__':generate()
