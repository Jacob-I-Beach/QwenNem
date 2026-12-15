"""Uses RustingStrata by Vasyl Trefilov. Isolated research build, pinned sources only."""
from paths19 import *
import compile19 as b,zipfile,difflib
OLD=H.parent/'qop16'
def check(f,project,key):
    a=read(project/(key+'-build.json'))
    assert a['archive']==sha(ARCH)and a['patch']==sha(project/(key+'.patch'))
    expected=(project/(key+'.patch')).read_text('utf8')
    n=f.relative_to(f.parents[1]).as_posix()
    with zipfile.ZipFile(ARCH)as z:
        raw=z.read(n).decode().replace('\r\n','\n')if n in z.namelist()else ''
    data=f.read_text('utf8')
    diff=''.join(difflib.unified_diff(raw.splitlines(True),data.splitlines(True),fromfile='a/'+n if raw else '/dev/null',tofile='b/'+n))
    assert diff and diff in expected,n
    return data
def stage():
    b.extract()
    for n in ['expert_cache.rs','gpu_model.rs','main.rs','run18.rs']:
        data=check(LAST/'engine/src'/n,PRIOR,'study')
        if n=='expert_cache.rs':
            # Include the unused mock constructor for Rust's cfg(test) as well as the release path.
            data=data.replace('ExpertCache { pools: vec![pool],','ExpertCache { anchor18:None, pools: vec![pool],')
        (SRC/'src'/n).write_bytes(data.encode())
    data=check(OLD/'engine/src/gguf.rs',O/'Qwen4-shared-transfer','reader')
    assert 'RS16_OVERLAY'in data and 'blk.39.ffn_down_shexp.weight'in data
    (SRC/'src/gguf.rs').write_bytes(data.encode())
    b.patchlog('paired')
    print('Combined exact prior verified sources',sha(OUT/'paired.patch'),flush=True)
if __name__=='__main__':
    stage()
    if '--build'in sys.argv:b.build('paired')
