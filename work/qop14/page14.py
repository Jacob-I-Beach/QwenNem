"""Generate a standalone viewer. Offline analysis uses built-in Python only."""
from paths14 import *
import judge14
def payload():
    n=read(OUT/'review.json')
    a=read(OUT/'archive.json')['conditions']
    replies={k:[dict(text=r['answer'],cap=r['stop']=='length',cache=r['cache'],out=r['output_count'],seconds=r['wall'])for r in d['rows'][1:]]for k,d in a.items()}
    tasks=read(OUT/'verification-plan.json')['cases']
    minimal=[dict(id=t['id'],prompt=t['prompt'],target=judge14.target(t)or 'Ask which of '+' or '.join(t['expected'])+' the user prefers and wait.',note=n['notes'].get(t['id'],''))for t in tasks]
    return dict(screen=read(OUT/'screen-results.json'),archive=read(OUT/'archive-results.json'),notes=n,replies=replies,
             grades=read(OUT/'verification-results.json'),tasks=minimal,raw=read(OUT/'verification.json'),replay=read(OUT/'follow-replies.json'),
             joint=read(OUT/'joint-answers.json'),jscores=read(OUT/'joint-results.json'),jcases=read(OUT/'joint-plan.json')['items'],transfer=read(OUT/'withdrawal-answers.json'),transfer_scores=read(OUT/'withdrawal-results.json'))
def render():
    s=(H/'board14.html').read_text(encoding='utf8')
    assert s.count('%%DATA%%')==1
    # Preserve the comparison display order.
    return s.replace('%%DATA%%',json.dumps(payload(),separators=(',',':'),ensure_ascii=False).replace('<','\\u003c'))
def verify():
    from playwright.sync_api import sync_playwright
    target=OUT/'explorer.html'
    n=payload()
    err=[];net=[];inspected=0;archive=0
    with sync_playwright()as pw:
        edge=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            tab=edge.new_page();tab.set_default_timeout(3600)
            tab.on('pageerror',lambda e:err.append(str(e)))
            tab.on('request',lambda r:net.append(r.url)if not r.url.startswith('file:')else None)
            for w,h in [(1440,920),(390,844)]:
                tab.set_viewport_size(dict(width=w,height=h));tab.goto(target.as_uri())
                def inspect():
                    tab.locator('details').evaluate_all('els=>els.forEach(x=>x.open=true)')
                    assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    assert all(s not in tab.locator('body').inner_text() for s in ('undefined','NaN'))
                    return tab.locator('.reply').all_text_contents()
                assert len(tab.locator('tbody tr').all())==6
                inspect()
                tab.locator('[data-id=archive]').click()
                for k,rows in n['replies'].items():
                    tab.select_option('#setting',k)
                    assert inspect()==[r['text']for r in rows]
                    archive+=len(rows)
                tab.locator('[data-id=scores]').click();inspect()
                assert len(tab.locator('tbody tr').all())==12 and tab.locator('table').count()==2
                tab.locator('#inspect').click()
                for i,t in enumerate(n['tasks']):
                    tab.select_option('#job',str(i))
                    replies=inspect();assert len(replies)==6
                    assert replies==[n['raw'][t['id']][a]['answer'] or 'No delivered answer' for a in judge14.ARMS]
                    inspected+=len(replies)
                tab.locator('[data-id=memory]').click()
                tab.locator('[data-id=extra]').click()
                assert tab.locator('details').count()==12
                inspect()
        finally:edge.close()
    assert not net and not err,(net,err)
    save(OUT/'ui.json',dict(sha=sha(target),viewports=[1440,390],archive_answers=archive,case_answers=inspected,external_requests=net,page_errors=err))
    print('Verified',inspected,'verification responses and',archive,'archive responses at two viewport sizes')
if __name__=='__main__':
    (OUT/'explorer.html').write_bytes(render().encode());verify()
