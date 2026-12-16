"""Follow-up after the initialization check distinguished 40 and 41 pools of experts."""
from base28 import *
import benchmark28 as b
import draft_instance28 as drv
r=b.rt
def events(p,depth,log='stderr.log'):
    data=[]
    for line in (p/log).read_text('utf8',errors='replace').splitlines():
        if not line.startswith('Q18'):continue
        parts=line.split()
        if parts[0]=='Q18PLACE':
            _,key,n,h,m,s=parts
            assert int(n)==int(m,16).bit_count() and len(m)==(40+depth)*64
            data.append(dict(stage=key,n=int(n),hash=h,mask=m,swaps=int(s)))
        elif parts[0]=='Q18INIT':data.append(dict(stage='init',**json.loads(line.split(' ',1)[1])))
        elif parts[0]=='Q18BEGIN':
            _,reset,count,size,micros,swaps=parts
            data.append(dict(stage='reset',reset=bool(int(reset)),count=int(count),size=int(size),micros=int(micros),swaps=int(swaps)))
        elif parts[0]=='Q18LOGIT':data.append(dict(stage='logits',digest=parts[1],top=int(parts[2])))
        elif parts[0]=='Q18AUDIT':data.append(dict(stage='audit',size=int(parts[1])))
    return data

def spec():
    return freeze(OUT/'draft-check.json',dict(source=sha(H/'draft_check28.py'),adapter=sha(OUT/'draft-probe.json'),pilot=sha(OUT/'draft-match.json'),build=sha(OUT/'r4draft-build.json'),anchor=sha(OUT/'draft-plan.json'),
         goal='Keep the same 940 main-layer resident experts across MTP 0 and 1 under each preload. The MTP 1 draft layer uses another 23 slots that do not exist at MTP 0. The initial MTP 0 launcher had 980 slots and was closed before scoring. Verify the first 40 masks bit by bit for every model call.'))
def variant(arm,n):
    cfg=r.srv.config(arm)
    expected=r.srv.lab.seed(cfg['profile'])[:64*(40+n)]
    slots=940+23*n
    assert len(expected)==64*(40+n)and int(expected,16).bit_count()==slots
    @contextlib.contextmanager
    def launch(folder,policy,audit=False):
        r.st.idle();r.check()
        r.st.EXE=r.BIN
        r.st.CACHE=r.srv.lab.kernels(folder.with_name(folder.name+'-cache'),cfg['profile'])
        if n==0:
            file=r.st.CACHE/'rusting_strata'/r.srv.lab.PROFILE
            assert file.stat().st_size==41984
            file.write_bytes(file.read_bytes()[:40*256*4])
        r.st.OPTIONS=dict(Q18_PROFILE='1',Q18_LOCK='0',STRATA_ADAPT_EVERY='0',STRATA_PREFILL_PROTECT='strict',STRATA_EXPERT_MB='1600'if n else'1528')
        try:
            with r.st.instance(folder,chunk=2048,fixed=False,capacity=None,mtp=n)as z:
                assert z['config']['slots']==slots,z['config']['slots']
                z['config'].update(arm=arm,policy=cfg,audit=False)
                save(folder/'config.json',z['config'])
                yield z
        finally:r.st.OPTIONS={}
    def examine(loc):
        config=read(loc/'config.json');log=events(loc,n);usage=r.srv.ledger(loc)
        assert len(log)==1+5*len(usage)
        assert log[0]['slots'][:10]==[94]*10,log[0]
        rows=[]
        for i,u in enumerate(usage):
            v={t['stage']:t for t in log[1+5*i:6+5*i]}
            assert list(v)==['reset','before','prefilled','logits','after']
            for step in ['before','prefilled','after']:
                m=v[step]['mask']
                assert v[step]['n']==slots and m==expected,(v[step]['n'],len(m),len(expected),int(m,16).bit_count(),(int(m,16)^int(expected,16)).bit_count())
            rows.append(v)
        return dict(config=config,usage=usage,geometry=log[0],records=rows)
    return launch,examine
def run(prefix):
    r.BIN=H/'r4draft.exe'
    def check():
        assert __debug__ and sha(r.BIN)==read(OUT/'r4draft-build.json')['digest']
        r.native26.check()
    r.check=check
    spec();reg=read(OUT/'draft-plan.json');bank=read(OUT/'test-inputs.json')['subjects']
    jobs=[(bank[k],'lookup')for k in reg['inputs']]
    before=r.st.instance,r.srv.serve,r.srv.inspect
    with r.st.reserve(prefix)as root:
        try:
            for arm,n in reg['schedule']:
                f=OUT/f'draft-final/{arm}{n}.json'
                if f.exists():continue
                r.st.instance=drv.experiment
                r.srv.serve,r.srv.inspect=variant(arm,n)
                d=b.run_one(root/(arm+str(n)),'upper',jobs)
                save(f,d)
                print(arm,n,[(q['id'],q['first'],q['exact'])for q in d['rows']],flush=True)
        finally:r.st.instance,r.srv.serve,r.srv.inspect=before
if __name__=='__main__':run('draft-verified')
