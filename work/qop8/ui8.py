from viewer8 import *
from playwright.sync_api import sync_playwright
allrows={**read(OUT/'primary-grades.json'),**read(OUT/'transfer-grades.json')}
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
    try:
        page=b.new_page();page.set_default_timeout(4200)
        errors=[];net=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda q:net.append(q.url)if not q.url.startswith('file:')else None)
        page.goto((OUT/'explorer.html').as_uri())
        for w,h in [(1400,960),(390,870)]:
            page.set_viewport_size(dict(width=w,height=h))
            for label,group in GROUPS.items():
                page.click('[data-key="'+label+'"]')
                for key in ('success','answer','evidence'):
                    page.select_option('#score',key)
                    for i,a in enumerate(group['arms']):
                        count=sum(allrows[x+a][key]for x in group['ids'])
                        assert page.locator('#summary .card').nth(i).locator('button.ok').count()==count
                for x in group['ids']:
                    page.select_option('#chosen',x)
                    assert page.locator('#compare .card').count()==len(group['arms'])
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(label,x,w)
                page.locator('#summary .track button').first.click()
                assert page.locator('#chosen').input_value()==group['ids'][0]
        assert not errors and not net,(errors,net)
        print('21 task views and 3 scoring rules passed, network-free at laptop and mobile widths.')
    finally:b.close()
