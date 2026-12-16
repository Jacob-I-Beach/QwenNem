"""Generate an offline comparison with seed-by-seed drill-downs."""
from common30 import *
def draw():
    r=read(OUT/'results.json')
    data=dict(results=r,obs=read(OUT/'evidence.json'),jobs=read(OUT/'projects.json'),labels=read(OUT/'criteria.json'),protocol=read(OUT/'protocol.json'),
        direct=read(OUT/'direct-plan.json'),trial=read(OUT/'trial.json'),extra=read(OUT/'trial-plan.json'),grade=read(OUT/'trial-grades.json'),
        trialTitles={'41':'Pool schedule','42':'Packing note','43':'Tile selection','44':'Compare rates'})
    g,s=r['arms']['G'],r['arms']['sampled'];change=r['paired']['all']['time_saved']
    data['finding']=f"Desktop · The published sampler averaged {s['delivered']/3:.2f} completions of 12 versus {g['delivered']} for greedy. Its measured time was {abs(change)*100:.1f}% "+('lower.'if change>0 else'higher.')+' The three columns are individual attempts. The mean counts each attempt equally.'
    body=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    top=(OLD/'compare29.html').read_text('utf8').split('<header>')[0].replace('Qwen’Nem · Desktop comparison','Qwen’Nem · Sampling on the 4060')
    top=top.replace('</style>',"""
:root{--n:4}#tabs button[aria-pressed=true]{background:var(--dark);color:#fff}
@media(max-width:650px){.wide{width:94%}#tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px}#tabs button{font-size:13px}#work{display:block}.panel{margin-bottom:10px}.r{gap:4px}.bar{flex-wrap:wrap}#leaders{display:grid;grid-template-columns:1fr 1fr;gap:6px}#leaders .panel{padding:8px;font-size:12px;margin:0}#leaders .facts{gap:2px}#leaders .title{font-size:14px}.r strong{font-size:12px}.num{font-size:10px}}
</style>""")
    (OUT/'explorer.html').write_bytes((top+(H/'body30.html').read_text('utf8').replace('__DATA__',body)).encode())
def check(file):
    from playwright.sync_api import sync_playwright
    errors=[];net=[]
    with sync_playwright()as api:
        browser=api.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--disable-gpu'])
        try:
            p=browser.new_page();p.set_default_timeout(4500)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda req:net.append(req.url)if not req.url.startswith('file:')else None)
            for w in [1440,390]:
                p.set_viewport_size(dict(width=w,height=900))
                p.goto(file.resolve().as_uri())
                assert p.locator('#leaders article').count()==4
                for mode,items in [('direct',16),('preview',4),('main',12)]:
                    p.click('#tabs button[value="'+mode+'"]')
                    assert p.locator('#sheet button').count()==items
                    for opt in ('changed','slow','allmiss','all'):p.select_option('#filter',opt)
                    p.locator('#sheet button').last.click()
                    assert p.locator('#work article').count()==(2 if mode=='preview'else 4)
                    p.evaluate('document.querySelectorAll("details").forEach(x=>x.open=true)')
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(mode,w)
                    p.click('#back')
                p.click('[data-key="07"]');assert 'collapse'in p.locator('#work').inner_text()
        finally:browser.close()
    assert not net and not errors,(net,errors)
    return dict(sha256=sha(file),widths=[1440,390],errors=0,network=0)
if __name__=='__main__':
    draw();s=check(OUT/'explorer.html');save(OUT/'ui.json',s);print(s)
