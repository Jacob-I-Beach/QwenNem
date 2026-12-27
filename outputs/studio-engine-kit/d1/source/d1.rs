//! Receives the exact synthetic slice to replace, once per prefilling job row.
//! This instrumentation is not part of the installed Studio runtime.
use anyhow::{Result,ensure};
use std::cell::RefCell;
use std::io::{Read,Seek,SeekFrom};
use std::path::Path;
struct Segment { layer: usize, start: usize, width: usize, values: Vec<u8> }
thread_local! { static SEGMENT: RefCell<Option<Segment>>=const {RefCell::new(None)}; }
pub fn prepare(dir:&Path, layer:usize, offset:u64, start:usize, stop:usize, len:usize)->Result<()> {
    ensure!(layer<40 && start<stop && stop<=len && len<=1024);
    let mut f=std::fs::File::open(dir.join(format!("x{layer}.f32")))?;
    let mut values=vec![0u8;(stop-start)*4*8192];
    f.seek(SeekFrom::Start((offset+start as u64)*4*8192))?;
    f.read_exact(&mut values)?;
    ensure!(values.chunks_exact(4).all(|b|f32::from_le_bytes(b.try_into().unwrap()).is_finite()));
    SEGMENT.with(|s|{assert!(s.borrow().is_none());s.replace(Some(Segment{layer,start,width:len,values}));});
    Ok(())
}
pub fn take(layer:usize,t:usize)->Option<(usize,Vec<u8>)>{
    SEGMENT.with(|slot| {
        let mut entry=slot.borrow_mut();
        if entry.as_ref().is_some_and(|a|a.layer==layer){
            let v=entry.take().unwrap();
            assert_eq!(t,v.width);
            Some((v.start,v.values))
        }else{None}
    })
}
pub fn empty()->bool { SEGMENT.with(|s|s.borrow().is_none()) }
