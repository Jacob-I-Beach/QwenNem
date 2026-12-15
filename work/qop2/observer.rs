//! Read-only, opt-in, single-GPU observation of synthetic greedy decode.
//! Never changes token choices, routing, sampling parameters, or model state.
//! No conversation strings or vocabulary token IDs are saved.
use anyhow::{Result,ensure};
use serde_json::json;
use std::cell::RefCell;
use std::path::{Path,PathBuf};
use std::io::{BufWriter,Write};
use std::fs::{File,OpenOptions};

struct Probe {
    out: PathBuf,
    start: usize,
    hashes: BufWriter<File>,
    routes: BufWriter<File>,
    raw: Option<BufWriter<File>>,
    group: Option<(usize,usize,usize)>,
}
thread_local!{static PROBE: RefCell<Option<Probe>> = const {RefCell::new(None)};}
fn open(p:&Path,n:&str)->Result<File> {
    Ok(OpenOptions::new().create_new(true).write(true).open(p.join(n))?)
}
pub fn enabled()->bool {PROBE.with(|x|x.borrow().is_some())}
fn fp(vals:&[f32])->u64 {
    vals.iter().fold(14695981039346656037u64,|a,v|(a^v.to_bits() as u64).wrapping_mul(1099511628211))
}
fn tag(seq:&[u32])->u64 {
    seq.iter().fold(14695981039346656037u64,|a,v|(a^*v as u64).wrapping_mul(1099511628211))
}
pub fn begin(pos:usize,logits:&[f32],mtp:bool,placement:&[Vec<usize>],shadow:bool,sigmoid:bool,scale:f32)->Result<()>{
    PROBE.with(|x|*x.borrow_mut()=None);
    let Some(p)=std::env::var_os("LOCAL_ROUTER_OBSERVE") else{return Ok(())};
    let dir=PathBuf::from(p);
    let value=std::fs::read_to_string(dir.join("active.txt"))?;
    let label=value.trim();
    if label=="off" {return Ok(())}
    ensure!(!label.is_empty() && label.len()<64 && label.bytes().all(|v|v.is_ascii_alphanumeric()||v==b'-'),"invalid case tag");
    let out=dir.join(label);std::fs::create_dir(&out)?;
    serde_json::to_writer(open(&out,"header.json")?,&json!({"prompt":pos,"vocab":logits.len(),"prefill_fp":format!("{:016x}",fp(logits)),
          "mtp":mtp,"sigmoid":sigmoid,"scale":scale,"shadow":shadow,"placement":placement}))?;
    let mut pre=BufWriter::new(open(&out,"prefill.f32")?);
    for v in logits {pre.write_all(&v.to_le_bytes())?}
    pre.flush()?;
    let s=Probe{start:pos,hashes:BufWriter::new(open(&out,"logits.bin")?),
        routes:BufWriter::new(open(&out,"routes.bin")?),
        raw:if shadow {Some(BufWriter::new(open(&out,"scores.bin")?))} else {None},
        out,group:None};
    PROBE.with(|x|*x.borrow_mut()=Some(s));Ok(())
}
pub fn verified(pos:usize,nt:usize,last:usize,scores:&[f32],vocab:usize,raw:Option<&[f32]>)->Result<()>{
    PROBE.with(|x|->Result<()>{
        let mut borrow=x.borrow_mut();let Some(s)=borrow.as_mut() else{return Ok(())};
        ensure!(last<nt && pos>=s.start,"invalid step");
        for r in 0..=last {
            let i=(pos+r+1-s.start) as u32;
            s.hashes.write_all(&i.to_le_bytes())?;
            s.hashes.write_all(&(nt as u16).to_le_bytes())?;s.hashes.write_all(&(r as u16).to_le_bytes())?;
            s.hashes.write_all(&fp(&scores[r*vocab..(r+1)*vocab]).to_le_bytes())?;
        }
        if let Some(w)=s.raw.as_mut(){
            let a=raw.ok_or_else(||anyhow::anyhow!("missing score buffer"))?;
            ensure!(a.len()==40*nt*256,"bad gate dimensions");
            for r in 0..=last {
                let i=(pos+r+1-s.start) as u32;
                w.write_all(&i.to_le_bytes())?;
                for il in 0..40 {
                    let base=(il*nt+r)*256;
                    for v in &a[base..base+256] {
                        ensure!(v.is_finite(),"nonfinite gate");
                        w.write_all(&v.to_le_bytes())?;
                    }
                }
            }
        }
        s.group=Some((pos,nt,last));
        Ok(())
    })
}
pub fn observe_layer(pos:usize,nt:usize,layer:usize,k:usize,items:&[(i32,f32,i32)])->Result<()>{
    PROBE.with(|x|->Result<()>{
        let mut borrow=x.borrow_mut();let Some(s)=borrow.as_mut() else{return Ok(())};
        let Some((start,width,last))=s.group else{return Ok(())};
        ensure!(pos==start && width==nt && layer<40 && k==8 && items.len()==k*nt,"mismatched row");
        for r in 0..=last{
            s.routes.write_all(&((pos+r+1-s.start) as u32).to_le_bytes())?;
            s.routes.write_all(&(layer as u16).to_le_bytes())?;s.routes.write_all(&(k as u16).to_le_bytes())?;
            for &(id,w,slot) in &items[r*k..r*k+k]{
                ensure!((0..256).contains(&id) && w.is_finite(),"invalid selection");
                s.routes.write_all(&(id as u16).to_le_bytes())?;
                s.routes.write_all(&[u8::from(slot>=0),0])?;
                s.routes.write_all(&w.to_le_bytes())?;
            }
        }
        Ok(())
    })
}
pub fn clear(){PROBE.with(|x|if let Some(s)=x.borrow_mut().as_mut(){s.group=None})}
pub fn end(seq:&[u32])->Result<()> {
    PROBE.with(|x|->Result<()>{
        if let Some(mut s)=x.borrow_mut().take(){
            s.hashes.flush()?;s.routes.flush()?;
            if let Some(w)=s.raw.as_mut(){w.flush()?}
            serde_json::to_writer(open(&s.out,"commit.json")?, &json!({"count":seq.len(),"sequence_fp":format!("{:016x}",tag(seq))}))?;
        }Ok(())
    })
}
