"""Two test-only RustingStrata hooks. The app installation and original checkpoint stay read-only."""
from base28 import *
import compile19 as cc,build19 as parent
# All these are Q8_0 and outside the original edited range.
NAMES=[native(i,n)for i in [36,37,38,39]for n in ['ffn_down_shexp','ffn_gate_shexp']]+[native(i,'ssm_out')for i in [36,37,38]]+[native(39,'attn_'+s)for s in ['q','k','v','output']]
def build():
    cc.H=H;cc.SRC=H/'engine';cc.OUT=OUT
    cc.extract()
    assert all(IDX[n]['ggml_type']==8 and not IDX[n]['differs_from_stock']for n in NAMES)
    for fn in ['expert_cache.rs','gpu_model.rs','main.rs','run18.rs','gguf.rs']:
        t=parent.check(P/'qop19/engine/src'/fn,O/'Qwen4-daily-controls','paired')
        if fn=='gguf.rs':
            line=next(x for x in t.splitlines()if 'unrecognized trial tensor'in x)
            spec=' || '.join('name=="'+k+'"'for k in NAMES)
            t=t.replace(line,'            anyhow::ensure!(('+spec+') && binding.ty==8,"unrecognized trial tensor");')
        if fn=='main.rs':
            match="            let tpl = template(&g);"
            assert t.count(match)==1
            t='mod capture27;\n'+t.replace(match,'''            let tpl = template(&g);
            if let Some(file)=std::env::var_os("RS27_JOB"){
                let Runner::Gpu(ref mut gpu)=r else {anyhow::bail!("GPU required")};
                return capture27::run(gpu,&tok,&tpl,std::path::Path::new(&file));
            }''')
        (cc.SRC/'src'/fn).write_bytes(t.encode())
    shutil.copyfile(H/'capture27.rs',cc.SRC/'src/capture27.rs')
    p=cc.SRC/'src/gpu_model/prefill.rs'
    import zipfile
    with zipfile.ZipFile(cc.ARCH)as ar:
        s=ar.read('src/gpu_model/prefill.rs').decode('utf8').replace('\r\n','\n')
    key='            pp.mark(&**g, pf_prof::MOE)?;\n            probe(&mut tr, "| ffn", &pf.slab, x, d, t)?;'
    assert s.count(key)==1
    # fixed layer boundary after a complete prefix. Only the dedicated job mode gets a path.
    s=s.replace(key,key+'''
            if (il==35 || (il>=36 && il<=39 && std::env::var_os("RS28_FULL").is_some())) && std::env::var_os("RS27_JOB").is_some() && let Some(dir)=std::env::var_os("RS27_DEST") {
                use std::io::Write as _;
                anyhow::ensure!(d==8192 && pos0==0 && t<=1024 && x==base, "boundary shape or chunk mismatch");
                let mut bytes=vec![0u8;4*d*t];
                g.dtoh(&pf.slab,0,&mut bytes)?;
                std::fs::OpenOptions::new().append(true).create(true).open(std::path::Path::new(&dir).join(format!("x{il}.f32")))?.write_all(&bytes)?;
            }''')
    assert s.count('RS27_DEST')==1
    p.write_bytes(s.encode())
    channel()
    cc.build('r4')
    meta=read(OUT/'r4-build.json');meta['changes']='In explicit synthetic job mode only, capture the four native residual streams at block 35 (diagnostics through 39). 15 Q8 overlay names and optional Qwen4 action-region parsing. No router changes.';save(OUT/'r4-build.json',meta)
def channel():
    import zipfile
    with zipfile.ZipFile(cc.ARCH)as ar:
        c=ar.read('src/chat.rs').decode('utf8').replace('\r\n','\n')
    c=c.replace('pub struct Hold { pub text: String,','pub struct Hold { protect28: bool, open28: bool, pub text: String,')
    c=c.replace('self.text[from..].find(self.tag()).filter','self.text[from.max(self.action_offset28())..].find(self.tag()).filter')
    c=c.replace('self.held = true; from + p','self.held = true; from.max(self.action_offset28()) + p')
    assert c.count('self.action_offset28()')==2
    c+='\n'+(H/'channel28.rs').read_text('utf8')
    (cc.SRC/'src/chat.rs').write_bytes(c.encode())
    path=cc.SRC/'src/main.rs'
    s=path.read_text('utf8')
    s=s.replace('fn main() {','''fn main() {
    if std::env::var_os("RS28_REPLAY").is_some(){replay28();return;}''',1)
    start='            let think_open = prompt.trim_end().ends_with("<think>");'
    assert s.count(start)==1
    s=s.replace(start,start+'''
            hold.region28(think_open, matches!(tpl,Template::Qwen4{..}) && std::env::var_os("RS28_CHANNEL").is_some());''')
    s=s.replace('tpl.partial_calls(&hold.text, &req.tools)','tpl.partial_calls(hold.action_text28(), &req.tools)')
    s=s.replace('let full = if tools { tpl.parse_calls(&hold.text, &req.tools) } else { None };','''let action28=hold.action_text28();
            let full = if tools { tpl.parse_calls(action28, &req.tools) } else { None };''')
    key='let calls = full.or_else(|| tpl.finished_calls(&hold.text, &req.tools).filter(|_| tools));'
    assert s.count(key)==1
    s=s.replace(key,'''let calls = full.or_else(|| tpl.finished_calls(action28, &req.tools).filter(|_| tools))
                .map(|(front,c)| (format!("{}{}", hold.before_actions28(),front),c));
            if std::env::var_os("RS28_COUNTS").is_some() {
                let limit = if think_open||hold.text.trim_start().starts_with("<think>"){hold.text.find("</think>").map_or(hold.text.len(), |p|p+8)}else{0};
                let (a,b)=hold.text.split_at(limit);
                let candidate=|v:&str|tpl.parse_calls(v,&req.tools).or_else(||tpl.finished_calls(v,&req.tools)).map(|z|z.1);
                let old=candidate(&hold.text);
                let new=candidate(b);
                eprintln!("R28COUNTS {}",serde_json::json!({"opened":think_open,"closed":a.ends_with("</think>"),
                   "draft_open":a.matches("<tool_call>").count(),"draft_close":a.matches("</tool_call>").count(),
                   "visible_open":b.matches("<tool_call>").count(),"visible_close":b.matches("</tool_call>").count(),
                   "original":old.as_ref().map_or(0,Vec::len),"separated":new.as_ref().map_or(0,Vec::len),"same":old==new}));
            }''')
    s+='\n'+(H/'replay28.rs').read_text('utf8')
    path.write_bytes(s.encode())
if __name__=='__main__':build()
