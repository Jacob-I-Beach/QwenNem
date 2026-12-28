"""Build masked ballots, reconcile engine records, and tabulate the unchanged grading definitions."""
from local import *
import score,cases,database,collections
def trial_dir(label):
    return [(int(p.stem),read(p))for p in sorted((ROOT/label/'results').glob('*.json'))]
def anonymous(labels):
    flat={}
    for label in labels:
        for i,r in trial_dir(label):
            if not score.automated(r):
                line=dict(id=r['id'],answer=r['answer'])
                k=score.key(r);assert k not in flat or flat[k]==line
                flat[k]=line
    return dict(sorted(flat.items()))
def read_reviews():
    d={}
    if (ROOT/'reviews.txt').exists():
        for line in (ROOT/'reviews.txt').read_text('utf8').splitlines():
            if not line:continue
            k,grade,why=line.split(' ',2)
            assert k not in d and grade in ('pass','wrong','support','format')
            d[k]=(grade,why)
    return d
def package():
    import score
    recs=read_reviews();data=[];rc={}
    for arm in score.arms+['restored']:
        runs=trial_dir(arm)
        rr=[dict(arm=arm,index=i,**r,**score.audit(r,recs))for i,r in runs]
        rc[arm]=match(arm,rr)
        if arm=='restored':back=rr
        else:data.extend(rr)
    replay=[score.disposition(x)==score.disposition(y) for x,y in zip(data[:6],back,strict=True)]
    report=score.summarize(data)
    write(KIT/'results.json',report)
    write(KIT/'responses.json',data)
    write(KIT/'restore.json',dict(records=back,comparisons=replay,receipts=rc))
    write(KIT/'labels.json',recs)
    print('matched',sum(v['n']for v in rc.values()),'requests',replay)
def match(label,main):
    store=ROOT/label/'Engine'
    reference=rows(store/'usage.json')
    lines=(store/'engine.log').read_text('utf8',errors='replace').splitlines()
    vec=lambda rec:[rec[k]for k in ('prompt_tokens','cached_tokens','completion_tokens','prefill_ms','decode_ms','finish')]
    extra={}
    if label=='frozen':
        pause=read(ROOT/'pause.json')
        point=pause['expected']
        assert len(reference)==pause['logged']==point+1
        assert sum(len(r['usage'])for r in main[:37])==point
        supplement=ROOT/'frozen_part2/Engine'
        lines2=(supplement/'engine.log').read_text('utf8',errors='replace').splitlines()
        extra=dict(segment_end=37,first_requests=point,first_digest=digest([vec(v)for v in reference[:point]]),
                   unscored=vec(reference[-1]),resume_config=[s[11:]for s in lines2 if 'settings:'in s or 'GPU memory:'in s])
        assert any('STRATA_EXPERT_MB=1600'in s for s in lines2)
        reference=reference[:point]+rows(supplement/'usage.json')
    actual=[vec(v)for r in main for v in r['usage']]
    assert actual==[vec(v)for v in reference]
    opts=[s[11:]for s in lines if 'settings:'in s or 'GPU memory:'in s]
    assert len(opts)==2 and 'mtp 0 (flag)' in opts[-1] and any('STRATA_EXPERT_MB=1600'in s for s in lines)
    tests=read(ROOT/'parity.json')['tests']
    assert all(r['wires'][0]==tests[r['index']-1]['wire']and r['usage'][0]['prompt_tokens']==tests[r['index']-1]['length'] for r in main)
    return dict(n=len(actual),outputs=sum(v[2]for v in actual),sha=digest(actual),config=opts,**extra)
if __name__=='__main__':
    if sys.argv[1]=='mask':
        rows_anon=anonymous(score.arms+["restored"])
        write(ROOT/'masked.json',rows_anon)
        print('answers to review',len(rows_anon),'remaining',len(set(rows_anon)-set(read_reviews())))
    else:package()
