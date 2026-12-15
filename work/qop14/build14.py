from paths14 import *
import compile14 as c,zipfile
def one(s,x,y):
    assert s.count(x)==1,(x,s.count(x))
    return s.replace(x,y,1)
def stage():
    c.extract()
    assert sha(P/'flex.patch')==read(P/'flex-build.json')['patch']
    for rel in ['gpu_model.rs','gpu_model/prefill.rs','gpu_model/phase.rs']:
        (SRC/'src'/rel).write_bytes((OLD/'engine/src'/rel).read_bytes())
    with zipfile.ZipFile(ARCH)as z:(SRC/'src/expert_cache.rs').write_bytes(z.read('src/expert_cache.rs'))
    c.patchlog('precursor')
    assert sha(OUT/'precursor.patch')==sha(P/'flex.patch')
    path=SRC/'src/expert_cache.rs'
    with zipfile.ZipFile(ARCH)as z:src=z.read('src/expert_cache.rs').decode().replace('\r\n','\n')
    pos='    /// Slots in the pools now, and their bytes and slots at the load.'
    path.write_bytes(one(src,pos,(H/'partial.rs').read_text(encoding='utf8')+'\n'+pos).encode())
    p=SRC/'src/gpu_model/phase.rs'
    src=p.read_text(encoding='utf8')
    src=one(src,'        cache.resize(self.m,&*self.gpu,bytes)?;',r'''        let incremental=std::env::var_os("RS14_PARTIAL").is_some();
        let audit=std::env::var_os("RS14_READBACK").is_some();
        let before=cache.slot_bytes_total();
        let (local,host,held,copied,new,fallback)=if incremental {
            cache.partial14(self.m,&*self.gpu,bytes)?
        }else if cache.resize(self.m,&*self.gpu,bytes)? {
            (0,cache.slot_bytes_total(),0,0,cache.slots(),0)
        }else{(0,0,before,0,0,0)};
        self.gpu.sync_freed()?;
        let (checked,layout)=cache.audit14(self.m,&*self.gpu,audit)?;
        eprintln!("POOLS14 resize partial={} goal={} before={} after={} local={} host={} held={} copied={} new_slots={} fallback={} checked={} layout={}",incremental as u8, bytes,before,cache.slot_bytes_total(),local,host,held,copied,new,fallback,checked,layout);''')
    p.write_bytes(src.encode())
if __name__=='__main__':
    stage()
    c.build('delta')
