"""Offline comparison, with layout, every visible response and external connection checks."""
from paths19 import *
import outcomes19 as w
def material():
    tags=read(OUT/'release-plan.json')['order']
    return dict(agent=read(OUT/'daily-results.json'),plan=read(OUT/'daily-plan.json'),quality=read(OUT/'weight-results.json'),items=read(OUT/'locked-transfer.json'),
        details={tag:{k:v for ds in w.summarize(tag).values()for k,v in ds.items()}for tag in tags})
def render():
    return (H/'compare19.html').read_text(encoding='utf8').replace('@@DATA@@',enc(material()).decode().replace('<',r'\u003c')).encode()
def test():
    from playwright.sync_api import sync_playwright
    data=material()
    page=OUT/'explorer.html';page.write_bytes(render())
    errors=[];remote=[];records=[]
    with sync_playwright()as pw:
        c=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            v=c.new_page()
            v.on('pageerror',lambda a:errors.append(str(a)))
            v.on('request',lambda q:remote.append(q.url)if not q.url.startswith('file:')else None)
            v.set_default_timeout(5000)
            def layout():
                assert v.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert not any(w in v.locator('body').inner_text()for w in ['undefined','NaN'])
            for width,height in [(1440,900),(390,844)]:
                v.set_viewport_size(dict(width=width,height=height));v.goto(page.as_uri());layout()
                assert v.locator('#rows article').count()==4
                v.locator('[data-tab=agent]').click()
                for p in ['81','66','82','63']:v.select_option('#job',p);layout()
                count=v.evaluate("""()=>{let count=0;for(const row of Object.values(d.agent.cases)){
                   $('job').value=row.project;$('a').value=row.worker[0];$('af').value=row.worker[1];$('a').dispatchEvent(new Event('change'));
                   const a=document.querySelector('article pre');
                   if(a.textContent!==(row.answers.join('\\n\\n')||'No final text')) throw Error(row.tag);
                   count++;}return count;}""")
                assert count==32
                v.locator('[data-tab=weights]').click()
                for group in ['transfer','recode','retention']:
                    v.select_option('#set',group);layout()
                    assert v.locator('#w tbody tr').count()==10
                v.locator('[data-tab=answers]').click();layout()
                n=v.evaluate("""()=>{let n=0;for(const [tag,rows] of Object.entries(d.details)){
                  $('aa').value=tag;for(const [id,row] of Object.entries(rows)){
                  $('item').value=id;$('item').dispatchEvent(new Event('change'));
                  if(document.querySelector('article pre').textContent!==row.text)throw Error(tag+id);
                  n++;}}return n;}""")
                assert n==640
                records.append(dict(width=width,height=height,projects=count,generations=n))
        finally:c.close()
    assert not errors and not remote,(errors,remote)
    save(OUT/'ui-check.json',dict(views=records,errors=errors,external=remote,sha=sha(page)))
if __name__=='__main__':test()
