"""Standalone results and browser regression tests, no images or remote services."""
from paths17 import *
import compare17 as comp,stability17 as s,mixed17,io,csv
def payload():
    st=read(OUT/'stability-results.json');warm=read(OUT/'warm-results.json')
    main=read(OUT/'effects.json');base=read(OUT/'readouts.json')['scores']
    keys={}
    for k in st['boots']:
        text=('Fixed'if k[0]=='F'else'Adaptive')+(' · draft'if k[1]=='1'else' · no draft')
        keys[k]=k+'  '+text+' · '+{'N':'numbers','T':'story','R':'numbers repeat'}[k[2]]
    for k in ['WNN','WNT','WTN','WTT']:
        keys[k]=k+'  '+('Numerical'if k[1]=='N'else'Narrative')+' set · '+('numbers'if k[2]=='N'else'story')
    def reply(r,v):return dict(wall=r['wall'],out=r['out'],text=r['text'],stop=r['stop'],ok=v)
    tasks=read(OUT/'stability-plan.json')['cases'];replies={key:[reply(r,comp.grade(r,t)) for r,t in zip(read(OUT/(key+'.json'))['rows'][3:],tasks,strict=True)]for key in keys}
    mixed=read(OUT/'mixed-results.json')
    answers={k:{v['id']:reply(v,mixed['scores'][k][v['id']]['ok'])for v in read(OUT/('mix-'+k+'.json'))['rows'][1:]}for k in mixed17.ARMS}
    return dict(notes=read(OUT/'notes.json'),depth=[8,16,20,22,23,24,25,26,28,32,36,39],main=main,probes=base,fine=read(OUT/'fine-results.json'),labels=read(OUT/'label-results.json'),marker=read(OUT/'propagation.json')['scores'],stability=st,warm=warm,items=tasks,names=keys,replies=replies,mixed=dict(metrics=mixed,items=mixed17.bank(),answers=answers))
def csv_contents():
    buf=io.StringIO(newline='');w=csv.writer(buf)
    w.writerow(['group','process','id','input_tokens','generated_tokens','seconds','stop','delivery','reply_sha256','boot_set','before_set','prefilled_set','end_set','drafts','accepted'])
    for key in s.SCHEDULE+['WNN','WNT','WTN','WTT']+mixed17.ARMS:
        mix=len(key)==2
        obj=read(OUT/(('mix-'if mix else '')+key+'.json'));rr=obj['rows'];items=mixed17.items(key)if mix else s.cases17.stability()
        for r,t in zip(rr[1 if mix else 3:],items,strict=True):
            w.writerow(['mixed'if mix else 'warm'if key.startswith('W')else 'initial',key,t['id'],r['n'],r['out'],round(r['wall'],7),r['stop'],int((mixed17.score(t,r)if mix else comp.grade(r,t))),r['reply'],rr[0]['before']['slot_hash'],*[r[k]['slot_hash']for k in ('before','ready','end')],*r['drafts']])
    return buf.getvalue().encode('utf-8-sig')
def render():
    return (H/'board17.html').read_text(encoding='utf8').replace('@@DATA@@',json.dumps(payload(),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')).encode()
def check():
    from playwright.sync_api import sync_playwright
    url=OUT/'explorer.html'
    errors=[];external=[];counter=0
    data=payload()
    with sync_playwright()as pw:
        client=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            v=client.new_page();v.set_default_timeout(3800)
            v.on('pageerror',lambda e:errors.append(str(e)));v.on('request',lambda e:external.append(e.url)if not e.url.startswith('file:')else None)
            def ok():
                assert v.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert not any(w in v.locator('body').inner_text() for w in ['NaN','undefined'])
            for width,height in [(1460,940),(390,856)]:
                v.set_viewport_size(dict(width=width,height=height));v.goto(url.as_uri());ok()
                for key in ('layer','zoom','labels','history','cache','answers','mixed'):
                    v.locator('[data-view="'+key+'"]').click();ok()
                    if key in ('layer','zoom'):
                        for kind in ('quantity','decision'):
                            v.select_option('#kind',kind);ok()
                            if key=='layer':
                                for s in ['prior','new','format','lag']:
                                    v.select_option('#set',s);ok()
                                    assert v.locator('.bar').count()==12
                    if key=='answers':
                        for mode,records in data['replies'].items():
                            v.select_option('#a',mode)
                            replies=v.evaluate("""() => Array.from({length:24},(_,i)=>{let x=document.getElementById('item');x.selectedIndex=i;x.onchange();if(document.documentElement.scrollWidth>innerWidth)throw Error(i);return document.querySelector('.response').textContent})""")
                            assert replies==[z['text']or'No text' for z in records];counter+=len(replies)
                        v.locator('#next').click();assert v.locator('#item').input_value()=='0'
                    if key=='mixed':
                        for style in 'fant':
                            v.select_option('#style',style)
                            r=v.evaluate("""() => Array.from({length:16},(_,i)=>{const q=document.getElementById('quest');q.selectedIndex=i;q.onchange();if(document.documentElement.scrollWidth>innerWidth)throw Error(i);return [...document.querySelectorAll('.response')].map(e=>e.textContent)})""")
                            for item,pair in zip(data['mixed']['items'],r,strict=True):
                                assert pair==[data['mixed']['answers'][style+k][item['id']]['text']or'No text'for k in 'px'];counter+=2
        finally:client.close()
    assert not errors and not external and counter==1024,(errors,external,counter)
    save(OUT/'dashboard-check.json',dict(sha256=sha(url),widths=[1460,390],reply_displays=counter,external_requests=external,errors=errors))
    print('Dashboard checked',counter,'response displays')
if __name__=='__main__':
    (OUT/'explorer.html').write_bytes(render())
    (OUT/'comparison.csv').write_bytes(csv_contents())
    check()
