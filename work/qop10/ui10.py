from base10 import *
from playwright.sync_api import sync_playwright
import ballot10,tempfile
def test():
    with sync_playwright()as pw,tempfile.TemporaryDirectory()as d:
        browser=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            web=browser.new_page(accept_downloads=True);web.set_default_timeout(3000);errors=[];network=[]
            web.on('pageerror',lambda e:errors.append(str(e)))
            web.on('request',lambda q:network.append(q.url)if not q.url.startswith('file:')else None)
            for w,h in ((1440,980),(390,844)):
                web.set_viewport_size(dict(width=w,height=h));web.goto((OUT/'human-review.html').as_uri())
                for i in range(6):
                    web.locator('#numbers button').nth(i).click()
                    assert web.locator('#second').is_hidden() and not web.locator('#metaA').text_content()
                    assert web.locator('#a').inner_text() and web.locator('#b').inner_text()
                    web.locator('#answer button').nth(i%5).click()
                    assert web.locator('#second').is_visible() and web.locator('#answer button').first.is_disabled()
                    web.locator('#overall button').nth((i+1)%5).click()
                    web.locator('#exposure').select_option('seen')
                    assert web.evaluate('document.documentElement.scrollWidth<=innerWidth')
                with web.expect_download()as z:web.locator('#download').click()
                dest=Path(d)/'mock.json';z.value.save_as(dest);data=read(dest);key=read(OUT/'ballot-key.json')
                assert len(ballot10.validate(data,key))==6
                data['votes'].append(data['votes'][0])
                try:ballot10.validate(data,key)
                except ValueError:pass
                else:raise AssertionError('duplicate admitted')
            assert not errors and not network,(errors,network)
            print('Six pairs, timing gate, export, duplicate control, desktop and phone widths. No external network or retained votes.')
        finally:browser.close()
if __name__=='__main__':test()
