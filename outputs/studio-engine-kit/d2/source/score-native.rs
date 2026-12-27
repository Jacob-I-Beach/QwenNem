    if v["d2_score"].as_bool()==Some(true) {
        ensure!(!spans.is_empty(),"no supervised targets");
        let start=spans[0].0;
        let last=spans.last().unwrap().1;
        let mut scores=g.prefill(&ids[..start])?;
        let mut positions=Vec::new();
        for pos in start..last {
            if pos>start { scores=g.step(ids[pos-1])?; }
            if let Some(segment)=spans.iter().position(|&(a,b)|pos>=a&&pos<b) {
                let target=ids[pos]as usize;
                ensure!(target<scores.len(),"invalid label");
                let best=scores.iter().enumerate().max_by(|a,b|a.1.total_cmp(b.1).then_with(||b.0.cmp(&a.0))).unwrap().0;
                let peak=scores[best]as f64;
                let z=peak+scores.iter().map(|x|(*x as f64-peak).exp()).sum::<f64>().ln();
                let nll=z-scores[target]as f64;
                ensure!(nll.is_finite(),"nonfinite likelihood");
                positions.push(json!([pos,segment,target,best,nll,peak-scores[target]as f64]));
            }
        }
        writeln!(out,"{}",json!({"id":v["id"],"tokens":ids,"spans":spans,"positions":positions}))?;
        out.flush()?;
        if (id+1)%4==0 { eprintln!("D2 scored {} trajectories",id+1); }
        continue;
    }
