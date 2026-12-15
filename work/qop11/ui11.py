from base11 import *
from playwright.sync_api import sync_playwright
def check():
    import view11,analyze11
    if (OUT/'explorer.html').exists():
        pagefile=OUT/'explorer.html'
        plan=read(OUT/'protocol.json')
        expected=10
    else:
        pagefile=H/'partial.html';rows,t=analyze11.output()
        plan=read(OUT/'protocol.json')
        expected=sum(all(k+a in rows for a in 'CE')for k in plan['cases'])
        pagefile.write_bytes(view11.make(t,analyze11.data(),rows,{},plan,analyze11.execution(analyze11.data())).encode())
    with sync_playwright()as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            web=browser.new_page();web.set_default_timeout(2500)
            errs=[];net=[]
            web.on('pageerror',lambda e:errs.append(str(e)))
            web.on('request',lambda q:net.append(q.url)if not q.url.startswith('file:')else None)
            for w,h in [(1440,980),(390,844)]:
                web.set_viewport_size(dict(width=w,height=h));web.goto(pagefile.as_uri())
                got=set()
                for i in range(web.locator('#projects button').count()):
                    web.locator('#projects button').nth(i).click()
                    for ix in range(web.locator('#cases button').count()):
                        web.locator('#cases button').nth(ix).click()
                        key=web.locator('#cases button[aria-pressed=true] .id').inner_text().strip()
                        got.add(key)
                        assert web.locator('#attempts>.card').count()==2
                        assert web.locator('.rule').inner_text()==plan['cases'][key]['item']['files']['SPEC.md'].strip().splitlines()[-1]
                        web.locator('details').evaluate_all('els=>els.forEach(s=>s.open=true)')
                        assert web.evaluate('document.documentElement.scrollWidth<=innerWidth'),(key,w)
                        assert web.locator('#attempts .message').count()>=2
                assert len(got)==expected,(len(got),expected)
            assert not errs and not net,(errs,net)
            print('Verified',expected,'project variants at desktop and phone widths, expanded records and offline loading.')
        finally:browser.close()
if __name__=='__main__':check()
