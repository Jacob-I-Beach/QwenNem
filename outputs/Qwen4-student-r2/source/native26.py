"""Measurement on the installed two-shard checkpoint. Never write to the source model."""
from base26 import *
import lab16,server19 as st
import contextlib
st.ROOT_BENCH=WORK;lab16.st=st
def check():
    st.available()
    assert sha(EXE)==read(OUT/'r2-build.json')['digest']
    assert sha(APP/'runtime/rustingstrata.exe')==read(O/'Qwen4-tool-discovery/identity.json')['settings']['runtime']
    assert sha(O/'Qwen4-supervision/future-replication.zip')==read(O/'Qwen4-supervision/candidates-lock.json')['future_replication_sha256']
lab16.EXE=EXE;lab16.check=check
def capture(folder,tag,items,features=False,overlay=None):
    loc=lab16.invoke(folder,tag,items,features=features,binding=overlay)
    q=read(loc/'receipt.json')
    q.update(actual_driver=sha(H/'native26.py'),reader=sha(EXE))
    save(loc/'receipt.json',q)
    return loc
@contextlib.contextmanager
def serve(folder,name,binding=None):
    check();st.EXE=EXE;st.CACHE=lab16.kernel_dir(folder/(name+'-cache'))
    st.OPTIONS={'RS16_OVERLAY':str(binding)}if binding else{}
    try:
        with st.instance(folder/name,chunk=2048,fixed=True,capacity=963,mtp=1)as z:
            if binding:assert 'research tensor overlay: 24 validated bindings' in (folder/name/'stderr.log').read_text('utf8',errors='replace')
            yield z
    finally:st.OPTIONS={}
def smoke():
    prompts=lab16.smoke()[:2]
    prompts.append(dict(id='tool',messages=[dict(role='user',content='Look up today’s published program at the theater.')],tools=[dict(type='function',function=dict(name='search_sources',description='Search public notices',parameters=dict(type='object',properties=dict(query=dict(type='string')),required=['query'])))],labels=['<tool_call>','The']))
    with st.reserve('signal')as p:
        y=capture(p,'read',prompts,True)
        check_taps(y)
        b=capture(p,'plain',prompts)
        assert lab16.load(b)==lab16.load(y)
        assert lab16.load(b)[2]['labels'][0]==248058
        print('Matching native calls, hooks on/off',len(prompts))
def check_taps(y):
    import numpy as np, math16 as m
    x=np.memmap(y/'states.f32',dtype='<f4',mode='r').reshape(len(lab16.load(y)),-1)
    assert x.shape[1]==len(BLOCKS)*11017+26880,(x.shape,read(y/'complete.json'))
    rel=lambda a,b:float(np.linalg.norm(a-b)/np.linalg.norm(b))
    a={}
    for j,i in enumerate(BLOCKS):
        z=x[:,11017*j:11017*(j+1)]
        e=rel(z[:,4869:8965]@m.weight(mixer(i)).T,z[:,8965:11013])
        d=rel(z[:,:512]@m.weight(shared(i)).T,z[:,512:2560])
        print(i,e,d,flush=True)
        a[str(i)]=dict(mixer=e,shared=d)
    save(OUT/(y.name+'-projection-checks.json'),a)
    assert max(max(k.values()) for k in a.values())<2e-5
if __name__=='__main__':smoke()
