"""Pin native placement and record the whole engine ledger for original, identical and R2 overlays."""
from base26 import *
import compile19 as cc,build19 as prior, service19 as s,contextlib
from choose26 import binding
st=s.st;st.ROOT_BENCH=WORK;BIN=H/'measure.exe'
def compile_server():
    cc.H=H;cc.SRC=H/'evaluator';cc.OUT=OUT
    cc.extract()
    for name in ['expert_cache.rs','gpu_model.rs','main.rs','run18.rs','gguf.rs']:
        text=prior.check(P/'qop19/engine/src'/name,O/'Qwen4-daily-controls','paired')
        if name=='gguf.rs':
            line=next(x for x in text.splitlines()if 'unrecognized trial tensor'in x)
            spec=' || '.join('name=="'+k+'"' for k in targets())
            text=text.replace(line,'            anyhow::ensure!(('+spec+') && binding.ty==8,"unrecognized trial tensor");')
            assert text==(H/'engine/src/gguf.rs').read_text('utf8')
        (cc.SRC/'src'/name).write_bytes(text.encode())
    cc.build('measure')
    data=read(OUT/'measure-build.json')
    data['changes']='Reuses the previous engine controls and accepts only the 24 whitelisted R2 projection names with Q8 layout checks.'
    save(OUT/'measure-build.json',data)
@contextlib.contextmanager
def use(path,tag,adapt=False):
    assert sha(BIN)==read(OUT/'measure-build.json')['digest']
    q=binding(tag);prev=st.instance
    def select(*a,**kw):
        st.EXE=BIN
        if q:st.OPTIONS['RS16_OVERLAY']=str(q)
        return prev(*a,**kw)
    st.instance=select
    try:
        with s.serve(path,'adaptive'if adapt else'numbers')as z:
            text=(path/'stderr.log').read_text('utf8',errors='replace')
            assert ('research tensor overlay: 24 validated bindings' in text)==bool(q),text[-370:]
            if q:assert str(q.parent/'weights.q8')in text
            z['config'].update(variant=tag,binding=sha(q)if q else None)
            save(path/'config.json',z['config'])
            yield z
    finally:st.instance=prev
if __name__=='__main__':compile_server()
