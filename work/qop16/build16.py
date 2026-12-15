from paths16 import *
import compile16 as c,zipfile
def one(s,x,y):
    assert s.count(x)==1,(x,s.count(x))
    return s.replace(x,y,1)
def stage():
    c.extract()
    root=SRC/'src'
    with zipfile.ZipFile(ARCH)as z:
        text=lambda p:z.read('src/'+p).decode().replace('\r\n','\n')
        gpu=text('gpu_model.rs')
        gpu=one(gpu,'    pub cache: Option<ExpertCache>,','    pub cache: Option<ExpertCache>,\n    tap16: Option<Buf>,')
        gpu=one(gpu,'        Ok(GpuModel { m, gpu, layers,','''        let tap16=if std::env::var_os("RS16_TAP").is_some(){
            anyhow::ensure!(c.hc_n==4 && c.n_embd==2048 && c.hc_rank==256 && c.n_ff_shexp==512 && c.n_layer==40 && c.n_expert==256 && c.n_expert_used==8 && gpu.name()=="cuda","unexpected dimensions");
            Some(gpu.alloc(TAP_BYTES*BLOCKS16.len())?)
        }else{None};
        Ok(GpuModel { tap16, m, gpu, layers,''')
        needle="                    // Deferred into the next layer's hc_read, where it runs fused with the norm ("+chr(96)+"hc_defer"+chr(96)+")."
        gpu=one(gpu,needle,'''                    if nt==1 && let Some(dst)=&self.tap16 && let Some(ix)=BLOCKS16.iter().position(|&x|x==il) {
                        anyhow::ensure!(sg!=0 && !sh_gemm,"expected shared gate, single row");
                        let mut offset=ix*TAP_BYTES;
                        for (name,len)in [("shq",576),("shy",8192),("sg",4),("inj",16),("h",8192),("rl",1024)]{
                            g.dtod(&self.bufs[name],0,dst,offset,len)?;
                            offset+=len;
                        }
                    }
'''+needle)
        gpu+='\n'+(H/'taps.rs').read_text('utf8')
        gguf=text('gguf.rs')
        key='        if let Some(t) = g.tensors.get(PLE_TENSOR) {'
        gguf=one(gguf,key,'''        if let Some(path)=std::env::var_os("RS16_OVERLAY"){
            g.apply_tensor_overlay(Path::new(&path))?;
        }
'''+key)
        key='    fn take_ple(&mut self, mut s: Gguf, file: &Path)'
        i=gguf.index('    /// Takes the n-gram table,')
        overlay=(H/'overlay.rs').read_text('utf8')
        overlay=one(overlay,'        for (name, binding) in overlay.tensors {','''        for (name, binding) in overlay.tensors {
            anyhow::ensure!((name=="blk.39.ffn_down_shexp.weight" || name=="blk.38.ffn_down_shexp.weight" || name=="blk.37.ffn_down_shexp.weight" || name=="blk.35.ffn_down_shexp.weight") && binding.ty==8,"unrecognized trial tensor");''')
        gguf=gguf[:i]+overlay+gguf[i:]
        main=text('main.rs')
        key="            let tpl = template(&g);\n            // The video's vision tokens"
        main=one(main,key,'''            let tpl = template(&g);
            if let Some(path)=std::env::var_os("RS16_JOB"){
                let Runner::Gpu(ref mut gpu)=r else {anyhow::bail!("GPU required")};
                return read16::run(gpu,&tok,&tpl,std::path::Path::new(&path));
            }
            // The video's vision tokens''')
        for k,v in [('gpu_model.rs',gpu),('main.rs','mod read16;\n'+main),('gguf.rs',gguf),('read16.rs',(H/'read16.rs').read_text('utf8'))]:
            (root/k).write_bytes(v.encode())
    c.patchlog('reader')
if __name__=='__main__':
    stage();c.build('reader')
