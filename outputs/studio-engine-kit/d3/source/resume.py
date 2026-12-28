"""Resume the interrupted D2 comparison without modifying any completed attempt."""
from local import *
import campaign as c, cases, tempfile
def confirm():
    pt=read(ROOT/'pause.json')
    for n,h in read(ROOT/'d3-plan.json')['files'].items():require(ROOT/n,h)
    require(ROOT/'cases.json',pt['plan']);require(ROOT/'course.json',pt['training'])
    assert pt['completed']==37 and pt['next']==38 and pt['trial']==cases.schedule()[37]
    previous=ROOT/'frozen'/'results'
    assert len(pt['results'])==37
    usage=[];seen=[]
    for i,trial in enumerate(cases.schedule()[:37],1):
        f=previous/f'{i:03d}.json'
        require(f,pt['results'][f.name])
        r=read(f)
        assert all(r[k]==v for k,v in trial.items())
        usage+=r['usage']
        seen.append(f.name)
    assert {v.name for v in previous.glob('*.json')}==set(seen)
    old=rows(ROOT/'frozen/Engine/usage.json')
    assert len(old)==pt['logged'] and len(usage)==pt['expected']
    assert all(all(b[k]==v for k,v in a.items())for a,b in zip(usage,old[:len(usage)],strict=True))
    meta=read(ROOT/'before-run.json')
    assert pt['first']==meta['identity']['frozen']['first']==read(D2/'study-status.json')['first_hashes']['active']
    assert meta['identity']['frozen']['view']==sha(D2/'views/adaptive/side.q8')
    assert not (ROOT/'base').exists() and not (ROOT/'frozen_part2').exists()
    c.basics();c.runtime.clear()
    log('Verified checkpoint',len(seen),len(usage),'excluded',len(old)-len(usage))
    return pt,meta
def resume():
    pt,ledger=confirm()
    marker=ROOT/'halt'
    if marker.exists():
        assert marker.read_text('utf8').strip()=='Paused at user request.'
        marker.rename(ROOT/'halt-at-37.txt')
    c.verify_plan()
    needed=sum((RIG/'models'/n).stat().st_size for n in model_files)
    assert shutil.disk_usage(ROOT).free>needed+9*2**30
    prior=ROOT/'before-pause.json'
    if not prior.exists():shutil.copyfile(ROOT/'before-run.json',prior)
    assert ledger==read(prior)
    ledger.update(resume=dict(start=38,matched=54,unscored=1,at=time.strftime('%Y-%m-%d %H:%M:%S')))
    with tempfile.TemporaryDirectory(prefix='lab-shards-',dir=ROOT)as scratch:
        slot=Path(scratch).resolve()
        assert slot.parent==ROOT and slot.name.startswith('lab-shards-')and not list(slot.iterdir())
        for name in model_files:
            h=hashlib.sha256()
            with (RIG/'models'/name).open('rb')as fr,(slot/name).open('xb')as fw:
                while b:=fr.read(8<<20):
                    halt()
                    h.update(b)
                    assert fw.write(b)==len(b)
            assert h.hexdigest()==id1['shards'][name]
            log('staged',name)
        path=slot/model_files[0];previous=zero
        for name,start,target in [('frozen_part2',37,D2/'views/adaptive'),('base',0,zero)]:
            assert read(target/'binding.json')==read(zero/'binding.json')
            c.change(path,slot,previous,target);previous=target
            first=require(path,pt['first']if start else id1['shards'][model_files[0]])
            ledger['identity'][name]=dict(first=first,view=sha(target/'side.q8'))
            write(ROOT/'before-run.json',ledger)
            dest=ROOT/('frozen'if start else name)/'results'
            dest.mkdir(exist_ok=bool(start),parents=True)
            with c.serve(path,name)as dispatch:
                for i,t in enumerate(cases.schedule()[start:],start+1):
                    halt()
                    log('start',name,i,t['id'],t['effort'])
                    output=dest/f'{i:03d}.json'
                    assert not output.exists()
                    r=c.attempt(t,dispatch)
                    write(output,r)
                    log('done',name,i,r['ms'],len(r['actions']),r['usage'][-1]['finish'])
            s=(ROOT/name/'Engine/engine.log').read_text('utf8',errors='replace')
            assert 'STRATA_EXPERT_MB=1600'in s and 'mtp 0 (flag)'in s
            time.sleep(2)
        ledger['second']=require(slot/model_files[1],id1['shards'][model_files[1]])
    ledger['removed']=not slot.exists()
    write(ROOT/'before-run.json',ledger)
    log('finished',ledger['removed'])
if __name__=='__main__':
    if 'test'in sys.argv:confirm()
    else:
        resume()
        if 'train'in sys.argv:
            import pipeline
            pipeline.launch()
