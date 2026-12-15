from cases import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
    try:
        p=b.new_page();p.set_default_timeout(5000)
        issues=[];p.on('pageerror',lambda e:issues.append(str(e)))
        p.goto((DEST.parent/'explorer.html').as_uri())
        for w,h in [(1440,960),(390,844)]:
            p.set_viewport_size(dict(width=w,height=h))
            assert p.locator('#scores .score').count()==6
            assert p.locator('#layers button').count()==40
            for mode,value in [('strict','8 / 20'),('flex','13 / 20'),('time','44.4 s'),('tps','29.4 tok/s')]:
                p.select_option('#metric',mode)
                assert value in p.locator('#scores .score').nth(1).inner_text()
            for flag,criterion in [(0,'79.4%'),(1,'79.0%')]:
                p.select_option('#draft',str(flag));assert criterion in p.inner_text('#summary')
                for i in (0,39,22):
                    p.locator('#layers button').nth(i).click()
                    assert ('Layer '+str(i)+' ') in p.inner_text('#layer')
                p.select_option('#k','8');assert '100.0%' in p.inner_text('#factor')
                p.select_option('#k','16');assert '59.' in p.inner_text('#factor')
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not issues
        print('Observer explorer verified. Both viewport sizes, all six series, 40 layers and both draft modes.')
    finally:b.close()
