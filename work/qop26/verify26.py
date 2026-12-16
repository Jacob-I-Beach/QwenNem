"""Offline, standard library audit of R2 lineage, controls, exported-weight results and paired analysis."""
from pathlib import Path
import hashlib,sys,json,math,collections,statistics,runpy
def verify(root):
    if not __debug__:raise RuntimeError('Use Python without -O')
    root=root.resolve(strict=True)
    def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
    read=lambda p:json.loads((root/p).read_bytes())
    manifest=(root/'SHA256SUMS').read_text('utf-8').splitlines()
    for l in manifest:
        h,p=l.split('  ',1);assert (root/p).resolve().is_relative_to(root)and sha(p)==h,p
    lineage=read('lineage.json');samples=read('ancestry.json');directions=read('portable.json')
    assert len(lineage['files'])==2 and set(lineage['changed'])==set(samples['rows'])and len(samples['rows'])==78
    assert all(v['with_delta']<v['original']<v['reverse']for v in samples['rows'].values())
    assert len({v['expert']for v in samples['rows'].values()if v['expert']is not None})==26
    fit=read('fit.json')
    assert directions['native']==fit['factor_hash']and directions['count']==fit['coefficient_count']==835584
    assert len(fit['blocks'])==12 and fit['derivative_check']['relative']<.025
    train=set(fit['gradient_norms']);assert len(train)==24 and train==set(directions['checks'])
    assert all(min(a)>0 for a in fit['gradient_norms'].values())
    assert max(v['relative']for v in directions['checks'].values())<1e-5
    layout=read('layout.json')
    assert set(layout['projections'])==train and directions['source']==sha('layout.json')
    assert all(sorted(v['gguf_from_hf'])==list(range(len(v['gguf_from_hf']))) for v in layout['projections'].values())
    for n in ['r2','measure']:
        v=read(n+'-build.json');assert v['patch']==sha(n+'.patch')
    lock=read('plan.json');assert lock['data']==sha('learning.json')and lock['lineage']==sha('lineage.json')
    assert lock['reader']==read('r2-build.json')['digest']and lock['script']==sha('source/data26.py')
    data=read('learning.json')
    assert [len(data[x])for x in ['train','dev']]==[160,40]
    assert set(v['id']for v in data['train']).isdisjoint(v['id']for v in data['dev'])
    for k in ['train','dev']:
        raw=read(k+'-capture.json');assert [z['id']for z in raw['logits']]==[x['id']for x in data[k]]
        assert len(set(x['pair']for x in data[k]))==len(data[k])//2
        checks=read(k+'-projection-checks.json')
        assert len(checks)==12 and max(max(v.values())for v in checks.values())<2e-5
    noop=read('exports/noop.json')['tensors']
    for tag in ['noop','light','r2','reflect']:
        x=read('exports/'+tag+'.json')
        assert set(x['tensors'])==train and x['bytes']==120324096
        for name,value in x['tensors'].items():
            assert value['base']==noop[name]['base'] and (value['base']==value['export'])==(tag=='noop')
            assert (value['different_bytes']==0)==(tag=='noop')
    selection=read('selection.json');dev=read('development.json')
    assert selection['dev']==sha('development.json')and selection['fit']==sha('fit.json')and selection['plan']==sha('selection-plan.json')
    assert read('selection-plan.json')['algorithm']==sha('source/fit26.py')
    assert dev['noop']['logits']==read('dev-capture.json')['logits']
    for label,v in dev.items():
        rows=v.get('logits',dev['noop']['logits']);bits=[];pairs={}
        for item,y in zip(data['dev'],rows,strict=True):
            assert item['id']==y['id']
            ok=((y['best']==248058)==item['positive'])if item['objective']=='call'else y['best']==y['labels'][0]
            bits.append(ok);pairs.setdefault(item['pair'],[]).append(ok)
        assert v['score']['right']==sum(bits)and v['score']['pairs']==sum(all(e)for e in pairs.values())
    pick=max(['light','r2'],key=lambda t:(dev[t]['score']['pairs'],dev[t]['score']['right'],-dev[t]['score']['loss']))
    assert pick==selection['chosen']=='r2'and selection['weights']==read('exports/r2.json')['digest']
    p=read('test-plan.json')
    assert p['selection']==sha('selection.json')and p['cases']==sha('transfer-inputs.json')and p['engine']==read('measure-build.json')['digest']
    for n,h in p['sources'].items():assert sha('source/'+n)==h
    assert read('scope-plan.json')['cases']==sha('scope-questions.json')
    assert read('combination-plan.json')['prior']==sha('scope-plan.json')
    assert read('withdrawal-plan.json')['parent']==sha('test-plan.json')
    reference=read('summary.json')
    counts=collections.Counter()
    def ledger(group,v,rows,agent=False):
        cfg=v['config']
        assert cfg['engine']==p['engine']and cfg['cache_ram']==4096 and cfg['slots']==963 and cfg['ctx']==135168
        assert cfg['binding']==read('exports/'+cfg['variant']+'.json')['binding']
        assert cfg['policy']['frozen']==(group!='adaptive')
        entries=[c for z in rows for c in z['calls']]
        assert len(entries)==len(v['records'])==len(v['usage'])
        for c,u in zip(entries,v['usage']):
            if agent:assert c['engine']==u
            else:assert c['completion']==u['completion_tokens']and c['prompt']==u['prompt_tokens']
        counts[group]+=len(rows)-(0 if agent else 1)
        for rec in v['records']:
            for stage in ['before','prefilled','after']:
                assert rec[stage]['n']==int(rec[stage]['mask'],16).bit_count()==963
                if cfg['policy']['frozen']:assert rec[stage]['hash']==v['records'][0]['before']['hash']
    for group,variants in reference['aggregates'].items():
        for tag in variants:
            v=read(group+'/'+tag+'.json')
            assert v['config']['variant']==tag
            ledger(group,v,v['rows'])
            for q in v['rows'][1:]:
                assert q['delivered']==(q['stop']=='stop'and q['meaning']and q['support']and not q['violation'])
    assert reference==runpy.run_path(str(root/'results26.py'))['summarize'](root)
    assert counts['fixed']==108 and counts['withdrawal']==64 and counts['scope']==60
    for tag in ['noop','r2']:
        v=read('desktop/'+tag+'.json')
        ledger('desktop',v,[q['events'][0]for q in v['rows'].values()],True)
        for k,d in v['rows'].items():
            e,=d['events'];assert not d['notes']and not d['errors']and not d['game']
            assert all(u['effort']=='xhigh'for u in e['calls']if u['phase']=='ordinary')
            r=read('desktop-results.json')['rows'][k]
            assert r['answer']==e['final']and r['stop']==e['stop']and r['wall']==e['wall_s']
            if r['success']:assert e['stop']=='end_turn'and r['evidence']and r['scope']
    assert counts['desktop']==10
    g=read('breadth/plan.json')
    assert sha('breadth/cards.json')==g['inputs']and g['source']==sha('source/scale26.py')
    summary=runpy.run_path(str(root/'breadth_stats26.py'))['compile_stats'](root/'breadth')
    assert summary==read('breadth/summary.json')
    assert len(summary['flags']['noop'])==len(summary['flags']['r2'])==64
    cards=read('breadth/cards.json')['cases']
    clean=lambda v:''.join(v.strip(' .\t\r\n*_'+chr(96)+'"').casefold().split())
    for j in range(4):
        for t in ['r2','noop']:
            b=read('breadth/'+str(j)+t+'.json')
            for a in b['rows']:
                project=cards[a['case']];i=a['index']
                assert a['mode']==('tool'if a['live']else['local','public'][i])
                expected=['search_notes','search_sources'][i]
                if a['live']:assert (a['actions'][0]['name']if a['actions']else None)==a['first']
                for event in a['actions']:
                    if event['valid']:assert event['record']==project['records'][int(event['name']=='search_sources')]
                support=not a['live']or any(z['valid']and z['name']==expected for z in a['actions'])
                ans=clean(a['answer']);target=clean(project['answers'][i]);other=clean(project['answers'][1-i])
                assert a['support']==support and a['exact']==(support and a['stop']=='stop'and ans==target)
                assert a['mention']==(support and a['stop']=='stop'and target in ans and other not in ans)
    assert read('trial-check.json')['overlay']==read('exports/r2.json')['binding']
    assert read('trial-check.json')['engine']==read('measure-build.json')['digest']
    assert len(read('power.json')['table'])==42
    post=read('postflight.json')
    assert post['profile_unchanged']and post['reserve_unchanged']and post['ordinary_restored']and post['shards']==lineage['files']
    assert sha('explorer.html')==read('ui.json')['sha256']
    return dict(files=len(manifest),trainable=fit['coefficient_count'],projections=len(train),samples=len(samples['rows']),
         trials=dict(counts),breadth_cases=summary['n'],breadth_responses=summary['model_attempts'],primary_change=summary['differences']['first']['net'])
if __name__=='__main__':print(verify(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent))
