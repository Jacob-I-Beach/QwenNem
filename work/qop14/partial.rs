// Local research modification to RustingStrata by Vasyl Trefilov. Keep
    // the native per-pool hot set and tie order. Replace at most one pool
    // at a time and transfer reused slots on device. Only new experts come
    // from the host. Caller must fence work and discard captured graphs.
    pub(crate) fn partial14(&mut self, m:&Model, gpu:&dyn Backend, budget:usize)
        -> anyhow::Result<(usize,usize,usize,usize,usize,usize)> {
        use anyhow::ensure;
        ensure!(!self.mapped && gpu.name()=="cuda","incompatible cache");
        let total:usize=self.specs.iter().map(|(bytes,k)|bytes*k).sum();
        let ratio=budget.min(self.full.0) as f64/total.max(1) as f64;
        let want:Vec<usize>=self.specs.iter().map(|&(_,k)|pool_slots(ratio,k,1)).collect();
        if self.pools.iter().zip(&want).all(|(p,&w)|p.owner.len()==w){
            return Ok((0,0,self.slot_bytes_total(),0,0,0))
        }
        let n=self.n_expert;
        let mut order:Vec<usize>=(0..self.layers.len()*n).filter(|&i|self.layers[i/n].is_some()).collect();
        order.sort_by(|&a,&b|self.counts[b].total_cmp(&self.counts[a]).then(a.cmp(&b)));
        let mut plan:Vec<Vec<(usize,usize)>>=want.iter().map(|&w|Vec::with_capacity(w)).collect();
        for i in order {
            let p=self.layers[i/n].as_ref().unwrap().pool;
            if plan[p].len()<want[p]{plan[p].push((i/n,i%n));}
        }
        let (mut device,mut host,mut stationary,mut copied,mut new,mut fallback)=(0,0,0,0,0,0);
        let mut indices:Vec<usize>=(0..self.pools.len()).collect();
        indices.sort_by_key(|&p| (want[p] as isize-self.pools[p].owner.len() as isize)*self.specs[p].0 as isize);
        for p in indices {
            let sz=self.pools[p].slot_bytes;
            let need=want[p]*sz;
            let wanted=std::mem::take(&mut plan[p]);
            ensure!(wanted.len()==want[p],"slot plan incomplete");
            if wanted==self.pools[p].owner {stationary+=need;continue}
            // A single pool needs temporary headroom. If unavailable ask the
            // original allocator to release all buffers before re-filling.
            if gpu.mem_info()?.0<need+64*1024*1024 || std::env::var_os("RS14_FORCE_REFILL").is_some() {
                for l in self.layers.iter_mut().flatten(){l.table.fill(-1);}
                self.pools.clear();gpu.sync_freed()?;
                self.pools=alloc_pools(gpu,&self.specs,ratio,1)?;
                self.fill(m,gpu)?;
                host+=self.slot_bytes_total();new+=self.slots();fallback+=1;
                break
            }
            let fresh=gpu.zeros::<u8>(need)?;
            let mut upload=Vec::new();
            for (slot,&(il,e)) in wanted.iter().enumerate(){
                let prior=self.layers[il].as_ref().unwrap().table[e];
                if prior>=0 {
                    let from=prior as usize;
                    ensure!(self.pools[p].owner.get(from)==Some(&(il,e)),"stale slot owner");
                    gpu.dtod(&self.pools[p].buf,from*sz,&fresh,slot*sz,sz)?;
                    device+=sz;copied+=1;
                }else{upload.push((slot,il,e));host+=sz;new+=1;}
            }
            gpu.sync_freed()?;
            for &(il,e) in &self.pools[p].owner{self.layers[il].as_mut().unwrap().table[e]=-1;}
            self.pools[p]=Pool{buf:fresh,slot_bytes:sz,owner:wanted};
            gpu.sync_freed()?;
            for (slot,&(il,e))in self.pools[p].owner.iter().enumerate(){
                self.layers[il].as_mut().unwrap().table[e]=slot as i32;
            }
            for (slot,il,e) in upload { self.place(m,gpu,il,e,slot,false,false)?; }
        }
        for il in 0..self.layers.len(){ self.sync_table(gpu,il)?; }
        if fallback==0{ensure!(host+device+stationary==self.slot_bytes_total(),"inconsistent transfer ledger");}
        Ok((device,host,stationary,copied,new,fallback))
    }

    pub(crate) fn audit14(&self,m:&Model,gpu:&dyn Backend,verify:bool)->anyhow::Result<(usize,u64)> {
        use anyhow::ensure;
        let mut checked=0usize;
        let mut fingerprint=14695981039346656037u64;
        let mut seen=0usize;
        for (il,l)in self.layers.iter().enumerate(){
            let Some(l)=l.as_ref()else{continue};
            let p=&self.pools[l.pool];
            if verify{
                let actual=gpu.get::<i32>(&l.table_dev,0,l.table.len())?;
                ensure!(actual==l.table,"device table mismatch");
            }
            for (e,&slot)in l.table.iter().enumerate(){
                if slot<0{continue}
                ensure!(p.owner.get(slot as usize)==Some(&(il,e)),"owner mismatch");
                seen+=1;
                for x in [il,e,slot as usize]{fingerprint=(fingerprint^x as u64).wrapping_mul(1099511628211);}
                if verify{
                    let mut actual=vec![0u8;p.slot_bytes];
                    gpu.dtoh(&p.buf,slot as usize*p.slot_bytes,&mut actual)?;
                    for (i,name)in MATS.iter().enumerate(){
                        let a=l.mats[i];
                        let ref_bytes=m.w.layer(il,name)?.expert(e,self.n_expert).data;
                        ensure!(&actual[a.off..a.off+a.bytes]==ref_bytes,"expert readback mismatch");
                        checked+=a.bytes;
                    }
                }
            }
        }
        ensure!(seen==self.slots(),"unmapped occupied slots");
        Ok((checked,fingerprint))
    }
