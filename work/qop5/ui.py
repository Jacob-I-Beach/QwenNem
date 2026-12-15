from common import *
from playwright.sync_api import sync_playwright
from projects import JOBS
with sync_playwright()as w:
    browser=w.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
    try:
        page=browser.new_page();issues=[];network=[]
        page.on('pageerror',lambda e:issues.append(str(e)))
        page.on('request',lambda q:network.append(q.url)if not q.url.startswith('file:')else None)
        page.set_default_timeout(4000)
        page.goto((OUT/'explorer.html').as_uri())
        summary=read(OUT/'results.json')['tables']['all']
        for width,height in [(1360,900),(390,844)]:
            page.set_viewport_size(dict(width=width,height=height))
            for rubric,view in [('success',summary),('reviewed',read(OUT/'review.json')['after_rejecting_guesses'])]:
                page.select_option('#rubric',rubric)
                for secs in [15,30,60,90]:
                    page.locator(f'#limits button[data-n="{secs}"]').click()
                    for i,a in enumerate('ASM'):
                        assert page.locator('#matrix .strip').nth(i).locator('.pass').count()==view[a]['decisions_by_deadline'][str(secs)]
            for k,t in JOBS.items():
                page.select_option('#current',k)
                assert page.locator('#prompt').text_content()==t['prompt']
                assert page.locator('#panel .panel').count()==3
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),k
            page.locator('.square').first.click()
            assert page.locator('#current').input_value()=='01'
            for k in range(21,31):
                page.select_option('#transfer',str(k))
                assert page.locator('#pair .panel').count()==2
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),k
        assert not issues and not network,(issues,network)
        print('All 28 project views, three primary columns, four deadlines and the paired replies passed at desktop and phone widths. No external requests.')
    finally:browser.close()
