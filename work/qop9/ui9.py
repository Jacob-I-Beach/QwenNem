from base9 import *
from playwright.sync_api import sync_playwright
doc=read(OUT/'protocol.json');stats=read(OUT/'results.json');rows=read(OUT/'grades.json')
with sync_playwright()as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
    try:
        page=browser.new_page();page.set_default_timeout(3800)
        errors=[];net=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda q:net.append(q.url)if not q.url.startswith('file:')else None)
        page.goto((OUT/'explorer.html').as_uri())
        for w,h in [(1440,920),(390,870)]:
            page.set_viewport_size(dict(width=w,height=h))
            for tag in ('active','same','all'):
                page.click('[data-k="'+tag+'"]')
                ids=[k for k in doc['jobs']if tag=='all'or (tag=='active' and rows[k+'S']['attempts'])or (tag=='same'and k in stats['matched_ids'])]
                assert page.locator('#list button').count()==len(ids)
                for i,a in enumerate('CS'):
                    count=sum(rows[k+a]['passed']for k in ids)
                    assert page.locator('#metrics .card').nth(i).locator('b').first.inner_text()==f'{count} / {len(ids)}'
            for k in ids:
                page.click('[data-id="'+k+'"]')
                assert page.locator('#detail h2').inner_text()==doc['jobs'][k]['title']
                assert page.locator('.answer').count()==2
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,k)
        assert not errors and not net,(errors,net)
        print('Dashboard passed all 12 comparisons and 3 filters at both widths with zero network requests.')
    finally:browser.close()
