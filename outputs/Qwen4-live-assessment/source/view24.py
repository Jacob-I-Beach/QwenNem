"""Self-contained results explorer, no external resources."""
from base24 import *
def build():
    report=read(OUT/'results.json');rows=report['rows'];jobs=read(OUT/'jobs.json')['cases'];targets=read(OUT/'criteria.json')['tasks']
    for i in range(3):
        block=read(OUT/f'block-{i}.json')
        for tag in block['tags'][1:]:
            for t,e in zip(rows[tag]['turns'],block['data'][tag]['events']):
                tr=[]
                for item in e['trace']:
                    if item['event']=='call':tr.append(dict(tool=item['name'].split('__')[-1],args=item['args']))
                    if item['event']=='tool':
                        text=item['value'].get('output',item['value'])
                        if len(str(text))>1150:text=str(text)[:1150]+' …'
                        tr.append(dict(returned=text))
                t['detail']=tr
    data=dict(rows=rows,keys=targets,inputs=jobs,pairs=report['initial'],forks=read(OUT/'forks/decisions.json'))
    header=(LAST/'header22.html').read_text('utf8').replace('What changed Qwen’s decisions?','Live evidence assessment')
    payload=json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    (OUT/'explorer.html').write_bytes((header+(H/'inspect24.html').read_text('utf8').replace('__DATA__',payload)).encode())
def check(path):
    from playwright.sync_api import sync_playwright
    errors=[];remote=[]
    with sync_playwright()as pw:
        browser=pw.chromium.launch(headless=True,channel='msedge',args=['--disable-gpu','--disable-background-networking'])
        try:
            p=browser.new_page();p.set_default_timeout(3700)
            p.on('request',lambda r:remote.append(r.url)if not r.url.startswith('file:')else None)
            p.on('pageerror',lambda e:errors.append(str(e)))
            for width in [1360,390]:
                p.set_viewport_size(dict(width=width,height=910))
                p.goto(path.as_uri())
                for tab,n in [('primary',12),('same',8),('omit',11),('changes',2)]:
                    p.click('#'+tab);assert p.locator('.row').count()==n
                    p.locator('.row').last.click()
                    assert p.locator('#cards article').count()==3
                    p.locator('#cards summary').last.click()
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    p.click('#back')
                p.click('#primary');p.select_option('#grade','relaxed');assert p.locator('.kpi').first.text_content()=='9 / 12'
                assert p.locator('#forks details').count()==6
        finally:browser.close()
    assert not remote and not errors
    return dict(sha256=sha(path),widths=[1360,390],external_requests=0,errors=0)
if __name__=='__main__':
    build()
    result=check(OUT/'explorer.html');save(OUT/'viewer.json',result);print(result)
