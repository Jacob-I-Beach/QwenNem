"""Make the standalone offline comparison view from measured requests."""
from paths13 import *
import grade13 as g
def label(tag):
    if tag.startswith(('cold','context')):return 'Initial records'
    if tag.startswith('warm'):return 'Bridge code'
    return {'verify1':'Sum and largest suffix','audit1':'Superseded record','write1':'Shift report','gen1':'Counting control'}[tag]
def build():
    long=read(OUT/'long-results.json')
    raw=read(OUT/'long.json')
    screen=read(OUT/'screen-results.json')
    sizes=read(OUT/'threshold-results.json')
    findings=read(OUT/'interpretation.json')
    details={};replies={}
    for a in 'AB':
        events=raw['conditions'][a+'-compact']['events']
        enter,leave=[q for q in events if q['event']in ('in','out')]
        details[a]=dict(enter=enter['total_ms'],leave=leave['total_ms'],scratch0=leave['scratch0']/2**20,
           scratch=leave['scratch']/2**20,pool0=leave['bytes0']/2**20,pool=leave['bytes']/2**20)
    for key,arm in raw['conditions'].items():
        replies[key]=[dict(label=label(x['tag']),text=x['answer'],cap=x['stop']=='length',cached=x['cache'],input=x['input_count'],out=x['output_count'],s=x['wall'],**{'pass':g.correct(x)})for x in arm['rows'][1:]]
    obj=dict(long=long,screen=screen,sizes=dict(table=sizes['table']),intro=findings['intro'],findings=findings,details=details,replies=replies)
    obj.update(carry=read(OUT/'carry-results.json'),fork=read(OUT/'fork-results.json'))
    s=(H/'board.html').read_text(encoding='utf8')
    assert s.count('@@DATA@@')==1
    return s.replace('@@DATA@@',enc(obj).decode().replace('<','\\u003c'))
def ui():
    from playwright.sync_api import sync_playwright
    errors=[];net=[];selections=0
    with sync_playwright()as pw:
        b=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            tab=b.new_page();tab.set_default_timeout(3300)
            tab.on('pageerror',lambda e:errors.append(str(e)))
            tab.on('request',lambda r:net.append(r.url)if not r.url.startswith('file:')else None)
            for w,h in [(1440,940),(390,860)]:
                tab.set_viewport_size(dict(width=w,height=h))
                tab.goto((OUT/'explorer.html').as_uri())
                for name in ['A','B','screen','size','follow']:
                    tab.locator('button[data-view="'+name+'"]').click()
                    assert tab.locator('button[aria-pressed="true"]').count()==1
                    assert tab.locator('#content table').count()==2
                    if name in 'AB':
                        assert tab.locator('.check div').count()==6
                        for arm in ['static2','static4','compact']:
                            tab.select_option('#arm',arm)
                            rows=tab.locator('details')
                            assert rows.count()==(5 if name=='A'else 4)
                            rows.evaluate_all('els=>els.forEach(x=>x.open=true)')
                            txt=tab.locator('pre').all_text_contents()
                            assert txt==[v['answer']for v in read(OUT/'long.json')['conditions'][name+'-'+arm]['rows'][1:]]
                            assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth')
                            selections+=len(txt)
                    if name=='size':assert tab.locator('table').first.locator('tbody tr').count()==8
                    if name=='follow':
                        tab.locator('details').evaluate_all('els=>els.forEach(x=>x.open=true)')
                        assert tab.locator('pre').count()==8
                    assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    assert not tab.locator('body').get_by_text('NaN',exact=False).count()
                    assert not tab.locator('body').get_by_text('undefined',exact=False).count()
        finally:b.close()
    assert not errors and not net,(errors,net)
    save(OUT/'ui-checked.json',dict(digest=sha(OUT/'explorer.html'),widths=[1440,390],pages=5,verified_response_displays=selections,errors=errors,external_requests=net))
    print('Local dashboard checked',selections)
if __name__=='__main__':
    (OUT/'explorer.html').write_bytes(build().encode())
    ui()
