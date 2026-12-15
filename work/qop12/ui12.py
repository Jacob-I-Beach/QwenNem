from base12 import *
from playwright.sync_api import sync_playwright
def validate(early=False):
    data=read(OUT/'grades.json')
    file=H/'preview.html' if early else OUT/'explorer.html'
    with sync_playwright()as pw:
        b=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            tab=b.new_page();tab.set_default_timeout(3000);err=[];net=[]
            tab.on('pageerror',lambda e:err.append(str(e)))
            tab.on('request',lambda r:net.append(r.url)if not r.url.startswith('file:')else None)
            for w,h in [(1440,980),(390,850)]:
                tab.set_viewport_size(dict(width=w,height=h))
                tab.goto(file.as_uri())
                assert tab.locator('#matrix button').count()==len(data)
                for score in ('completed','artifact','voluntary'):
                    tab.select_option('#score',score)
                    count=sum(x[score]for x in data.values())
                    assert tab.locator('#matrix .yes,#matrix .intervention').count()==count
                for k,v in data.items():
                    tab.locator('[data-id="'+k+'"]').click()
                    assert tab.locator('#job .label').inner_text().lower().startswith(k.lower())
                    assert tab.locator('#job pre.reply').count()>=len(v['replies'])
                    tab.locator('#job details').evaluate_all('els=>els.forEach(x=>x.open=true)')
                    assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth'),(k,w)
                tab.locator('[data-page=gpu]').click()
                assert tab.locator('#gpu').is_visible()and not tab.locator('#agent').is_visible()
                if not early:assert tab.locator('#gpu table').count()>=2
                assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth'),('gpu',w)
                tab.locator('[data-page=agent]').click()
            assert not err and not net,(err,net)
            print('Checked 20 sessions and three comparisons at desktop and phone widths. Network-free.', 'Preview'if early else'Including GPU tables')
        finally:b.close()
if __name__=='__main__':validate('--preview'in sys.argv)
