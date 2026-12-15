// Uses RustingStrata by Vasyl Trefilov. Instrumentation for local research only.
impl GpuModel<'_>{
    pub fn begin18(&mut self)->anyhow::Result<()>{
        anyhow::ensure!(self.next.is_none() && self.worker.is_some() && self.m.cfg.n_expert_used==8 && self.m.cfg.n_layer==40,"unsupported model");
        self.cache.as_mut().unwrap().begin18(self.m,&*self.gpu)
    }
    pub fn audit18(&self)->anyhow::Result<()>{self.cache.as_ref().unwrap().audit18(self.m,&*self.gpu)}
    pub fn routing18(&self)->Vec<Vec<(i32,f32,i32)>> {
        (0..40).map(|i|self.worker.as_ref().unwrap().routing(i)).collect()
    }
    pub fn exchange18(&mut self,il:usize,out:usize,add:usize)->anyhow::Result<()> {
        anyhow::ensure!(self.adapt_every==0 && il<40 && out<256 && add<256,"probe setup");
        self.cache.as_mut().unwrap().exchange18(self.m,&*self.gpu,il,out,add)
    }
    pub fn placement18(&self,when:&str){
        let Some(cache)=self.cache.as_ref()else{return};
        let mut bits=String::new();let mut count=0;let mut hash=14695981039346656037u64;
        for il in 0..cache.layers_len(){
            for a in 0..self.m.cfg.n_expert/4{
                let mut n=0u8;
                for b in 0..4{
                    let slot=cache.slot(il,a*4+b);
                    if slot>=0{
                        count+=1;n|=1<<b;
                        for v in [il,a*4+b,slot as usize]{hash=(hash^v as u64).wrapping_mul(1099511628211);}
                    }
                }
                bits.push(char::from_digit(n as u32,16).unwrap());
            }
        }
        eprintln!("Q18PLACE {when} {count} {hash} {bits} {}",cache.swaps);
    }
}
