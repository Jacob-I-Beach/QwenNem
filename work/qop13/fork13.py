"""Diagnostic on a frozen conversation rather than independently generated intermediate replies."""
from paths13 import *
import gzip
ARMS=['compact','static4']
VARIANTS=['frozen-full','frozen-small','control-small','source-lines']
def plan():
    return freeze(OUT/'fork-design.json',dict(script=sha(H/'fork13.py'),binary=sha(H/'flex.exe'),original=sha(OUT/'long-design.json'),
       evidence='The two A branches reached different answers on the sum. Neither got the same conversation on that turn. Retain the original outcome. Start both replay processes with one primer and evaluate the failed conversation in full from a cold slot. Require identical request bytes and no prefix reuse.',
       variants=VARIANTS,order=ARMS,
       plan='Secondary controls replace the body with the 4K notebook while preserving either prior conversation or give just the three original signed lines with the arithmetic request. Compare both profiles on each identical byte sequence. No extra calculator hints. Match sum and site separately, disallow alternate sums on strict review. A direct prefill is a different computational path from a series of cached turns. This tests sensitivity and cannot by itself isolate precision or prove a quality rate.'))
def template(tag):
    d=read(OUT/'long.json')['conditions']
    msg=read(OUT/'messages.json')
    a=d['A-static4'if tag=='control-small'else'A-compact']['rows']
    size=131072 if tag=='frozen-full'else 4096
    text=gzip.decompress((H/'measured'/(str(size)+'.txt.gz')).read_bytes()).decode()
    v=msg['parts']['verify1'][0]
    rules=[dict(role='system',content=msg['system'])]
    if tag=='source-lines':
        corpus=gzip.decompress((H/'measured/131072.txt.gz').read_bytes()).decode()
        anchors=[x for x in corpus.splitlines()if x.startswith('Signed clearance for')and any(code in x for code in ['EMBER-714','TULIP-528','KITE-963'])]
        assert len(anchors)==3
        return rules+[dict(role='user',content='\n'.join(anchors)+'\n\n'+v)]
    return rules+[dict(role='user',content=text),dict(role='assistant',content=a[1]['answer']),dict(role='user',content=msg['parts']['warm'][0]),dict(role='assistant',content=a[2]['answer']),dict(role='user',content=v)]
def compare(job):
    import grade13 as g
    history=g.assess(job)
    original=read(OUT/'long.json')['conditions']['A-compact']['rows'][3]
    defaults=read(OUT/'messages.json')['defaults']
    out={}
    for key in VARIANTS:
        expected=digest(enc(dict(defaults,messages=template(key),max_tokens=64)))
        if key=='frozen-full':assert expected==original['payload']
        out[key]={}
        for k in ARMS:
            x,=[r for r in job['conditions'][k]['rows']if r['tag']==key]
            e,=[r for r in history if r['mode']==k and r['tag']==key]
            assert x['cache']==0 and x['payload']==expected
            if key=='frozen-full':assert x['prompt_tokens']==original['prompt_tokens']
            s=x['answer'].lower().replace(',','')
            out[key][k]=dict(text=x['answer'],sum_ok=bool(re.search(r'\b2205\b',s)),site_ok='hawthorn pier'in s,first=x['first_text'],tokens=x['prompt_tokens'],outcome=e['outcome'],payload=expected)
    return out
def run():
    import test13 as t, revised13 as rev,grade13 as g
    assert plan()==sha(OUT/'fork-design.json')
    rev.attach()
    prompts={tag:template(tag) for tag in VARIANTS}
    assert digest(enc(t.b.reply(prompts['frozen-full'],64)))==read(OUT/'long.json')['conditions']['A-compact']['rows'][3]['payload']
    with t.stock.reserve('fork')as root:
        for k in ARMS:
            d=root/k
            with t.serve(d,k)as z:
                t.primer(z)
                for tag,messages in prompts.items():
                    t.send(z,tag,messages,64,True)
            save(d/'phases.json',t.phases(d))
    data=g.receipt('fork')
    save(OUT/'fork.json',data)
    results=compare(data)
    save(OUT/'fork-results.json',results)
    print('Frozen history',[(k,[i['sum_ok']and i['site_ok']for i in v.values()])for k,v in results.items()])
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
