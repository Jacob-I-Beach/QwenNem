//! Synthetic teacher forcing with masks on assistant tokens only.
use std::path::Path;
use std::io::Write;
use std::fs::{self,File};
use anyhow::{Result,Context,ensure};
use serde_json::{json,Value};
use rusting_strata::{chat::Template,gpu_model::GpuModel,tokenizer::Tokenizer,serve};
pub fn run(g:&mut GpuModel,tok:&Tokenizer,tpl:&Template,path:&Path)->Result<()>{
 let job:Value=serde_json::from_slice(&fs::read(path)?)?;
 let dest=Path::new(job["dir"].as_str().context("dir")?);

 let mut out=File::create(dest.join("index.jsonl"))?;
 for(v,id)in job["rows"].as_array().context("rows")?.iter().zip(0usize..){
    let high=v["handoff"].as_bool().unwrap_or(false);
    let (tpl,think)=tpl.clone().with_effort(Some(if high{"xhigh"}else{"none"}),Some(high));
    let q=serve::chat_request(&serde_json::to_vec(v)?)?;
    let pref=v["probe"].as_bool().unwrap_or(false);
    let render=|n:usize,generate:bool|tpl.render(&q.messages[..n],&q.tools,think.unwrap_or(false),false,generate);
    let text=render(q.messages.len(),pref);
    let ids=tok.encode(&text)?;
    ensure!(ids.len()>=32&&ids.len()<=1024,"unexpected context {}",ids.len());
    let mut spans:Vec<(usize,usize)>=Vec::new();
    for (i,x) in v["messages"].as_array().context("history")?.iter().enumerate(){
        if x["role"]!="assistant"{continue}
        let p=render(i,true);let c=render(i+1,false);
        ensure!(text.starts_with(&p)&&text.starts_with(&c),"not a prefix");
        let a=tok.encode(&p)?;let b=tok.encode(c.trim_end_matches('\n'))?;
        ensure!(ids.starts_with(&a)&&ids.starts_with(&b)&&a.len()<b.len(),"unstable tokenization");
        let start=if high{
            a.len()+ids[a.len()..b.len()].iter().position(|&n|n==248069).context("missing reasoning boundary")?
        }else{a.len()};
        spans.push((start,b.len()));
    }
    ensure!(pref||!spans.is_empty(),"no assistant targets");
    g.reset()?;
    let logits=g.prefill(&ids)?;
    let mut order:Vec<usize>=(0..logits.len()).collect();
    let cmp=|a:&usize,b:&usize|logits[*b].total_cmp(&logits[*a]).then(a.cmp(b));
    order.select_nth_unstable_by(16,cmp);order.truncate(16);order.sort_unstable_by(cmp);
    let probs:Vec<f32>=order.iter().map(|&i|logits[i]).collect();
    writeln!(out,"{}",json!({"id":v["id"],"tokens":ids,"spans":spans,"top":order,"scores":probs,"probe":pref}))?;
    if (id+1)%12==0 {eprintln!("Captured {} sessions",id+1);}
 }
 out.flush()?;Ok(())
}
