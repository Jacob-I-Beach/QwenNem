"""Offline replay for the research package. No model files, network or GPU."""
from tasks import *
import tempfile,statistics,os
import grade
from checks import verify,clean
from route import single,dispatch,run_files,ROUTES
from test_certify import run as test_solvers
def validate():
    if not __debug__:raise RuntimeError('Run without -O')
    if (ROOT/'sha256.json').is_file():
        index=read(ROOT/'sha256.json')
        for p,v in index.items():assert sha(ROOT/p)==v,p
        print(len(index),'archived files verified')
    grade.validate()
    spec=read(OUT/'protocol.json')
    assert spec['inputs']==JOBS and spec['system']==SYSTEM
    for rel,h in spec['sourcelock'].items():assert sha(ROOT/rel)==h
    rows=read(OUT/'requests.json')
    link=read(OUT/'integrity.json')
    by={(r['mode'],r['k'],r['key']):r for r in rows}
    assert len(rows)==len(by)==link['queued']
    attempts={x['id']:x for x in read(OUT/'attempts.json')}
    assert len(attempts)==len(rows)
    with tempfile.TemporaryDirectory() as tmp:
        for i,((mode,k,key),r) in enumerate(by.items()):
            w=link['workers'][r['block']];j=r['index']
            log=w['usage'][j+1]
            assert w['k']==k and w['queue'][j-1]==[mode,key] and all(w['anchor']['matched'].values())
            assert r['tokens_sha256']==digest(compact(r['ids']).encode())
            assert r['request_sha256']==digest(compact(r['request']).encode())
            assert len(r['ids'])==log['prompt_tokens'] and log['cached_tokens']==0 and log['completion_tokens']==r['timings']['predicted_n']
            assert r['finish']==log['finish'] and abs(log['decode_ms']-r['timings']['predicted_ms'])<.005
            t=JOBS[key]
            assert verify(t,r['answer'],r['finish'])==r['check']
            if mode in ('redo','fix'):
                raw=by['draft',8,key]
                fb=raw['check']['witness']
                assert r['source_hash']==digest(compact([raw['answer'],fb]).encode())
                q=request(key,mode,raw['answer'],fb)
            else:
                q=request(key,'first'if mode in ('repeat','sample')else mode,seed=9901 if mode=='sample'else 1267,temp=.45 if mode=='sample'else 0.)
            assert r['request']==q
            if mode not in ('draft','fix'):assert r['ids']==by[mode,20-k,key]['ids']
            direct=single(r,Path(tmp)/f'direct-{i}')
            original=attempts[f'{r["block"]}-{j:02d}']
            assert direct['artifact']==original['artifact'] and original['raw_answer']==r['answer']
            assert (direct['timely'] and grade.score(t,r['answer'],r['finish'],direct['artifact']))==original['success']
        deliveries=read(OUT/'deliveries.json')
        assert len(deliveries)==len(set((x['policy'],x['key'])for x in deliveries))==len(JOBS)*len(ROUTES)
        for i,old in enumerate(deliveries):
            key=old['key'];t=JOBS[key]
            new=run_files(dispatch(old['policy'],key,by),Path(tmp)/f'route-{i}')
            for field in ('stages','decision','finish','tokens','delivered','model_and_checks_s','guard','artifact'):assert new[field]==old[field],(i,key,field)
            assert abs(old['elapsed']-old['model_and_checks_s']-old['file_s']-old['controller_s'])<.00001
            assert (old['elapsed']<=90 and grade.score(t,new['raw_answer'],new['finish'],new['artifact']))==old['success']
    results=read(OUT/'results.json')
    for c in ('fresh','known'):
        for pol in ROUTES:
            records=[x for x in deliveries if x['policy']==pol and x['cohort']==c]
            summary=results[c]['summary'][pol]
            assert sum(x['success']for x in records)==summary['success']
            assert round(sum(min(90,x['elapsed'])for x in records),4)==summary['total_s']
            for secs in [15,30,60,90]:assert sum(x['success']and x['elapsed']<=secs for x in records)==summary['pass_by_s'][str(secs)]
        print(c,{p:s['success']for p,s in results[c]['summary'].items()})
    diag=OUT/'format'
    if (diag/'outcomes.json').is_file():
        sub=read(diag/'protocol.json')
        guided=read(diag/'requests.json')
        scores=read(diag/'outcomes.json')
        log=read(diag/'receipts.json')
        assert sha(OUT/'protocol.json')==sub['protocol'] and sha(HERE/'contracts.py')==sub['sha256']
        assert len(guided)==len(scores)==len(sub['queue'])==len(log['usage'])-2
        with tempfile.TemporaryDirectory() as tmp:
            for i,(r,s,(key,mode,arm)) in enumerate(zip(guided,scores,sub['queue'])):
                assert r['key']==key and r['mode']==mode and s['arm']==arm
                control=by[mode,8,key]
                assert r['ids']==control['ids'] and r['request_sha256']==digest(compact(r['request']).encode())
                assert r['request']==dict(control['request'],**({'grammar':sub['rules'][key]} if arm=='guide' else {}))
                for choice,record in [('before',control),('after',r)]:
                    f=single(record,Path(tmp)/(choice+str(i)))
                    assert s[choice]['passed']==(grade.score(JOBS[key],record['answer'],record['finish'],f['artifact']) and f['timely'])
                    assert s[choice]['effect']==f['artifact']
        counts=read(diag/'results.json')
        for c in ('fresh','known'):
            for mode in ('first','draft'):
                for side in ('before','after'):
                    n=sum(s[side]['passed']for s in scores if s['arm']=='guide' and s['mode']==mode and s['cohort']==c)
                    assert n==counts[c][mode][side]['solved']
        print(len(guided),'format follow-ups verified')
        from proofs import checked
        recipe=read(diag/'recipe.json')
        assert recipe['solver']==sha(HERE/'certify.py') and recipe['format_protocol']==sha(diag/'protocol.json')
        candidates=read(diag/'policies.json')
        guided={(r['key'],r['mode']):r for r in guided if 'grammar' in r['request']}
        assert len(guided)==26
        def accept(t,record):
            if verify(t,record['answer'],record['finish'])['status']!='pass':return False
            if t['key'] in ('studio','timelog'):
                return checked(t,record['answer'])['decision'] in ('optimal','correct')
            return True
        for mode in ('G8','C8'):
            sel=[r for r in candidates['routes'] if r['policy']==mode]
            assert len(sel)==len({r['key']for r in sel})==16
            with tempfile.TemporaryDirectory() as tmp:
                for j,r in enumerate(sel):
                    k=r['key'];t=JOBS[k]
                    assert t['cohort']=='fresh'
                    if (k,'first') not in guided:
                        control=next(x for x in deliveries if x['key']==k and x['policy']=='B8')
                        assert r==dict(control,policy=mode,decision='ordinary independent reasoning')
                        continue
                    wanted=['first']
                    if mode=='C8' and t['check']:
                        wanted=['draft']
                        if not accept(t,guided[k,'draft']):wanted.append('first')
                    assert r['stages']==wanted
                    response=guided[k,wanted[-1]]
                    usable=mode=='G8' or not t['check'] or accept(t,response)
                    assert r['raw_answer']==(response['answer']if usable else '')
                    assert abs(sum(guided[k,m]['wall_s'] for m in wanted)+r['review_s']+r['file_s']-r['elapsed'])<1e-5
                    f=single(dict(response,answer=r['raw_answer']),Path(tmp)/str(j))
                    assert r['artifact']==f['artifact']
                    assert (grade.score(t,r['raw_answer'],r['finish'],f['artifact']) and r['elapsed']<=90)==r['success']
            summary=candidates['results'][mode]['summary']
            assert sum(e['success']for e in sel)==summary['success'] and round(sum(e['elapsed']for e in sel),4)==summary['total_s']
            print(mode,summary['success'],'verified, elapsed',summary['total_s'])
    checks=test_solvers();assert checks['valid_proposals']=={'dominated':6213,'optimal':559}
    print(len(rows),'main and diagnostic requests and',len(deliveries),'reconstructed deliveries verified, including disposable file replays.')
if __name__=='__main__':validate()
