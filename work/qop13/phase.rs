//! Local research extension to RustingStrata by Vasyl Trefilov.
//! One full-context CUDA text slot only. The prefix, recurrent layers, saved state,
//! draft head and QSA live outside Scratch. This never exports user tokens.
use super::{GpuModel, prefill::Scratch};
use anyhow::{ensure,Result};
use std::time::Instant;

#[derive(Clone,Copy)]
pub(super) struct Plan {
    pub narrow:usize,
    pub wide:usize,
    pub threshold:usize,
    pub peak:usize,
    pub minimum:usize,
    pub extra:usize,
    pub failed:bool,
    pub capacity:usize,
}
const M:usize=1<<20;
impl Plan {
    pub(super) fn new(small:&Scratch,big_chunk:usize,big_bytes:usize)->Result<Self>{
        let threshold=std::env::var("RS_PHASE_MIN").map(|s|s.parse::<usize>()).ok().transpose()?.unwrap_or(3072);
        ensure!(small.chunk>=128 && small.chunk<big_chunk && threshold>=small.chunk,"unsupported phase dimensions");
        ensure!(big_bytes>small.bytes(),"no workspace to lend");
        Ok(Self{narrow:small.chunk,wide:big_chunk,threshold,peak:big_bytes,minimum:small.bytes(),
                extra:big_bytes-small.bytes(),failed:false,capacity:0})
    }
}
impl GpuModel<'_>{
    fn cache_sample(&self)->(usize,usize){
        let c=self.cache.as_ref().expect("phase cache");
        (c.slots(),c.slot_bytes_total())
    }
    // These are identity sentinels, not a full KV checksum. Functional replay checks contents.
    fn sentinel(&self)->[u64;13]{
        let q=self.qsa.as_ref().expect("QSA");
        [self.pos as u64,self.saved_pos as u64,self.saved_ids.len() as u64,self.cur as u64,
         self.owner,self.saved_owner,self.x.addr(),self.logits.addr(),q.ring[0].addr(),
         q.saved[0].addr(),q.sel.addr(),q.mask.addr(),self.reply_base.len() as u64]
    }
    fn prepare_change(&mut self)->Result<()>{
        self.gpu.sync_freed()?;
        self.gpu.graph_clear()?;
        self.gpu.sync_freed()?;
        Ok(())
    }
    fn change_pools(&mut self,bytes:usize)->Result<()>{
        let cache=self.cache.as_mut().expect("phase cache");
        cache.resize(self.m,&*self.gpu,bytes)?;
        self.gpu.sync_freed()?;
        ensure!(cache.slots()>0 && cache.slots()==cache.resident_count(),"incomplete expert placement");
        Ok(())
    }
    fn replace_work(&mut self,chunk:usize,bytes:usize)->Result<()>{
        drop(self.pf.take());
        self.gpu.sync_freed()?;
        let fresh=Scratch::new(self.m,&*self.gpu,chunk)?;
        ensure!(fresh.bytes()==bytes,"unexpected scratch layout");
        self.pf=Some(fresh);
        self.gpu.sync_freed()?;
        Ok(())
    }
    // Fail closed: if a device error prevents rebuilding either buffer, no
    // subsequent request can reuse the affected research instance.
    pub(super) fn phase_in(&mut self,uncached:usize,reused:usize)->Result<Option<usize>>{
        let Some(cfg)=self.phase else{return Ok(None)};
        ensure!(!cfg.failed && self.pf.as_ref().is_some_and(|s|s.chunk==cfg.narrow),"phase worker requires a fresh load");
        ensure!(self.next.is_none() && self.slots()==1 && self.pf_mrope.is_none() &&
            self.kv_cap.is_empty() && !self.windowed(self.cur) && self.qsa.is_some() &&
            !self.cache.as_ref().unwrap().mapped(),"not a supported single-slot phase request");
        if uncached<cfg.threshold {
            eprintln!("PHASE13 keep new={} reused={} chunk={} slots={}",uncached,reused,cfg.narrow,self.cache_sample().0);
            return Ok(None)
        }
        let timer=Instant::now();
        let (slots,bytes)=self.cache_sample();
        let before=self.sentinel();
        self.gpu.sync_freed()?;
        let free=self.gpu.mem_info()?.0;
        let safety=self.vram_margin.max(512*M);
        // Keep the first post-launch cache ceiling for this single-tenant session.
        // Repeated constraints on free memory must not ratchet the ceiling down.
        let cap=if cfg.capacity>0 { cfg.capacity } else { bytes };
        self.phase.as_mut().unwrap().capacity=cap;
        let budget=(free+bytes).saturating_sub(cfg.extra+safety+64*M).min(bytes);
        if budget<128*M{
            eprintln!("PHASE13 skip new={} reused={} reason=pressure free={}",uncached,reused,free);
            return Ok(None)
        }
        self.phase.as_mut().unwrap().failed=true;
        self.prepare_change()?;
        let sync=timer.elapsed().as_secs_f64();
        self.change_pools(budget)?;
        let mut free2=self.gpu.mem_info()?.0;
        let required=cfg.extra+safety;
        // The allocator and OS round allocations. Verify the observed headroom,
        // make at most one measured correction, or stay on the narrow path.
        if free2<required || std::env::var_os("RS_PHASE_TEST_RETRY").is_some() {
            let short=required.saturating_sub(free2);
            let revised=self.cache_sample().1.saturating_sub(short+96*M);
            if revised>=128*M {
                let start_retry=timer.elapsed().as_secs_f64();
                self.change_pools(revised)?;
                let seen=self.gpu.mem_info()?.0;
                eprintln!("PHASE13 retry deficit={} before={} after={} elapsed_ms={:.3}",short,free2,seen,(timer.elapsed().as_secs_f64()-start_retry)*1e3);
                free2=seen;
            }
        }
        let pools=timer.elapsed().as_secs_f64();
        if free2<required || std::env::var_os("RS_PHASE_TEST_PRESSURE").is_some(){
            self.change_pools(bytes.min((self.cache_sample().1+free2).saturating_sub(safety)))?;
            self.phase.as_mut().unwrap().failed=false;
            eprintln!("PHASE13 skip new={} reused={} reason=postcheck free={}",uncached,reused,free2);
            return Ok(None)
        }
        self.replace_work(cfg.wide,cfg.peak)?;
        ensure!(before==self.sentinel(),"retained state changed on expansion");
        self.phase.as_mut().unwrap().failed=false;
        let (end_slots,end_bytes)=self.cache_sample();
        eprintln!("PHASE13 in new={} reused={} old={} chunk={} slots0={} slots={} bytes0={} bytes={} scratch0={} scratch={} free0={} free={} sync_ms={:.3} pools_ms={:.3} work_ms={:.3} total_ms={:.3}",
            uncached,reused,cfg.narrow,cfg.wide,slots,end_slots,bytes,end_bytes,cfg.minimum,cfg.peak,free,self.gpu.mem_info()?.0,
            sync*1e3,(pools-sync)*1e3,(timer.elapsed().as_secs_f64()-pools)*1e3,timer.elapsed().as_secs_f64()*1e3);
        Ok(Some(cap))
    }
    pub(super) fn phase_out(&mut self,prior:usize)->Result<()>{
        let cfg=self.phase.unwrap();self.phase.as_mut().unwrap().failed=true;
        let timer=Instant::now();let before=self.sentinel();
        let (slots,bytes)=self.cache_sample();
        self.prepare_change()?;
        let sync=timer.elapsed().as_secs_f64();
        self.replace_work(cfg.narrow,cfg.minimum)?;
        let work=timer.elapsed().as_secs_f64();
        let avail=bytes+self.gpu.mem_info()?.0;
        // Allow one rounding quantum per pool when restoring the requested budget.
        // The ceiling is the actual original load and the current free-memory limit.
        let max=self.cache.as_ref().unwrap().full().0;
        let dest=(prior+8*M).min(max).min(avail.saturating_sub(self.vram_margin.max(512*M)));
        self.change_pools(dest)?;
        let (end_slots,end_bytes)=self.cache_sample();
        ensure!(before==self.sentinel(),"retained state changed on contraction");
        self.phase.as_mut().unwrap().failed=false;
        eprintln!("PHASE13 out pos={} old={} chunk={} slots0={} slots={} bytes0={} bytes={} scratch0={} scratch={} free={} sync_ms={:.3} work_ms={:.3} pools_ms={:.3} total_ms={:.3}",
            self.pos,cfg.wide,cfg.narrow,slots,end_slots,bytes,end_bytes,cfg.peak,cfg.minimum,self.gpu.mem_info()?.0,
            sync*1e3,(work-sync)*1e3,(timer.elapsed().as_secs_f64()-work)*1e3,timer.elapsed().as_secs_f64()*1e3);
        Ok(())
    }
}
