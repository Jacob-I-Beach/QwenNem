from projects import *
from reviewed import FIRST
import random,shutil
CHOICES=[('09B','09C'),('04D','04B'),('02D','02C'),('07C','07B'),('03A','03D')]
def build():
    pairs=[];lookup={}
    for a,b in CHOICES:
        assert a[:2]==b[:2] and all(FIRST[k][0]=='pass' for k in [a,b])
        inputs=[load(HERE/'receipts'/(k+'.json')) for k in [a,b]]
        assert inputs[0]['trial']==inputs[1]['trial']
        h=inputs[0]['trial']; entries=[]
        entries=[dict(text=r['final'],time=r['wall_s'],tools=sum(x['event']=='call' for x in r['trace'])) for r in inputs]
        if random.Random('study-december-'+a[:2]).randint(0,1):
            entries.reverse();a,b=b,a
        assert entries[0]['text']!=entries[1]['text']
        uid=digest(json.dumps(entries,sort_keys=True).encode())[:16]
        lookup[uid]=dict(Left=a,Right=b)
        pairs.append(dict(id=uid,request=h['prompt'],source='\n\n'.join(k+'\n'+v for d in (h['notes'],h['files'],h['docs']) for k,v in d.items()),entries=entries))
    template=(HERE/'ballot.html').read_text(encoding='utf8')
    page=template.replace('__PAIRS__',json.dumps(pairs,ensure_ascii=False).replace('<','\\u003c'))
    assert '__PAIRS__' not in page and 'C:\\' not in page
    (OUT/'human-review.html').write_text(page,encoding='utf8')
    save(HERE/'ballot-key.json',lookup)
    print('pairs',len(pairs))
def test():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu'])
        try:
            page=browser.new_page(accept_downloads=True)
            errors=[];page.on('pageerror',lambda x:errors.append(str(x)))
            page.goto((OUT/'human-review.html').as_uri())
            page.set_default_timeout(4000)
            assert page.locator('#nav button').count()==5
            for width,height in [(1360,880),(390,844)]:
                page.set_viewport_size(dict(width=width,height=height))
                for i in range(5):
                    page.locator('#nav button').nth(i).click()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    assert page.locator('article').count()==2
                    if width==1360:
                        assert page.locator('#reveal').is_disabled()
                        page.locator('#content button').nth(i).click()
                        page.locator('#reveal').click()
                        page.locator('#experienced button').nth(4-i).click()
                    assert page.locator('.timing').count()==1
            page.locator('#seen').select_option('results')
            page.locator('#note').fill('UI test only.')
            with page.expect_download() as e:page.locator('#save').click()
            doc=load(Path(e.value.path()))
            assert len(doc['items'])==5 and all(i['id'] in load(HERE/'ballot-key.json') for i in doc['items'])
            assert not errors and doc['items'][-1]['comment']=='UI test only.'
            print('Offline test export, layout, timing disclosure and ID mapping passed. Test entries discarded.')
        finally:browser.close()
if __name__=='__main__':build();test()
