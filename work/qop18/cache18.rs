// Uses RustingStrata by Vasyl Trefilov. Local research extension under the original license.
// Explicitly limited to the single-worker Qwen4 geometry. Existing native buffers only.
struct Snapshot18 {
    owners: Vec<Vec<(usize,usize)>>,
    counts: Vec<f32>, long: Vec<f32>, prompt: Vec<f32>, recorded:bool,
    locked:u64,
}
impl ExpertCache {
    pub(crate) fn begin18(&mut self,m:&Model,gpu:&dyn Backend)->anyhow::Result<()> {
        use anyhow::ensure;
        let t=std::time::Instant::now();
        ensure!(!self.mapped && self.layers.len()==41 && self.n_expert==256 && gpu.name()=="cuda","unsupported research backend");
        if self.anchor18.is_none(){
            let locked=std::env::var("Q18_LOCK").unwrap_or_else(|_|"0".to_owned()).parse::<u64>()?;
            let snap=Snapshot18{
                owners:self.pools.iter().map(|p|p.owner.clone()).collect(),
                counts:self.counts.clone(),long:self.long.clone(),prompt:self.prompt.clone(),recorded:self.recorded,locked};
            eprintln!("Q18INIT {}",serde_json::json!({"locked":locked,
                "pools":self.layers.iter().map(|x|x.as_ref().unwrap().pool).collect::<Vec<_>>(),
                "slots":self.pools.iter().map(|x|x.owner.len()).collect::<Vec<_>>(),
                "sizes":self.pools.iter().map(|x|x.slot_bytes).collect::<Vec<_>>() }));
            self.anchor18=Some(snap);
        }
        // The controller marks only a new synthetic project. Continuations adapt normally.
        let reset=std::env::var_os("Q18_BOUNDARY").is_some_and(|file|std::path::Path::new(&file).is_file());
        let (mut changed,mut bytes)=(0usize,0usize);
        if reset {
            gpu.sync()?;
            let old=self.anchor18.take().unwrap();
            let mut touched=vec![false;self.layers.len()];
            for (pid,owners) in old.owners.iter().enumerate(){
                let p=&mut self.pools[pid];
                ensure!(p.owner.len()==owners.len(),"cache resize unsupported");
                for (s,&(il,e)) in p.owner.iter().enumerate(){
                    if (il,e)!=owners[s] {
                        ensure!((old.locked>>il)&1==0 && (old.locked>>owners[s].0)&1==0,"anchor changed");
                        self.layers[il].as_mut().unwrap().table[e]=-1;
                        touched[il]=true;
                    }
                }
                for (s,&(il,e)) in owners.iter().enumerate(){
                    if self.pools[pid].owner[s]!=(il,e) {
                        self.pools[pid].owner[s]=(il,e);
                        self.place(m,gpu,il,e,s,false,false)?;
                        touched[il]=true; changed+=1;bytes+=self.pools[pid].slot_bytes;
                    }
                }
            }
            for (il,&dirty) in touched.iter().enumerate(){if dirty{self.sync_table(gpu,il)?;}}
            self.counts.clone_from(&old.counts);self.long.clone_from(&old.long);
            self.prompt.clone_from(&old.prompt);self.recorded=old.recorded;
            self.anchor18=Some(old);
            gpu.sync()?;
        }
        eprintln!("Q18BEGIN {} {changed} {bytes} {} {}",reset as u8,t.elapsed().as_micros(),self.swaps);
        if std::env::var_os("Q18_AUDIT").is_some(){self.audit18(m,gpu)?;}
        Ok(())
    }
    pub(crate) fn audit18(&self,m:&Model,gpu:&dyn Backend)->anyhow::Result<()> {
        use anyhow::ensure;
        let mut total=0;
        for (il,l) in self.layers.iter().enumerate() {
            let l=l.as_ref().unwrap();let p=&self.pools[l.pool];
            ensure!(gpu.get::<i32>(&l.table_dev,0,256)?==l.table,"GPU table");
            let mut buf=vec![0u8;p.slot_bytes];
            for (e,&slot) in l.table.iter().enumerate() {
                if slot<0{continue}
                let slot=slot as usize;
                ensure!(p.owner[slot]==(il,e),"wrong slot");
                gpu.dtoh(&p.buf,slot*p.slot_bytes,&mut buf)?;
                for (i,name)in MATS.iter().enumerate(){
                    let a=l.mats[i];
                    ensure!(&buf[a.off..a.off+a.bytes]==m.w.layer(il,name)?.expert(e,self.n_expert).data,"wrong expert bytes");
                    total+=a.bytes;
                }
            }
        }
        ensure!(total==self.slot_bytes_total(),"unmatched bytes");
        eprintln!("Q18AUDIT {total}");Ok(())
    }
    // Exchange an active expert's execution device with an unselected expert in the SAME
    // layer. The pair is inverted after a single token. No other layer is displaced.
    pub(crate) fn exchange18(&mut self,m:&Model,gpu:&dyn Backend,il:usize,evict:usize,load:usize)->anyhow::Result<()> {
        use anyhow::ensure;
        let l=self.layers[il].as_mut().unwrap();
        let pid=l.pool;let slot=l.table[evict];
        ensure!(slot>=0 && l.table[load]<0 && self.pools[pid].owner[slot as usize]==(il,evict),"unavailable slot");
        l.table[evict]=-1;
        self.pools[pid].owner[slot as usize]=(il,load);
        self.place(m,gpu,il,load,slot as usize,true,false)
    }
}
