from base import *
from playwright.sync_api import sync_playwright
import items,held
with sync_playwright()as p:
    b=p.chromium.launch(headless=True,channel='msedge',args=['--disable-gpu','--disable-background-networking'])
    try:
        page=b.new_page();page.set_default_timeout(3500)
        errors=[];external=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda q:external.append(q.url)if not q.url.startswith('file:') else None)
        page.goto((OUT/'explorer.html').as_uri())
        for w,h in [(1440,900),(390,844)]:
            page.set_viewport_size(dict(width=w,height=h))
            for mode,bank,groups,arms,folder in [('primary',items.JOBS,items.GROUPS,'APE','review.json'),('reader',held.JOBS,held.PAIRS,'AF','fresh-review.json')]:
                page.click('[data-mode="'+mode+'"]')
                rows=read(OUT/folder)['rows']
                for category in ('success','disciplined','reviewed'):
                    page.select_option('#metric',category)
                    for col,a in enumerate(arms):
                        n=sum(v[category]for v in rows if v['arm']==a)
                        assert page.locator('#matrix .group').nth(col).locator('.good').count()==n
                        assert page.locator('#scores .num').nth(col).text_content()==f'{n} / {len(bank)}'
                for k,t in bank.items():
                    page.select_option('#choose',k)
                    assert page.locator('#request').text_content()==t['prompt']
                    assert page.locator('#results .panel').count()==len(arms)
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,mode,k)
                for a,z in groups[:2]:
                    page.select_option('#choose',a)
                    page.click('#partner')
                    assert page.locator('#choose').input_value()==z
                page.locator('.cells button').first.click()
                assert page.locator('#choose').input_value()==list(bank)[0]
        assert not external and not errors,(external,errors)
        print('Both study tabs, 28 projects, 3 grades, paired navigation and widths 390/1440 verified offline.')
    finally:b.close()
