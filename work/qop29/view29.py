"""Assemble a read-only local viewer. Requires Playwright only for layout and network checks."""
from base29 import *
def create(arms):
    scores=read(OUT/'results.json');labels=read(OUT/'criteria.json')['projects']
    d=read(OUT/'observations.json')
    payload=dict(results=scores,jobs=read(OUT/'projects.json'),labels=labels,arms=arms,attempts={k:dict(attempt=v['attempt'])for k,v in d.items()})
    q=scores['paired']['AC'];a,b,c=[scores['totals'][t]for t in 'ABC']
    lead='The integrated R4 setup '+('met'if scores['gate']['passes']else'missed')+' the practical improvement threshold. '
    lead+=f"Against the original it gained {len(q['won'])} projects and lost {len(q['lost'])}. Measured time was {abs(q['time_saved'])*100:.1f}% "+('lower.'if q['time_saved']>0 else'higher.')
    lead+=f" The weight change alone took full completions from {a['pass']} to {b['pass']}."
    payload['finding']=lead
    data=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    s=(H/'compare29.html').read_text('utf8');assert s.count('__PAYLOAD__')==1
    (OUT/'explorer.html').write_bytes(s.replace('__PAYLOAD__',data).encode())
def check(path,n):
    from playwright.sync_api import sync_playwright
    issues=[];net=[]
    with sync_playwright()as api:
        browser=api.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--disable-gpu'])
        try:
            p=browser.new_page();p.set_default_timeout(4500)
            p.on('pageerror',lambda e:issues.append(str(e)))
            p.on('request',lambda req:net.append(req.url)if not req.url.startswith('file:')else None)
            for width in (1440,390):
                p.set_viewport_size(dict(width=width,height=900));p.goto(path.resolve().as_uri())
                assert len(p.locator('#leaders article').all())==n
                assert p.locator('#sheet button').count()==32
                p.select_option('#ordering','saved');p.select_option('#topic','Code')
                assert p.locator('#sheet button').count()==4
                p.click('[data-key="17"]');p.locator('#work summary').first.click()
                assert p.locator('#work article').count()==n
                assert 'function'in p.locator('#request').inner_text()
                assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
                p.click('#back');p.select_option('#topic','');p.select_option('#metric','generated')
                for value in ('changed','losses','gains','miss','effect','all'):
                    p.select_option('#filter',value)
                    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
                p.select_option('#metric','pass')
                for k in ['31','27','03','24','28','25']:
                    p.click('[data-key="'+k+'"]')
                    p.locator('#docs').first.evaluate('e=>e.parentElement.open=true')
                    p.evaluate('document.querySelectorAll("#work details").forEach(x=>x.open=true)')
                    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        finally:browser.close()
    assert not net and not issues,(issues,net)
    return dict(sha256=sha(path),widths=[1440,390],projects=32,arms=n,requests=0,errors=0)
if __name__=='__main__':
    arms='ABCD'if read(OUT/'primary.json')['gate']['passes']else'ABC'
    create(arms);q=check(OUT/'explorer.html',len(arms));save(OUT/'ui.json',q);print(q)
