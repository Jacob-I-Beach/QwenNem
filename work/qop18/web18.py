"""Generate the standalone study viewer and test both layouts without remote resources."""
from paths18 import *
import jobs18,projects18
def create():
    d=read(OUT/'desktop-results.json')
    d.update(titles=read(OUT/'desktop-plan.json')['titles'],jobs=projects18.cases(),rubrics=projects18.rubrics())
    work=read(OUT/'work-results.json')
    examples={k:{name:v[name]for name in ('short','wide','thinking','desktop')}for k,v in read(OUT/'triage.json').items()}
    o=dict(agent=d,work=work,examples=examples,parking=read(OUT/'parking-results.json'),tasks=jobs18.items(),map=read(OUT/'map.json'),high=read(OUT/'layers.json')['high'],
         scale=read(OUT/'scale-results.json'),depth=read(OUT/'grouping-depth.json'))
    return (H/'view18.html').read_text(encoding='utf8').replace('@@DATA@@',enc(o).decode().replace('<',r'\u003c')).encode()
def verify():
    from playwright.sync_api import sync_playwright
    p=OUT/'explorer.html';errors=[];external=[];n=0;rows=0
    with sync_playwright()as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            v=browser.new_page();v.set_default_timeout(5000)
            v.on('pageerror',lambda err:errors.append(str(err)))
            v.on('request',lambda req:external.append(req.url)if not req.url.startswith('file:')else None)
            def check():
                assert v.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert not any(k in v.locator('body').inner_text()for k in ['NaN','undefined'])
            for w,h in [(1440,900),(390,844)]:
                v.set_viewport_size(dict(width=w,height=h));v.goto(p.as_uri())
                for tag in ('projects','diagnosis','policy','reply','map','rounding'):
                    v.locator('[data-key="'+tag+'"]').click();check()
                    if tag=='projects':
                        for k in projects18.cases():
                            v.select_option('#project',k);check()
                            assert v.locator('#projectDetail .card').count()>=2
                    if tag=='diagnosis':
                        for k in ['rate','lighting','meter']:
                            v.select_option('#case',k);check()
                            assert v.locator('#examples .card').count()==4
                    if tag=='reply':
                        for q in jobs18.items():
                            v.select_option('#task',q['id']);check()
                            assert v.locator('.twocol pre').count()==2
                        n+=v.evaluate("""() => {let n=0; const q=document.getElementById('task'),a=document.getElementById('left'),b=document.getElementById('right'),dir=document.getElementById('direction'),d=JSON.parse(document.getElementById('data').textContent);
                            for(const [id,ds]of Object.entries(d.work.cases)) for (const [t,rr]of Object.entries(ds)){
                              q.value=t;a.value=b.value=id;dir.value='01';q.dispatchEvent(new Event('change'));
                              const box=Array.from(document.querySelectorAll('.twocol pre'));
                              if(box.some((x,j)=>x.textContent!==rr[j].text)) throw Error('Mismatch '+id+' '+t);
                              n+=box.length;
                            }return n;}""")
                        for val in ['01','10','00','11']:v.select_option('#direction',val);check()
                    if tag=='map':
                        for r in ['1','8']:
                            v.select_option('#rank',r)
                            for m in ['absolute','rms','flip','route_flips']:
                                v.select_option('#metric',m)
                                assert v.locator('[data-block]').count()==40
                                v.locator('[data-block="12"]').click()
                                assert 'Block 12 'in v.locator('#read').inner_text()
                                rows+=40;check()
        finally:browser.close()
    assert n==480 and rows==640 and not errors and not external,(errors,external)
    save(OUT/'ui-test.json',dict(layouts=['1440x900','390x844'],answers_per_layout=n//2,bars_per_layout=rows//2,errors=errors,network=external,html=sha(p)))
if __name__=='__main__':
    (OUT/'explorer.html').write_bytes(create())
    verify();print('Page verified')
