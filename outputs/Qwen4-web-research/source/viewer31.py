from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;OUT=H.parent.parent/'outputs/Qwen4-web-research'
def build():
    obj={k:json.loads((OUT/(v+'.json')).read_bytes())for k,v in dict(old='old-reader',fixture='fixture',pages='pages',discovery='discovery').items()}
    data=json.dumps(obj,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    (OUT/'explorer.html').write_bytes((H/'reader31.html').read_text('utf8').replace('__DATA__',data).encode())
def check(path):
    from playwright.sync_api import sync_playwright
    issues=[];net=[]
    with sync_playwright()as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            p=browser.new_page();p.set_default_timeout(4000)
            p.on('pageerror',lambda err:issues.append(str(err)))
            p.on('request',lambda req:net.append(req.url)if not req.url.startswith('file:')else None)
            for width in [1440,390]:
                p.set_viewport_size(dict(width=width,height=820));p.goto(path.resolve().as_uri())
                for view in ['lookup','table','all','preview']:
                    p.click(f'[data-view="{view}"]')
                    if view=='all':assert p.locator('#body p').count()==35
                    if view=='table':assert 'Visitor / Weekend: 62'in p.locator('#body').inner_text()
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                p.click('[data-tab="opened"]')
                for n in p.locator('#bars button').all():
                    n.click();assert 'Every block'in p.locator('#summary').inner_text()
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                p.click('[data-tab="search"]')
                for item,count in [('all',12),('won',8),('miss',3)]:
                    p.select_option('#filter',item)
                    assert p.locator('.hit').count()==count
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        finally:browser.close()
    assert not issues and not net,(issues,net)
    return dict(hash=hashlib.sha256(path.read_bytes()).hexdigest(),layout=[1440,390],errors=0,network=0)
if __name__=='__main__':
    build();result=check(OUT/'explorer.html');print(result)
    (OUT/'ui.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8',newline='\n')
