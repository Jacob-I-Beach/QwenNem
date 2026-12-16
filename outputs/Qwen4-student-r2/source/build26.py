"""Offline build from the verified RustingStrata archive, reusing existing measurement patches."""
from base26 import *
import compile19 as cc,build19
def stage():
    cc.H=H;cc.SRC=H/'engine';cc.OUT=OUT
    cc.extract()
    folder=cc.SRC/'src'
    for fn in ['main.rs','gpu_model.rs','gguf.rs','read16.rs']:
        text=build19.check(P/'qop16/engine/src'/fn,O/'Qwen4-shared-transfer','reader')
        if fn=='gpu_model.rs':
            begin=text.index('const BLOCKS16:')
            text=text[:begin]+f'const BLOCKS16:[usize;{len(BLOCKS)}]={BLOCKS};\n'+text[text.index('const TAP_BYTES:',begin):]
            text=text.replace('const TAP_BYTES:usize=576+4*(2048+1+4+2048+256);',
                'const OLD26:usize=576+4*(2048+1+4+2048+256);\nconst TAP_BYTES:usize=OLD26+4608+4*(2048+4);')
            text=text.replace('for j in (576..TAP_BYTES).step_by(4){result.push(f(j));}', '''
            for j in (576..OLD26).step_by(4){result.push(f(j));}
            for j in 0..4096{result.push(bytes[OLD26+j]as i8 as f32*f(OLD26+4096+4*(j/32)));}
            for j in (OLD26+4608..TAP_BYTES).step_by(4){result.push(f(j));}
            ''')
            before='            let post_hq = match &l.ffn {'
            assert text.count(before)==1
            text=text.replace(before,'''
            if nt==1 && let Some(dst)=&self.tap16 && let Some(ix)=BLOCKS16.iter().position(|&v|v==il){
                let input=match &l.mixer{ Mixer::Attn{..}=>"attq",Mixer::Delta{..}=>"oq" };
                let mut off=ix*TAP_BYTES+OLD26;
                for(name,n) in [(input,4608),("mix",8192),("inj",16)]{
                    g.dtod(&self.bufs[name],0,dst,off,n)?;
                    off+=n;
                }
            }
'''+before)
        if fn=='gguf.rs':
            line=next(x for x in text.splitlines()if 'unrecognized trial tensor'in x)
            spec=' || '.join('name=="'+k+'"'for k in targets())
            text=text.replace(line,'            anyhow::ensure!(('+spec+') && binding.ty==8,"unrecognized trial tensor");')
        if fn=='read16.rs':
            text=text.replace('let v:Vec<f32>=order.iter()', 'let pieces:Vec<String>=order.iter().map(|&i|String::from_utf8_lossy(tok.token_bytes(i as u32)).to_string()).collect();\n        let v:Vec<f32>=order.iter()')
            text=text.replace('"best":best','"pieces":pieces,"best":best')
        (folder/fn).write_bytes(text.encode())
    cc.build('r2')
    f=OUT/'r2-build.json';t=read(f);t['changes']='Read-only overlays allow 24 named Q8 projections. Captures also record packed mixer input, output and stream injections. Original files untouched.';save(f,t)
if __name__=='__main__':stage()
