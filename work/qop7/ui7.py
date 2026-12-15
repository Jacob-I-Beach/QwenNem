from paths7 import *
from render7 import GROUPS
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
    try:
        p=b.new_page();p.set_default_timeout(4000)
        errors=[];net=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda q:net.append(q.url)if not q.url.startswith('file:')else None)
        p.goto((OUT/'explorer.html').as_uri())
        g=read(OUT/'grades.json')
        for w,h in ((1440,900),(390,844)):
            p.set_viewport_size(dict(width=w,height=h))
            for k,t in GROUPS.items():
                p.click('[data-tab="'+k+'"]')
                for metric in ('requested_end','success'):
                    p.click('[data-m="'+metric+'"]')
                    expected=[f"{sum(g[i+a][metric] for i in t['ids'])} / {len(t['ids'])}"for a in t['arms']]
                    assert p.locator('#summary .num').all_text_contents()==expected
                    for i in t['ids']:
                        p.select_option('#case',i)
                        assert p.locator('#detail .pass').count()==sum(g[i+a][metric]for a in t['arms'])
                        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,k,i)
        assert not errors and not net,(errors,net)
        print('5 groups, 17 scenarios, both scoring views, narrow and wide screens. No page errors or network calls.')
    finally:b.close()
