"""Independent standard-library receipt checks for the extracted lab archive. Never loads a model."""
from paths16 import *
import outcomes16 as o,analysis16 as a,audit16 as audit,curriculum16 as c,random,math
def rel(v):
    by=dict(zip(v['ids'],v['scores']))
    return by[v['labels'][0]]-by[v['labels'][1]]
def verify_binding(folder):
    path=folder/'binding.json';v=read(path)
    assert v['format']=='same-layout-gguf-v1'and v['source']=='expert.q8'
    blob=(folder/v['source']).read_bytes();offset=0
    m=read(folder/'measurements.json')
    assert m['digest']==digest(blob)and m['manifest']==sha(path)
    for name,meta in v['tensors'].items():
        i=name.split('.')[1]
        assert name=='blk.'+i+'.ffn_down_shexp.weight'and meta['dims']==[512,2048] and meta['ty']==8
        assert meta['span']==1114112 and meta['offset']==offset
        segment=blob[offset:offset+meta['span']];offset+=len(segment)
        assert digest(segment)==m['tensors'][i]['export_sha']
        if folder.name=='noop':assert m['tensors'][i]['base_sha']==digest(segment)
    assert len(blob)==offset
def query(item):
    return dict(model='qwen4-local',messages=item['messages'],temperature=0,seed=84751,max_tokens=64,stream=False,
        reasoning_effort='none',chat_template_kwargs={'enable_thinking':False})
def inspect_responses(prefix,seq,models):
    picked=read(OUT/'pick.json');bank=read(OUT/'transfer-inputs.json');runtime=read(OUT/'reader-build.json')
    primer=dict(id='warmup',messages=[dict(role='user',content='Write the word Ready once and nothing else.')])
    for tag in models:
        res=read(OUT/(prefix+'-'+tag+'.json'))
        assert len(res['rows'])==len(seq)+1
        config=res['config']
        assert config['threads']==8 and config['ctx']==135168 and config['kv']=='q8'and config['chunk']==2048 and config['mtp']==1
        assert config['fixed']==(prefix=='fixed')
        if prefix=='fixed':assert config['slots']==512
        assert config['engine']==(read(O/'Qwen4-tool-discovery/identity.json')['settings']['runtime'] if tag=='stock'else runtime['digest'])
        candidate=picked['model']if tag=='learned'else tag
        assert res['overlay']==(None if tag=='stock'else sha(OUT/'candidates'/candidate/'binding.json'))
        for exp,r,l in zip([primer]+[bank[i]for i in seq],res['rows'],res['ledger'],strict=True):
            assert r['input_sha']==digest(enc(query(exp)))and exp['id']==r['id']
            assert digest(r['text'].encode())==r['reply_sha']
            assert (r['prompt'],r['out'],0)==(l['prompt_tokens'],l['completion_tokens'],l['cached_tokens'])
            assert abs(r['read_s']*1000-l['prefill_ms'])<.001 and abs(r['write_s']*1000-l['decode_ms'])<.001
            assert r['wall_s']>0 and r['out']>0
def repeats():
    items=read(OUT/'transfer-inputs.json')[:64];table={};mat={};ref={t['id']:t for t in items}
    for k in read(OUT/'repeat-plan.json')['engines']:
        rr=read(OUT/('repeat-'+k+'.json'))['rows'][1:]
        data=[o.answer(r,ref[r['id']])for r in rr];mat[k]={r['id']:r for r in data}
        table[k]=o.group(items,data)
    return dict(table=table,matrix=mat,change={k:o.compare(mat['noop'],mat[k],items)for k in ['learned','direction']},interval=o.bootstrap(mat,items))
def verify_core():
    assert __debug__
    if (ROOT/'hashes.json').is_file():
        record=read(ROOT/'hashes.json')
        for n,x in record.items():
            p=(ROOT/n).resolve();assert p.is_relative_to(ROOT.resolve())and sha(p)==x,n
        print('Verified',len(record),'file digests')
    plan=read(OUT/'plan.json');scores=read(OUT/'validation.json');picked=read(OUT/'pick.json')
    allrows=read(OUT/'learning.json')+read(OUT/'transfer-inputs.json')
    for key,x in plan['splits'].items():
        arows=[r for r in allrows if r['split']==key]
        assert digest(enc(arows))==x['sha'] and len(arows)==x['n']
        if key in c.MATH:assert c.make(key)==arows
    assert c.check({k:c.make(k)for k in c.MATH})==plan['pairs']
    for f,x in plan['source'].items():assert sha(H/f)==x,f
    assert plan['runtime']==read(OUT/'reader-build.json')['digest']
    assert plan['patch']==sha(OUT/'reader.patch')
    for f,x in read(OUT/'fits-plan.json')['files'].items():assert sha(H/f)==x
    assert sha(H/'selection16.py')==read(OUT/'validation-plan.json')['source']
    assert sha(H/'test16.py')==read(OUT/'test-plan.json')['driver']
    assert sha(H/'fixed16.py')==read(OUT/'fixed-plan.json')['script']
    assert sha(H/'repeat16.py')==read(OUT/'repeat-plan.json')['driver']
    assert picked['scores']==sha(OUT/'validation.json')
    assert picked['model']==min((k for k in scores if k!='noop'),key=lambda k:(-scores[k]['dev']['pairs'],-scores[k]['dev']['top'],scores[k]['dev']['loss']))
    assert all(abs(r['ratio']-1)<.005 for r in picked['control'].values())
    for k in [*scores,'direction']:verify_binding(OUT/'candidates'/k)
    packs=read(OUT/'measures.json')
    assert packs['pilots']['instrumented']['logits']==packs['pilots']['disabled']['logits']
    base=packs['learning']['base']['logits'];assert len(base)==112
    unchanged=base[:80:5]+base[80:]
    assert unchanged==packs['development']['noop']['logits']
    for k,v in packs['development'].items():
        y=v['logits'][16:];s=scores[k]['dev']
        assert sum(rel(q)>0 for q in y)==s['ranked']
        assert sum(q['best']==q['labels'][0]for q in y)==s['top']
        assert sum(rel(x)>0 and rel(z)>0 for x,z in zip(y[::2],y[1::2]))==s['pairs']
        assert abs(sum(math.log1p(math.exp(-rel(q)))for q in y)/len(y)-s['loss'])<1e-8
    assert a.token_results()==read(OUT/'token-results.json')
    for prefix in ('answers','fixed'):
        inspect_responses(prefix,read(OUT/'test-plan.json')['order'],o.MODES)
        assert a.view(prefix)==read(OUT/(prefix+'-results.json'))
    assert audit.check_saved()==read(OUT/'review.json')
    repeat=read(OUT/'repeat-plan.json')
    inspect_responses('repeat',repeat['order'],repeat['engines'])
    assert repeats()==read(OUT/'repeat-results.json')
    follow=read(OUT/'counter-results.json')
    probes=read(OUT/'counter-inputs.json')
    assert digest(enc(probes))==read(OUT/'counter-plan.json')['items_sha']
    logits=packs['binding']['noop']['logits']
    for j in range(0,len(logits),2):
        assert logits[j]['tokens']==logits[j+1]['tokens']
        assert probes[j]['labels']==probes[j+1]['labels'][::-1]
    for kind,z in follow.items():
        vals=z['probes'][z['primary']]
        assert sum(r['score']>1e-9 for r in vals['rows'])==vals['positive']
        assert len(vals['rows'])==16
    print('Checked no-op, dose control, selection, probes and 928 complete-generation attempts plus 11 primers.')
if __name__=='__main__':verify_core()
