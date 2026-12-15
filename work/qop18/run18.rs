//! Uses RustingStrata by Vasyl Trefilov. Last-token execution-path tests.
use anyhow::{Result,Context,ensure};
use std::fs::{self,File};
use std::io::{BufWriter,Write};
use std::path::Path;
use rusting_strata::{chat::Template,gpu_model::GpuModel,tokenizer::Tokenizer,serve};
use serde_json::{Value,json};
type Routes=Vec<Vec<(i32,f32,i32)>>;
fn scores(v:&[f32],ids:&[usize],base:&[f32])->Result<Value>{
    ensure!(v.len()==base.len() && v.iter().all(|z|z.is_finite()),"invalid score vector");
    let mut fp=14695981039346656037u64;
    let (mut sum,mut sq,mut best,mut runner)=(0.0,0.0,0usize,1usize);
    if v[1]>v[0]{best=1;runner=0;}
    for (i,&x)in v.iter().enumerate(){
        fp=(fp^(x.to_bits()as u64)).wrapping_mul(1099511628211);
        let d=x as f64-base[i]as f64;sum+=d;sq+=d*d;
        if i>=2{
            if x>v[best]{runner=best;best=i;}else if x>v[runner]{runner=i;}
        }
    }
    let n=v.len()as f64;
    Ok(json!({"hash":format!("{fp:016x}"),"top":best,"second":runner,"lead":v[best]-v[runner],
      "margin":v[ids[0]]-v[ids[1]],"drift":(sq/n-(sum/n).powi(2)).max(0.0).sqrt()}))
}
fn compute(g:&mut GpuModel<'_>,token:u32)->Result<(Vec<f32>,Routes)>{
    g.restore_state()?;
    let v=g.verify(&[token])?.pop().unwrap();
    let r=g.routing18();
    ensure!(r.iter().all(|u|u.len()==8 && u.iter().all(|&(i,p,_)|i>=0 && i<256 && p.is_finite())),"route shape");
    Ok((v,r))
}
pub fn run(g:&mut GpuModel,tok:&Tokenizer,tpl:&Template,path:&Path)->Result<()>{
    let job:Value=serde_json::from_slice(&fs::read(path)?)?;
    let dst=Path::new(job["folder"].as_str().context("directory")?);
    let mut out=BufWriter::new(File::create(dst.join("measurements.jsonl"))?);
    ensure!(g.adapt_every==0,"disable updates first");
    g.begin18()?;g.placement18("before");g.audit18()?;
    for (i,t) in job["items"].as_array().context("items")?.iter().enumerate(){
        let req=serve::chat_request(&serde_json::to_vec(&json!({"messages":t["messages"]}))?)?;
        let (tpl,think)=tpl.clone().with_effort(Some("none"),Some(false));
        let text=tpl.render(&req.messages,&req.tools,think.unwrap_or(false),false,true);
        let mut tokens=tok.encode(&text)?;
        if let Some(v)=t.get("prefix").and_then(|x|x.as_str()){tokens.extend(tok.encode(v)?);}
        let ids:Vec<usize>=t["labels"].as_array().context("labels")?.iter().map(|x|{
            let v=tok.encode(x.as_str().context("label")?)?;ensure!(v.len()==1,"label token");Ok(v[0]as usize)
        }).collect::<Result<_>>()?;
        ensure!(ids.len()==2 && ids[0]!=ids[1],"options");
        let token=tokens.pop().context("empty")?;
        g.reset()?;let _=g.prefill(&tokens)?;g.save_state()?;
        let (base,r0)=compute(g,token)?;
        let first=scores(&base,&ids,&base)?;
        let mut rows=Vec::new();
        for il in 0..40{
            let route=&r0[il];
            let other=|hit:bool| (0..256).find(|&e|!route.iter().any(|x|x.0==e as i32)&&g.cache.as_ref().unwrap().resident(il,e)==hit).context("inactive counterpart");
            let a=other(true)?;let b=other(false)?;
            let mut order:Vec<usize>=(0..8).collect();
            order.sort_by(|&a,&b|route[b].1.total_cmp(&route[a].1));
            for &rank in &[0usize,7,8]{
                let (evict,load)=if rank==8{(a,b)}else{
                    let(e,_,s)=route[order[rank]];if s>=0{(e as usize,b)}else{(a,e as usize)}
                };
                g.exchange18(il,evict,load)?;
                let (v,r)=compute(g,token)?;
                ensure!(r[..il]==r0[..il],"prior route drift");
                for (j,&(e,p,s))in route.iter().enumerate(){
                    let (id,w,slot)=r[il][j];
                    ensure!(e==id && p.to_bits()==w.to_bits(),"identity or gate changed");
                    if rank!=8 && j==order[rank]{ensure!((s>=0)!=(slot>=0),"no device change");}
                    else{ensure!(s==slot,"unrelated device changed");}
                }
                let mut reroutes=Vec::new();
                for h in il+1..40{
                    let diff=r[h].iter().filter(|x|!r0[h].iter().any(|y|x.0==y.0)).count();
                    if diff>0{reroutes.push((h,diff));}
                }
                let x=scores(&v,&ids,&base)?;
                if rank==8{ensure!(v==base && r==r0 && x==first,"unused expert control");}
                g.exchange18(il,load,evict)?;
                rows.push(json!({"layer":il,"rank":rank,"evict":evict,"load":load,"changes":reroutes,"result":x}));
            }
        }
        let (v,r)=compute(g,token)?;let end=scores(&v,&ids,&base)?;
        ensure!(v==base && r==r0 && end==first,"restore");
        writeln!(out,"{}",json!({"id":t["id"],"base":first,"baseline_routes":r0,"end":end,"labels":ids,
            "n":tokens.len()+1,"last":token,"rows":rows}))?;out.flush()?;
        if i%4==3{eprintln!("Q18PROBE {} questions",i+1);}
    }
    g.placement18("after");g.audit18()?;Ok(())
}
