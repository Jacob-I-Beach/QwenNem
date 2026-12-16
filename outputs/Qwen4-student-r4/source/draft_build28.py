"""Preserve the R4 engine. Make the lab's geometry check aware of no draft layer."""
from base28 import *
import compile19 as c
def build():
    c.H=H;c.SRC=H/'draft-engine';c.OUT=OUT
    src=H/'engine';rel='src/expert_cache.rs';a='self.layers.len()==41 && self.n_expert==256';b='matches!(self.layers.len(),40|41) && self.n_expert==256'
    assert sha(H/'r4.exe')==read(OUT/'r4-build.json')['digest']
    if not c.SRC.exists():shutil.copytree(src,c.SRC)
    old=(src/rel).read_text('utf8');assert old.count(a)==1
    (c.SRC/rel).write_bytes(old.replace(a,b).encode())
    c.build('r4draft')
    p=OUT/'r4draft-build.json';d=read(p)
    aa=(OUT/'r4.patch').read_text('utf8');bb=(OUT/'r4draft.patch').read_text('utf8')
    assert aa.count(a)==1 and aa.replace(a,b)==bb
    d['changes']='Same as the primary R4 build, plus lab geometry checks for 40 main layers alone or with a 41st draft layer. Same 256 experts per layer on CUDA.'
    save(p,d)
if __name__=='__main__':build()
