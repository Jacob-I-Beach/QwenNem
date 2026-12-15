use std::collections::{BTreeSet,HashSet};
use std::fs::{self, File};
use std::io::{BufRead,BufReader,BufWriter,Write};
use std::path::Path;
use anyhow::{Context,Result,ensure};
use rusting_strata::{chat::Template,gpu_model::GpuModel,serve,tokenizer::Tokenizer};
use serde_json::{json,Value};

fn floats<W: Write>(w:&mut W, a:&[f32])->Result<()> {
    let mut buf=Vec::with_capacity(4*a.len());
    for x in a { buf.extend_from_slice(&x.to_le_bytes()); }
    w.write_all(&buf)?;Ok(())
}

pub fn run(g:&mut GpuModel, tok:&Tokenizer, tpl:&Template, job_path:&Path)->Result<()> {
    let job:Value=serde_json::from_slice(&fs::read(job_path)?)?;
    let dest=Path::new(job["directory"].as_str().context("directory")?);
    fs::create_dir_all(dest)?;
    let records=BufReader::new(File::open(job["items"].as_str().context("items")?)?);
    let capture=job["capture"].as_bool().unwrap_or(true);
    let max_positions=job["max_positions"].as_u64().unwrap_or(20) as usize;
    let mut features=BufWriter::new(File::create(dest.join("features.f32"))?);
    let mut output_rows=BufWriter::new(File::create(dest.join("output-rows.bin"))?);
    let mut records_out=BufWriter::new(File::create(dest.join("positions.jsonl"))?);
    let mut items=BufWriter::new(File::create(dest.join("items.jsonl"))?);
    let mut exported=HashSet::new();
    let eos=tok.token_id("<|im_end|>").or_else(||tok.eos_ids().first().copied()).context("end token")?;
    let mut count=0;let mut tokens=0;let mut n_examples=0;
    for line in records.lines() {
        let sample:Value=serde_json::from_str(&line?)?;
        let identifier=sample["id"].as_str().context("id")?;
        let target=sample["target"].as_str().context("target")?;
        let body=json!({"messages":sample["messages"],"tools":sample.get("tools").cloned().unwrap_or_else(||json!([]))});
        let parsed=serve::chat_request(&serde_json::to_vec(&body)?)?;
        let prompt=tpl.render(&parsed.messages,&parsed.tools,false,false,true);
        let ids=tok.encode(&prompt)?;
        ensure!(ids.len()>1,"empty prompt");
        let mut ys=tok.encode(target)?;ys.push(eos);
        let foil=sample["foil"].as_str().filter(|s|!s.is_empty()).map(|s|tok.encode(s)).transpose()?;
        let diverge=foil.as_ref().and_then(|v|v.iter().zip(&ys).position(|(a,b)|a!=b));
        let mut select=BTreeSet::new();
        for k in 0..max_positions.min(ys.len()) {
            select.insert(k*(ys.len()-1)/(max_positions.min(ys.len())-1).max(1));
        }
        select.insert(0);select.insert(1.min(ys.len()-1));select.insert(ys.len()-1);
        if let Some(j)=diverge { select.insert(j); }
        g.reset()?;let _=g.prefill(&ids[..ids.len()-1])?;
        let mut inputs=vec![ids[ids.len()-1]];inputs.extend_from_slice(&ys[..ys.len()-1]);
        let mut loss=0.0f64;let mut preferred=0usize;
        for (batch,chunk) in inputs.chunks(8).enumerate() {
            let scores=g.verify(chunk)?;
            for (r,logits) in scores.iter().enumerate() {
                let j=batch*8+r;
                if !select.contains(&j){continue;}
                let target_id=ys[j] as usize;
                let mut ranked:Vec<usize>=(0..logits.len()).collect();
                let cmp=|a:&usize,b:&usize|logits[*b].total_cmp(&logits[*a]).then(a.cmp(b));
                ranked.select_nth_unstable_by(32,cmp);ranked.truncate(32);ranked.sort_unstable_by(cmp);
                let best=ranked[0];let mut choices=ranked;choices.push(target_id);choices.push(eos as usize);
                if diverge==Some(j){choices.push(foil.as_ref().unwrap()[j] as usize);}
                choices.sort_unstable();choices.dedup();
                let max=f64::from(logits[best]);
                let total:f64=logits.iter().map(|x|(f64::from(*x)-max).exp()).sum();
                let norm=max+total.ln();
                let taken:f64=choices.iter().map(|k|(f64::from(logits[*k])-max).exp()).sum();
                let tail=total-taken;
                let tail_lse=if tail>1e-13*total {max+tail.ln()} else {
                    let other=logits.iter().enumerate().filter(|(k,_)|choices.binary_search(k).is_err());
                    let m=other.clone().map(|(_,v)|f64::from(*v)).fold(f64::NEG_INFINITY,f64::max);
                    m+other.map(|(_,v)|(f64::from(*v)-m).exp()).sum::<f64>().ln()
                };
                ensure!(norm.is_finite() && tail_lse.is_finite(),"non-finite model distribution");
                loss+=norm-f64::from(logits[target_id]);preferred+=usize::from(best==target_id);
                if capture {
                    let values=g.student_mix_features(r)?;
                    ensure!(values.len()==18688 && values.iter().all(|v| v.is_finite()),"invalid features");
                    floats(&mut features,&values)?;
                    for &id in &choices {
                        if exported.insert(id) {
                            output_rows.write_all(&(id as u32).to_le_bytes())?;
                            floats(&mut output_rows,&g.student_output_row(id)?)?;
                        }
                    }
                }
                let vals:Vec<f32>=choices.iter().map(|k|logits[*k]).collect();
                writeln!(records_out,"{}",json!({"id":identifier,"j":j,"target":target_id,"top":best,"ids":choices,
                    "base":vals,"log_z":norm,"tail_log_z":tail_lse,"nll":norm-f64::from(logits[target_id])}))?;
                count+=1;
            }
        }
        writeln!(items,"{}",json!({"id":identifier,"input":ids.len(),"target_tokens":ys.len(),"scored":select.len(),
            "mean_nll":loss/select.len() as f64,"top_correct":preferred}))?;
        tokens+=ys.len();n_examples+=1;
        if n_examples%10==0{eprintln!("Supervised readout: {n_examples} examples, {count} scored positions");}
    }
    features.flush()?;output_rows.flush()?;records_out.flush()?;items.flush()?;
    fs::write(dest.join("complete.json"),serde_json::to_vec_pretty(&json!({"items":n_examples,"positions":count,
        "target_tokens":tokens,"distinct_output_rows":exported.len(),"eos":eos,"capture":capture}))?)?;
    Ok(())
}
