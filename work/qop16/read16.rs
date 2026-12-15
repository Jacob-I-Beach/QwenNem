//! Local single-token research measurement. No reasoning is generated or saved.
use std::fs::{self,File};
use std::io::{Write,BufWriter};
use std::path::Path;
use std::collections::BTreeSet;
use anyhow::{Context,Result,ensure};
use serde_json::{Value,json};
use rusting_strata::{chat::Template,gpu_model::GpuModel,tokenizer::Tokenizer,serve};
fn floats(w:&mut impl Write,v:&[f32])->Result<()>{
    let mut b=Vec::with_capacity(4*v.len());for x in v { b.extend_from_slice(&x.to_le_bytes()); }
    w.write_all(&b)?;Ok(())
}
pub fn run(g:&mut GpuModel,tok:&Tokenizer,tpl:&Template,file:&Path)->Result<()>{
    let data:Value=serde_json::from_slice(&fs::read(file)?)?;
    let p=Path::new(data["destination"].as_str().context("dest")?);
    let want=data["features"].as_bool().unwrap_or(false);
    let mut f=BufWriter::new(File::create(p.join("states.f32"))?);
    let mut rows=BufWriter::new(File::create(p.join("head.bin"))?);
    let mut out=BufWriter::new(File::create(p.join("logits.jsonl"))?);
    let mut seen=BTreeSet::new();
    let mut size=0;let mut count=0;
    for item in data["items"].as_array().context("rows")?{
        let body=json!({"messages":item["messages"],"tools":item.get("tools").cloned().unwrap_or_else(||json!([]))});
        let req=serve::chat_request(&serde_json::to_vec(&body)?)?;
        let (tpl2,think)=tpl.clone().with_effort(Some("none"),Some(false));
        let prompt=tpl2.render(&req.messages,&req.tools,think.unwrap_or(false),false,true);
        let mut ids=tok.encode(&prompt)?;
        if let Some(prefix)=item.get("prefix").and_then(|v|v.as_str()) {ids.extend(tok.encode(prefix)?);}
        let labels:Vec<usize>=item["labels"].as_array().context("labels")?.iter().map(|v|{
            let q=tok.encode(v.as_str().context("label")?)?;
            ensure!(!q.is_empty(),"empty label"); Ok(q[0]as usize)
        }).collect::<Result<_>>()?;
        ensure!(labels.len()>=2 && labels[0]!=labels[1] && ids.len()>1,"invalid alternatives");
        g.reset()?;
        let _=g.prefill(&ids[..ids.len()-1])?;
        let scores=g.verify(&ids[ids.len()-1..])?;
        let logits=&scores[0];
        let mut order:Vec<usize>=(0..logits.len()).collect();
        let cmp=|a:&usize,b:&usize|logits[*b].total_cmp(&logits[*a]).then(a.cmp(b));
        order.select_nth_unstable_by(32,cmp);order.truncate(32);order.sort_unstable_by(cmp);
        let best=order[0];let second=order[1];
        let max=logits[best]as f64;
        let norm=max+logits.iter().map(|x|((*x as f64)-max).exp()).sum::<f64>().ln();
        ensure!(norm.is_finite(),"nan logits");
        order.extend(labels.iter());order.sort_unstable();order.dedup();
        let v:Vec<f32>=order.iter().map(|i|logits[*i]).collect();
        if want{
            let features=g.retrieve16()?;
            if size==0{size=features.len();}ensure!(size==features.len(),"layout drift");
            floats(&mut f,&features)?;
            for id in &order{
                if seen.insert(*id){
                    rows.write_all(&(*id as u32).to_le_bytes())?;floats(&mut rows,&g.outrow16(*id)?)?;
                }
            }
        }
        writeln!(out,"{}",json!({"id":item["id"],"tokens":ids.len(),"best":best,"second":second,"labels":labels,"ids":order,"scores":v,"logz":norm}))?;
        count+=1;
        if count%20==0{eprintln!("Measured {count} positions");}
    }
    out.flush()?;rows.flush()?;f.flush()?;
    fs::write(p.join("complete.json"),serde_json::to_vec_pretty(&json!({"count":count,"width":size,"head_rows":seen.len()}))?)?;
    Ok(())
}
