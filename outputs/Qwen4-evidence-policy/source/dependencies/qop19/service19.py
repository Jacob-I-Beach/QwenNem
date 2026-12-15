"""Project boundaries are file signals in the isolated lab directory, independent of model answers."""
from paths19 import *
import lab18 as lab,contextlib
import server19 as st
lab.st=st
def config(arm):
    if arm=='blankreset':return dict(profile=None,reset=True,frozen=False,lock=0)
    assert arm in ('stock','adaptive','warm','numbers','story','reset','high','low','protected','inverse')
    profile=None if arm in ('stock','adaptive') else 'narrative'if arm=='story'else'numerical'
    lock=0
    if arm in ('high','low','protected','inverse'):
        sel=read(OUT/'layers.json')['high'if arm in ('high','protected')else'low']
        lock=sum(1<<k for k in sel)
    return dict(profile=profile,reset=arm in ('reset','protected','inverse'),frozen=arm in ('numbers','story'),lock=lock)
@contextlib.contextmanager
def serve(folder,arm,audit=False):
    lab.check();st.idle()
    cfg=config(arm)
    st.EXE=lab.STOCK if arm=='stock' else lab.BIN
    st.CACHE=lab.kernels(folder.with_name(folder.name+'-cache'),cfg['profile'])
    marker=folder/'project.start'
    st.OPTIONS={} if arm=='stock'else dict(Q18_PROFILE='1',Q18_LOCK=str(cfg['lock']))
    if cfg['reset']:st.OPTIONS['Q18_BOUNDARY']=str(marker)
    if audit:st.OPTIONS['Q18_AUDIT']='1'
    if cfg['frozen']:st.OPTIONS.update(STRATA_ADAPT_EVERY='0',STRATA_PREFILL_PROTECT='strict')
    try:
        with st.instance(folder,chunk=2048,fixed=False,capacity=None,mtp=1)as z:
            assert z['config']['slots']==963,z['config']
            z['config'].update(arm=arm,policy=cfg,audit=audit)
            z['marker']=marker
            save(folder/'config.json',z['config'])
            yield z
    finally:st.OPTIONS={}
def boundary(z,first):
    if first:
        st.idle()
        z['call']('/slots/0?action=erase',{},timeout=45)
    if z['config']['policy']['reset']:
        if first:z['marker'].write_bytes(b'1')
        elif z['marker'].exists():z['marker'].unlink()
def ledger(path):
    f=path/'usage.json'
    return [{k:q.get(k)for k in ('at','prompt_tokens','cached_tokens','completion_tokens','prefill_ms','decode_ms','finish')}for line in f.read_bytes().splitlines()if line.strip()for q in [json.loads(line)]]if f.exists()else[]
def inspect(folder):
    cfg=read(folder/'config.json');ev=lab.events(folder);ll=ledger(folder);policy=cfg['policy']
    if cfg['arm']=='stock':assert not ev;return dict(config=cfg,usage=ll,records=[])
    init=ev[0];assert init['stage']=='init'and init['locked']==policy['lock']
    step=6 if cfg['audit']else 5
    assert len(ev)==1+step*len(ll),(len(ev),len(ll))
    rows=[]
    for i,l in enumerate(ll):
        group=ev[1+step*i:1+step*(i+1)]
        row={x['stage']:x for x in group}
        assert list(row)==['reset']+(['audit']if cfg['audit']else[])+['before','prefilled','logits','after']
        if cfg['audit']:assert row['audit']['size']==sum(x*y for x,y in zip(init['slots'],init['sizes']))
        rows.append(row)
        before=rows[0]['before']
        if i==0 and policy['profile']:
            assert before['mask']==lab.seed(policy['profile'])
        if row['reset']['reset']:assert row['before']['hash']==before['hash'] and row['before']['mask']==before['mask']
        elif i:assert row['before']['hash']==rows[i-1]['after']['hash']
        for k in ('before','prefilled','after'):
            x=row[k]
            assert x['n']==963
            if policy['frozen']:assert x['hash']==before['hash'] and x['mask']==before['mask']
            for j in range(40):
                if (policy['lock']>>j)&1:assert x['mask'][64*j:64*j+64]==before['mask'][64*j:64*j+64]
    return dict(config=cfg,geometry=init,usage=ll,records=rows)
