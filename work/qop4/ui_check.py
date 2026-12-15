from tasks import *
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
    try:
        page=browser.new_page()
        issues=[];net=[]
        page.on('pageerror',lambda e:issues.append(str(e)))
        page.on('request',lambda q:net.append(q.url)if not q.url.startswith('file:')else None)
        page.set_default_timeout(4000)
        page.goto((OUT/'explorer.html').as_uri())
        for w,h in [(1440,900),(390,844)]:
            page.set_viewport_size(dict(width=w,height=h))
            assert page.locator('#cases button').count()==16
            for sec in (15,30,60,90):
                page.click(f'#budgets button[data-tag="{sec}"]')
                cards=page.locator('.chart .score').all_text_contents()
                summary=read(OUT/'results.json')['fresh']['summary']
                expected=[summary[route]['pass_by_s'][str(sec)]for route in ['F8','B8','B12','T8','R8','R12']]
                if (OUT/'format/policies.json').is_file():
                    m=read(OUT/'format/policies.json')['results']
                    expected.extend(m[r]['summary']['pass_by_s'][str(sec)]for r in ['G8','C8'])
                assert [int(c.split('/')[0])for c in cards]==expected
            for k,t in JOBS.items():
                if t['cohort']!='fresh':continue
                page.click('#cases button[data-tag="'+k+'"]')
                assert page.locator('#ask').text_content()==question(t)
                assert page.locator('#answers .box').count()==len(expected)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,k)
        if (OUT/'format/results.json').exists():assert page.locator('#format tr').count()==3
        page.goto((OUT/'review.html').as_uri())
        n=page.locator('.pair').count()
        assert n>0
        for w,h in [(390,844),(1440,900)]:
            page.set_viewport_size(dict(width=w,height=h))
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert page.locator('input:checked').count()==0
        page.locator('.pair label').first.click()
        with page.expect_download() as pending:page.click('#export')
        f=pending.value
        v=json.loads(f.path().read_text(encoding='utf8'))
        assert len(v['ratings'])==1 and v['ratings'][0]['vote']=='A'
        f.delete()
        assert not issues and not net,(issues,net)
        print('Local dashboard, deadlines, prompts and offline ballot verified at desktop and phone widths. No exported test vote retained.')
    finally:browser.close()
