fn replay28() {
    let tpl=Template::Qwen4{effort:None};
    let tool=serde_json::json!({"type":"function","function":{"name":"lookup","parameters":{"type":"object","properties":{"key":{"type":"string"}}}}});
    let body=serde_json::to_vec(&serde_json::json!({"messages":[{"role":"user","content":"test"}],"tools":[tool]})).unwrap();
    let req=serve::chat_request(&body).unwrap();
    let draft="<tool_call>\n<function=lookup>\n<parameter=key>\ndraft\n</parameter>\n</function>\n</tool_call>";
    let live=draft.replace("draft","issued");
    let mut n=0;
    for (name,open,text,want) in [
       ("direct",false,live.clone(),1),("closed",true,format!("notes</think>{live}"),1),
       ("quote",true,format!("example <tool_call> format</think>{live}"),1),
       ("two",true,format!("{draft}</think>{live}"),1),
       ("never",true,draft.to_string(),0),("text",true,format!("{draft}</think>Finished."),0),
       ("split",false,format!("<think>{draft}</think>{live}"),1),
       ("unfinished",true,"<tool_call></think><tool_call>\n<function=lookup>".to_string(),0),
       ("prose",true,"I'm considering something.</think>OK".to_string(),0),
       ("parallel",true,format!("check</think>{live}{live}"),2)
    ] {
        let mut old=0;
        let mut old_extra=false;
        let mut old_stream=false;
        for split in 0..=text.len(){
            if !text.is_char_boundary(split){continue}
            for fixed in [false,true]{
                let mut hold=Hold::new(true,vec![]);hold.region28(open,fixed);
                let mut pending=String::new();
                for piece in [&text[..split],&text[split..]]{
                    pending.push_str(hold.push(piece));
                    let partial=tpl.partial_calls(hold.action_text28(),&req.tools);
                    let leak=partial.iter().any(|v|v.1.contains("draft"));
                    if fixed {assert!(!leak, "stream {name}");}
                    else {old_stream|=leak;}
                }
                let b=hold.action_text28();
                let z=tpl.parse_calls(b,&req.tools).or_else(||tpl.finished_calls(b,&req.tools));
                let calls=z.map_or(vec![],|x|x.1);
                if fixed{
                    assert_eq!(calls.len(),want,"case {name}");
                    assert!(calls.iter().all(|v|v.1.contains("issued")));
                    if want>0 {assert!(!pending.contains("issued"));}
                    if name=="text"{assert!(pending.ends_with("Finished."));}
                    n+=1;
                }else{old=calls.len();old_extra|=calls.iter().any(|x|x.1.contains("draft"));}
            }
        }
        println!("R28 {}",serde_json::json!({"case":name,"old":old,"old_draft_final":old_extra,"old_draft_stream":old_stream,"new":want,"new_draft":false}));
    }
    println!("R28 splits {n}");
}
