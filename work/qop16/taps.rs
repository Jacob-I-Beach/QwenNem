// Local research modification of RustingStrata by Vasyl Trefilov.
// One-token probes only; copy selected scratch before the next block overwrites it.
const BLOCKS16:[usize;8]=[8,16,24,32,35,37,38,39];
const TAP_BYTES:usize=576+4*(2048+1+4+2048+256);
impl GpuModel<'_>{
    pub fn retrieve16(&self)->anyhow::Result<Vec<f32>>{
        use anyhow::ensure;
        let t=self.tail();
        let dst=t.tap16.as_ref().ok_or_else(||anyhow::anyhow!("probe inactive"))?;
        let mut result=Vec::new();
        for i in 0..BLOCKS16.len(){
            let mut bytes=vec![0u8;TAP_BYTES];
            t.gpu.dtoh(dst,i*TAP_BYTES,&mut bytes)?;
            let f=|q:usize|f32::from_le_bytes(bytes[q..q+4].try_into().unwrap());
            for j in 0..512 {result.push(bytes[j]as i8 as f32*f(512+4*(j/32)));}
            for j in (576..TAP_BYTES).step_by(4){result.push(f(j));}
        }
        result.extend(t.gpu.get::<f32>(&t.x,0,8192)?);
        for (name,n)in [("xn",8192),("lo",256),("hg",8192),("h",2048)]{
            result.extend(t.gpu.get::<f32>(&t.bufs[name],0,n)?);
        }
        ensure!(result.iter().all(|x|x.is_finite()),"nonfinite probe");
        Ok(result)
    }
    pub fn outrow16(&self,id:usize)->anyhow::Result<Vec<f32>> {
        let w=self.tail().m.w.get("output.weight")?;
        anyhow::ensure!(id<w.rows,"invalid id");
        let mut v=vec![0.0;w.cols];w.row(id,&mut v);Ok(v)
    }
}
