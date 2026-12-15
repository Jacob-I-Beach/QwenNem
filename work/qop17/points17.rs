// Isolated measurement hooks for RustingStrata by Vasyl Trefilov.
// The only mutable intervention is a one-token GPU activation in a research job.
pub const DEPTH17:[usize;12]=[8,16,20,22,23,24,25,26,28,32,36,39];
pub const SIZE17:usize=16789;  // mix, h, shared+gate, combined, inject, residual, packed shared, router
struct Probes17 {
    state:Buf,
    staged:Buf,
    action:std::cell::Cell<(usize,usize)>,
}
impl GpuModel<'_>{
    pub fn expert_fingerprint17(&self,when:&str){
        if std::env::var_os("Q17_PLACEMENT").is_none(){return}
        let Some(cache)=self.cache.as_ref()else{return};
        let mut bits=String::new();let mut count=0;
        let mut hash=14695981039346656037u64;
        for il in 0..cache.layers_len() {
            for a in 0..self.m.cfg.n_expert/4 {
                let mut n=0u8;
                for b in 0..4 {
                    let slot=cache.slot(il,a*4+b);
                    if slot>=0{
                        let slot=slot as usize;
                        count+=1;n|=1<<b;
                        for v in [il,a*4+b,slot]{hash=(hash^v as u64).wrapping_mul(1099511628211);}
                    }
                }
                bits.push(char::from_digit(n as u32,16).unwrap());
            }
        }
        eprintln!("Q17PLACEMENT {when} {count} {hash} {bits}");
    }
    pub fn probe17_prepare(&self,op:usize,il:usize,contents:&[u8])->anyhow::Result<()>{
        let q=self.signal17.as_ref().expect("research mode");
        anyhow::ensure!(op<=7 && (op<=1 || DEPTH17.contains(&il)),"unrecognized test");
        if op>1 {
            anyhow::ensure!(contents.len()==SIZE17*4,"wrong activation size");
            self.gpu.htod(contents,&q.staged,0)?;
        }
        q.action.set((op,il));Ok(())
    }
    pub fn probe17_read(&self)->anyhow::Result<Vec<u8>>{
        let q=self.signal17.as_ref().expect("research mode");
        let mut bytes=vec![0u8;q.state.len()];
        self.gpu.dtoh(&q.state,0,&mut bytes)?;Ok(bytes)
    }
    // Stage 0 is just before the FFN input is formed. Stage 1 is the input, stage 2 is
    // the shared expert contribution and stage 3 is immediately before the residual write.
    fn point17(&self,il:usize,at:usize,nt:usize)->anyhow::Result<()>{
        let Some(q)=self.signal17.as_ref()else{return Ok(())};
        let (op,target)=q.action.get();
        if op==0 || (op>1 && target!=il){return Ok(())}
        let Some(j)=DEPTH17.iter().position(|&v|v==il)else{return Ok(())};
        anyhow::ensure!(nt==1 && self.hc_defer.get(),"only one-token intervention supported");
        let fields:&[(&str,usize,usize)]=match at{
            0=>&[("mix",0,2048)],
            1=>&[("h",2048,2048)],
            2=>&[("shy",4096,2048),("sg",6144,1),("shq",16389,144),("rl",16533,256)],
            _=>&[("mo",6145,2048),("inj",8193,4),("x",8197,8192)]
        };
        for &(key,offset,size) in fields{
            let buf=if key=="x"{&self.x}else{&self.bufs[key]};
            if op==1 {
                self.gpu.dtod(buf,0,&q.state,4*(j*SIZE17+offset),4*size)?;
            }else{
                let patch=match op{
                    2=>key=="mix",3=>key=="h",4=>key=="shy"||key=="sg",
                    5=>key=="mo"||key=="inj",6=>key=="mo"||key=="inj"||key=="x",
                    7=>key=="shy",_=>false
                };
                if patch{
                    self.gpu.dtod(&q.staged,offset*4,buf,0,size*4)?;
                    if key=="h" {self.gpu.quant_xq(buf.addr(),2048,2048,1,self.bufs["hq"].addr())?;}
                }
            }
        }
        Ok(())
    }
}
