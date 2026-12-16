"""Render only public synthetic observations and released measurements."""
from base25 import *
def build():
    report=read(OUT/'results.json');r=report['rows']
    for i in range(4):
        b=read(OUT/f'worker-{i}.json')
        for t in b['tags'][1:]:
            for turn,e in zip(r[t]['turns'],b['data'][t]['events']):
                events=[]
                for x in e['trace']:
                    if x['event']=='call':
                        events.append(dict(operation=x['name'].split('__')[-1],arguments=x['args']))
                    elif x['event']=='tool':
                        y=x['value'].get('output',x['value'])
                        if len(str(y))>1500:y=str(y)[:1500]+' …'
                        events.append(dict(observation=y))
                turn['events']=events
    data=dict(rows=r,keys=read(OUT/'criteria.json')['tasks'],jobs=read(OUT/'jobs.json')['cases'],matches=report['prefix'],
        largest=report['comparisons']['NS']['fastest_saving'],reuse=read(OUT/'reuse/results.json'),
        adapt=read(OUT/'adaptive/results.json'),adaptive_tasks=read(OUT/'adaptive/protocol.json')['jobs'],
        branches=read(OUT/'branches/results.json'),placebo=read(OUT/'branches/protocol.json')['placebo'])
    body=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    top=(PRIOR.parent/'qop22/header22.html').read_text('utf8')
    top=top.replace('What changed Qwen’s decisions?','Selective evidence review').replace('</style>',"""
#responses,#replicas{grid-template-columns:repeat(2,minmax(0,1fr))}.row .cell{line-height:1.7}
#adaptive .cards.smallgrid{grid-template-columns:repeat(4,minmax(0,1fr))}
@media(max-width:820px){#replicas{grid-template-columns:1fr}#adaptive .cards.smallgrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:820px){#leaders{grid-template-columns:repeat(2,minmax(0,1fr))}#responses{grid-template-columns:1fr}.lead h3{font-size:14px}.lead{padding:10px}#grid .grid{gap:3px;grid-template-columns:1.3fr repeat(4,minmax(0,1fr))}#grid .cell{min-width:0}#grid .status{padding:1px 3px}#grid .cell b{font-size:11px}}
</style>""")
    (OUT/'explorer.html').write_bytes((top+(H/'inspector25.html').read_text('utf8').replace('__DATA__',body)).encode())
def check(path):
    from playwright.sync_api import sync_playwright
    errors=[];network=[];r=read(OUT/'results.json')
    with sync_playwright()as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            v=browser.new_page();v.set_default_timeout(4500)
            v.on('pageerror',lambda e:errors.append(str(e)))
            v.on('request',lambda req:network.append(req.url)if not req.url.startswith('file:')else None)
            for width in [1440,390]:
                v.set_viewport_size(dict(width=width,height=870));v.goto(path.as_uri())
                for tab,count in [('all',16),('act',r['policies']['S']['reviewed']),('common',r['common']['N']['projects']),('drop',15)]:
                    v.click('#mode-'+tab)
                    assert v.locator('.row').count()==count
                    if count:
                        v.locator('.row').first.click()
                        assert v.locator('#responses article').count()==4
                        v.locator('#responses summary').last.click()
                        assert v.evaluate('document.documentElement.scrollWidth<=innerWidth')
                        v.click('#back')
                v.click('#mode-all')
                v.select_option('#filter','change');assert v.locator('.row').count()==4
                v.select_option('#metric','supported');v.locator('.row').last.click()
                v.click('#mode-cache');assert v.locator('#inspection article').count()==6
                v.locator('#inspection summary').first.click()
                assert v.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert v.locator('#reasons article').count()==2
                assert v.locator('#placebo').text_content()
                v.click('#mode-adaptive')
                for key in ['71','75','78']:
                    v.select_option('#which',key)
                    assert v.locator('#replicas article').count()==4
                    v.locator('#replicas summary').last.click()
                    assert v.evaluate('document.documentElement.scrollWidth<=innerWidth')
                v.click('#mode-all')
                assert v.locator('.row').count()==16
        finally:browser.close()
    assert not errors and not network,(errors,network)
    return dict(sha256=sha(path),widths=[1440,390],external_requests=0,errors=0)
if __name__=='__main__':
    build();p=check(OUT/'explorer.html');save(OUT/'ui.json',p);print(p)
