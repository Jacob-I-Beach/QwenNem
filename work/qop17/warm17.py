"""Keep an adaptive set of experts fixed and cross its origin with actual prior work."""
from paths17 import *
import stability17 as s,compare17 as analysis,struct
ORDER=['WNN','WTT','WNT','WTN']
def lock():
    return freeze(OUT/'warm-plan.json',dict(first=sha(OUT/'stability-plan.json'),driver=sha(H/'warm17.py'),launcher=sha(H/'warmserver17.py'),order=ORDER,
       purpose='After early placement comparisons, preload a different set into the same fixed execution policy. Compare membership selected after numerical or narrative warm-up, never target responses, with equal-set workloads under both types of history. Test whether absolute expert membership or continued adaptation is necessary for output differences. This is a follow-up on the 24 sensitivity prompts, not an independent evaluation or a moment-by-moment reproduction of adaptive execution.',
       design='For each fresh process initialize the native profile with a binary indicator of the GPU-resident set recorded immediately before the first scored request of A1N or A1T. Disable native pool swaps and prefill swaps with zero adaptation cadence and strict protection. Require identical set membership before and after every operation including the primers. Verify slot address order within each new process, not across the original and fresh processes. Same original weights. Same 1600 MiB allocation and loaded MTP1. W is warm fixed, second letter is placement source, third actual primer. Do not draw conclusions if the intended placement did not persist.',
       comparison='For WNN vs WNT, WTN vs WTT and F1N vs F1T measure changed texts, gains, losses and timing. Within a fixed prior workload compare membership effects WNN vs WTN and WNT vs WTT. Include throughput, correct work per minute and real residency. No personal profiles.'))
def profile(mask):
    out=[float(bool(int(d,16)&(1<<k)))for d in mask for k in range(4)]
    assert len(out)==41*256 and sum(out)==963
    return struct.pack('<'+str(len(out))+'f',*out)
def original(tag):
    r=read(OUT/('A1'+tag[1]+'.json'))['rows']
    assert r[2]['end']['mask']==r[3]['before']['mask']
    return r[2]['end']['mask']
def verify(t,ds):
    m=original(t)
    assert all(v[x]['mask']==m for v in ds['rows']for x in ('before','ready','end'))
    assert len({v[x]['slot_hash']for v in ds['rows']for x in ('before','ready','end')})==1
    analysis.receipt(ds,'F1'+t[-1])
def run():
    import lab17 as lab,warmserver17
    assert lock()==sha(OUT/'warm-plan.json')
    lab.st=warmserver17
    base=lab.kernels
    with lab.st.reserve('warm')as root:
        for name in ORDER:
            seed=profile(original(name))
            def init(path):
                p=base(path)
                (p/'rusting_strata/profile-qwen4exp-40x256-912.f32').write_bytes(seed)
                return p
            lab.kernels=init
            w=root/name
            with lab.serve(w,False,1)as z:
                rr=[]
                for t in s.preamble(name[-1])+s.cases17.stability():
                    before=z['call']('/api/stats');r=lab.ask(z,t);after=z['call']('/api/stats')
                    for k in ('drafts','experts'):
                        r[k]=[y-x for x,y in zip(before.get(k)or[0,0],after.get(k)or[0,0])]
                    rr.append(r);save(w/'visible.json',rr)
                    if len(rr)==1:
                        markers=lab.placements(w)
                        if len(markers)>=3:assert all(x['mask']==original(name)for x in markers)
            d=lab.logs(w,rr);d['loaded_profile']=digest(seed);d['resident_fixed']=True
            save(OUT/(name+'.json'),d);verify(name,d)
            print(name,'checked',round(sum(x['wall']for x in rr[3:]),2),flush=True)
    print('Warm fixed complete',now())
def analyze():
    q=s.cases17.stability()
    data={t:read(OUT/(t+'.json'))for t in ORDER+['F1N','F1T','A1N','A1T']}
    for t in ORDER:
        verify(t,data[t])
        assert data[t]['loaded_profile']==digest(profile(original(t)))
    table={};trials={}
    for key,ds in data.items():
        rr=trials[key]=ds['rows'][3:]
        score=[analysis.grade(x,t)for x,t in zip(rr,q,strict=True)]
        sec=sum(v['wall']for v in rr)
        table[key]=dict(correct=sum(score),scores=score,seconds=sec,per_min=sum(score)*60/sec,speed=sum(r['out']for r in rr)/sum(r['write']for r in rr),
            hits=sum(x['experts'][0]for x in rr)/max(1,sum(sum(x['experts']) for x in rr)))
    comparisons={}
    for a,b in [('WNN','WNT'),('WTN','WTT'),('WNN','WTN'),('WNT','WTT'),('F1N','F1T'),('A1N','A1T'),('A1N','WNN'),('A1T','WTT'),('F1N','WNN'),('F1T','WTT')]:
        x,y=trials[a],trials[b]
        assert all(i['request']==j['request']for i,j in zip(x,y))
        changed=[q[k]['id']for k,(i,j)in enumerate(zip(x,y))if i['reply']!=j['reply']]
        checks=[q[k]['id']for k,(i,j)in enumerate(zip(table[a]['scores'],table[b]['scores']))if i!=j]
        comparisons[a+'-'+b]=dict(outputs=len(changed),cases=changed,changed=len(checks),grades=checks,distance=analysis.dist(x[0]['before'],y[0]['before']))
    return dict(table=table,contrasts=comparisons)
if __name__=='__main__':
    if '--live'in sys.argv:run();save(OUT/'warm-results.json',analyze())
    else:print(lock())
