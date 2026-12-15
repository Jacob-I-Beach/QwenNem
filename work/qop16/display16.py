"""Self-contained, offline viewer. Use only visible, synthetic model responses."""
from paths16 import *
def data():
    sets=read(OUT/'transfer-inputs.json')
    repeat=read(OUT/'repeat-results.json')
    repeat['table']={tag:dict(transfer=t) for tag,t in repeat['table'].items()}
    repeat['change']={tag:dict(transfer=t)for tag,t in repeat['change'].items()}
    runs={k:read(OUT/(k+'-results.json'))for k in ('answers','fixed')};runs['repeat']=repeat
    texts={kind:{mode:{r['id']:dict(text=r['text'],stop=r['stop']) for r in read(OUT/(kind+'-'+mode+'.json'))['rows'][1:]}for mode in table['table']}for kind,table in runs.items()}
    return dict(notes=read(OUT/'notes.json'),tasks=sets,replies=texts,runs=runs,dev=read(OUT/'validation.json'),fits=read(OUT/'fits.json'),
         fresh=read(OUT/'counter-results.json'),probes=read(OUT/'representation.json'),cause=read(OUT/'ablation-results.json')['scores'])
def render():
    d=data()
    for p in d['probes'].values():
        for v in p.values():
            for s in v.values():s.pop('rows',None)
    return (H/'board16.html').read_text(encoding='utf8').replace('@@DATA@@',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')).encode()
def check():
    from playwright.sync_api import sync_playwright
    pages=data()
    external=[];err=[];n=0
    with sync_playwright()as p:
        c=p.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            t=c.new_page()
            t.set_default_timeout(3800)
            t.on('pageerror',lambda er:err.append(str(er)))
            t.on('request',lambda req:external.append(req.url)if not req.url.startswith('file:')else None)
            def clean():
                assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert all(w not in t.locator('body').inner_text()for w in ('NaN','undefined'))
            for w,h in [(1440,940),(390,844)]:
                t.set_viewport_size(dict(width=w,height=h))
                t.goto((OUT/'explorer.html').as_uri())
                for mode in ('answers','fixed','repeat'):
                    t.select_option('#run',mode);clean()
                    assert t.locator('tbody tr').count()==len(pages['runs'][mode]['table'])
                t.locator('[data-view=training]').click();clean()
                t.locator('[data-view=probe]').click()
                for task in ['quantity','decision']:
                    for part in ['first','fresh']:
                        t.select_option('#type',task);t.select_option('#pair',part)
                        assert t.locator('tbody tr').count()==10;clean()
                t.locator('[data-view=causal]').click();clean()
                assert t.locator('tbody tr').count()==10
                t.locator('[data-view=answers]').click()
                for mode,run in pages['runs'].items():
                    t.select_option('#run',mode)
                    for cohort in (['transfer'] if mode=='repeat'else ['transfer','format','retention']):
                        t.select_option('#cohort',cohort)
                        results=t.evaluate("""() => {const d=document.getElementById('item');return [...d.options].map((v,i)=>{d.selectedIndex=i;d.onchange();if(document.documentElement.scrollWidth>innerWidth) throw Error('overflow');return [...document.querySelectorAll('.response')].map(v=>v.textContent);});}""")
                        chosen=[x for x in pages['tasks']if x['split']==cohort]
                        for x,row in zip(chosen,results,strict=True):
                            assert row==[pages['replies'][mode][key][x['id']]['text']or'No text'for key in ('stock','noop','learned','direction') if key in run['table']]
                            n+=len(row)
                        t.locator('#next').click();assert t.locator('#item').input_value()=='0'
        finally:c.close()
    assert not err and not external and n==1856
    save(OUT/'ui.json',dict(sha=sha(OUT/'explorer.html'),widths=[1440,390],checked=n,external=external,errors=err))
    print('Verified',n,'response displays')
if __name__=='__main__':
    (OUT/'explorer.html').write_bytes(render())
    check()
