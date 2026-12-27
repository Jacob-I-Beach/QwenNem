//! D2 CPU-only input identity check. Reads the tokenizer and synthetic requests.
use std::{env,io::{self,BufRead},path::Path};
use anyhow::Result;
use rusting_strata::{chat::Template,gguf::Gguf,tokenizer::Tokenizer,serve};
use serde_json::json;
fn main()->Result<()>{
    let f=env::args().nth(1).expect("first GGUF shard");
    let model=Gguf::open(Path::new(&f))?;
    let tok=Tokenizer::from_gguf(&model)?;
    for line in io::stdin().lock().lines() {
        let body=line?;
        let q=serve::chat_request(body.as_bytes())?;
        let (tpl,think)=Template::Qwen4{effort:None}.with_effort(q.reasoning_effort.as_deref(),q.think);
        let text=tpl.render(&q.messages,&q.tools,think.unwrap_or(false),false,true);
        let ids=tok.encode(&text)?;
        println!("{}",json!({"tokens":ids,"tools":q.tools.iter().map(|t|t.dump()).collect::<Vec<_>>()}));
    }
    Ok(())
}
