//! Offline intervention study on paired synthetic prompts. One real prefill per prefix.
//! State snapshots allow branching at the very same model token, including a sham repeat.
use anyhow::{Result,Context,ensure};
use std::fs::{self,File};
use std::io::{BufWriter,Write,Read};
use std::path::Path;
use rusting_strata::{chat::Template,gpu_model::{GpuModel,SIZE17,DEPTH17},tokenizer::Tokenizer,serve};
use serde_json::{Value,json};
fn logits(v:&[f32],ids:&[usize])->Result<Value>{
    ensure!(v.iter().all(|z|z.is_finite()),"invalid score");
    let mut index:Vec<usize>=(0..v.len()).collect();
    let cmp=|a:&usize,b:&usize|v[*b].total_cmp(&v[*a]).then(a.cmp(b));
    index.select_nth_unstable_by(4,cmp);index.truncate(4);index.sort_unstable_by(cmp);
    let mut signature=14695981039346656037u64;
    for x in v {signature=(signature^(x.to_bits() as u64)).wrapping_mul(1099511628211);}
    Ok(json!({"labels":ids,"values":ids.iter().map(|&i|v[i]).collect::<Vec<_>>(),"best":index[0],"top":index,"margin":v[ids[0]]-v[ids[1]],"hash":format!("{:016x}",signature)}))
}
fn trial(g:&mut GpuModel<'_>,suffix:&[u32],mode:usize,layer:usize,buf:&[u8],ids:&[usize],capture:Option<&mut BufWriter<File>>)->Result<Value>{
    g.restore_state()?;
    g.probe17_prepare(mode,layer,buf)?;
    let mut y=g.verify(&suffix[..1])?;
    if let Some(w)=capture{w.write_all(&g.probe17_read()?)?;}
    g.probe17_prepare(0,0,&[])?;
    for &token in &suffix[1..]{y=g.verify(&[token])?;}
    logits(&y[0],ids)
}
pub fn run(g:&mut GpuModel,tok:&Tokenizer,tpl:&Template,request:&Path)->Result<()>{
    let job:Value=serde_json::from_slice(&fs::read(request)?)?;
    let folder=Path::new(job["folder"].as_str().context("directory")?);
    let mut out=BufWriter::new(File::create(folder.join("results.jsonl"))?);
    let mut buf=BufWriter::new(File::create(folder.join("taps.bin"))?);
    let mut patches=File::open(folder.join("patches.bin"))?;
    let mut count=0;let mut forwards=0;
    for t in job["items"].as_array().context("items")?{
        let req=serve::chat_request(&serde_json::to_vec(&json!({"messages":t["messages"]}))?)?;
        let (tpl,think)=tpl.clone().with_effort(Some("none"),Some(false));
        let text=tpl.render(&req.messages,&req.tools,think.unwrap_or(false),false,true);
        let mut tokens=tok.encode(&text)?;
        if let Some(v)=t.get("prefix").and_then(|v|v.as_str()){tokens.extend(tok.encode(v)?);}
        let ids:Vec<usize>=t["labels"].as_array().context("labels")?.iter().map(|x|{
            let v=tok.encode(x.as_str().context("label")?)?;ensure!(!v.is_empty(),"empty token");Ok(v[0]as usize)
        }).collect::<Result<_>>()?;
        let lag=t["lag"].as_u64().context("lag")?as usize;
        ensure!(ids.len()==2 && ids[0]!=ids[1] && tokens.len()>lag+2 && lag<=12,"bad dimensions");
        let (initial,suffix)=tokens.split_at(tokens.len()-1-lag);
        g.probe17_prepare(0,0,&[])?;
        g.reset()?;let _=g.prefill(initial)?;g.save_state()?;
        let orig=trial(g,suffix,0,0,&[],&ids,None)?;
        let mut rows=vec![json!({"tag":"base","scores":orig})];
        if job["capture"].as_bool()==Some(true){
            let result=trial(g,suffix,1,0,&[],&ids,Some(&mut buf))?;
            rows.push(json!({"tag":"observe","scores":result}));
        }
        let mut data=vec![0u8;4*SIZE17];
        for act in t["ops"].as_array().context("ops")?{
            let kind=act["op"].as_u64().context("op")? as usize;
            let il=act["block"].as_u64().context("layer")? as usize;
            patches.read_exact(&mut data)?;
            let z=trial(g,suffix,kind,il,&data,&ids,None)?;
            rows.push(json!({"tag":act["tag"],"scores":z}));
        }
        let ret=trial(g,suffix,0,0,&[],&ids,None)?;
        rows.push(json!({"tag":"restore","scores":ret}));
        forwards+=rows.len()*(1+lag);
        writeln!(out,"{}",json!({"id":t["id"],"tokens":tokens.len(),"suffix":suffix,"rows":rows}))?;
        out.flush()?;count+=1;
        if count%8==0{eprintln!("Read {count} prefixes, {forwards} single-position passes");}
    }
    let mut test=[0u8;1];ensure!(patches.read(&mut test)?==0,"unused interventions");
    buf.flush()?;out.flush()?;
    fs::write(folder.join("done.json"),serde_json::to_vec(&json!({"prefixes":count,"positions":forwards,"depths":DEPTH17,"width":SIZE17}))?)?;
    Ok(())
}
