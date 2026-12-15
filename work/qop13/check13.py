"""Pure offline inference and measurement audit, including reconstruction from synthetic inputs."""
from paths13 import *
import gzip,math,statistics,csv
import grade13 as g,results13 as scores
def validate_inputs(group,job):
    data=read(OUT/'messages.json')
    task=data['parts']
    if group=='carry':
        from carry13 import extension,HISTORY,TOTAL
        more=read(OUT/'carry-input.json')
        assert extension(more['count'])==more['text'] and HISTORY==more['history']and TOTAL==more['total']
        task.update({'signed-update':[more['text'],60],'old-and-site':[HISTORY,50],'amended-sum':[TOTAL,64]})
    base={k:gzip.decompress((H/'measured'/(k+'.txt.gz')).read_bytes()).decode() for k in data['baseline']}
    assert {k:digest(v.encode())for k,v in base.items()}==data['baseline']
    if group=='long':
        from archives13 import render,entries
        q=read(OUT/'archive-b.json')
        b=gzip.decompress((H/'archive-b.gz').read_bytes()).decode()
        assert b==render(entries(),q['rows'],q['pad'])and digest(b.encode())==q['sha']
        assert read(OUT/'long-design.json')['prior_archive']==data['baseline']['131072']
    if group=='threshold':
        memos=json.loads(gzip.decompress((H/'threshold-inputs.gz').read_bytes()))
        manifest=read(OUT/'threshold-inputs.json')
        assert digest(enc(memos))==manifest['digest']
        assert all(digest(m['text'].encode())==manifest['items'][k]['sha']and m['expected']==manifest['items'][k]['expected']for k,m in memos.items())
        for i in (1,2):
            x,y=[memos[f'memo{i}-{n}']['text']for n in (3071,3072)]
            assert x.replace('Index footer:','Index footer: ok')==y
    for name,arm in job['conditions'].items():
        assert not arm['config']['trace']and not arm['config']['synchronized']and arm['config']['mode']=='auto' and arm['config']['cache_ram']==0
        messages=[]
        for r,l in zip(arm['rows'],arm['ledger'],strict=True):
            tag=r['tag']
            if r['reset']:
                messages=[]if tag=='primer'else[dict(role='system',content=data['system'])]
            if group=='fork'and tag!='primer':
                from fork13 import template
                m=template(tag)
                messages=m[:-1]
                text,cap=m[-1]['content'],64
            elif tag.startswith('cold'):text,cap=base[tag[4:].split('-')[0]],data['context']
            elif tag.startswith('context'):text,cap=b,data['context']
            elif tag.startswith('memo'):text,cap=memos[tag]['text'],data['memo']
            else:text,cap=task['warm'if tag.startswith('warm')else tag]
            messages.append(dict(role='user',content=text))
            content=dict(data['defaults'],messages=messages,max_tokens=cap)
            assert digest(enc(content))==r['payload'],(name,tag)
            assert len(messages)==r['messages']
            messages.append(dict(role='assistant',content=r['answer']))
            assert 0<r['output_count']<=cap and 0<r['first_text']<=r['wall']
            assert math.isclose(r['decode_s']*r['output_rate'],r['output_count'],rel_tol=1e-5)
            assert math.isclose(r['input_rate']*r['prefill_s'],r['input_count'],rel_tol=1e-5)
            assert abs(l['prefill_ms']/1000-r['prefill_s'])<.001 and abs(l['decode_ms']/1000-r['decode_s'])<.001
            if not r['reset']:assert r['cache']>=last['prompt_tokens']-8
            last=r
    return len(g.assess(job))
def build_checks():
    initial=read(OUT/'screen-plan.json');rev=read(OUT/'screen-revision.json');long=read(OUT/'long-design.json')
    meta=read(OUT/'flex-build.json')
    assert meta['digest']==rev['binary']==long['engine']
    assert sha(OUT/'flex.patch')==meta['patch']==long['source']==rev['patch']
    assert rev['old']==sha(OUT/'phase.patch')==initial['patch']==read(OUT/'phase-build.json')['patch']
    assert rev['after']==sha(OUT/'screen-plan.json')and long['revision']==sha(OUT/'screen-revision.json')
    assert sha(H/'screen13.py')==initial['protocol'] and sha(H/'test13.py')==initial['server']
    assert all(sha(H/k)==v for k,v in long['scripts'].items())
    assert sha(H/'grade13.py')==rev['judge'] and sha(H/'revised13.py')==rev['runner']
    assert read(OUT/'original-build.json')['digest']==initial['rebuild']and read(OUT/'phase-build.json')['digest']==initial['candidate']
    for rs,patch in [('first-phase.rs','phase.patch'),('phase.rs','flex.patch')]:
        diff=(OUT/patch).read_text(encoding='utf8')
        assert '\n'.join('+'+line for line in(H/rs).read_text(encoding='utf8').splitlines())in diff
    return initial,rev,long
def engine(group,job):
    plan,rev,long=build_checks()
    for key,arm in job['conditions'].items():
        expected=plan['release']if key.endswith('release2')else plan['rebuild']if key.endswith('base2')else plan['candidate']if group in ('pilot','screen')else long['engine']
        assert arm['config']['engine']==expected
        if key.startswith('control-'):assert arm['config']['fixed']and arm['config']['slots']==512
        else:assert not arm['config']['fixed']
if __name__=='__main__':
    for group in sys.argv[1:]:
        j=read(OUT/(group+'.json'))
        engine(group,j)
        print(group,validate_inputs(group,j))
