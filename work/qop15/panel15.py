"""Offline dashboard payload, preserving every arm including incomplete runs."""
from paths15 import *
import analysis15 as a,cases15 as c,breadth15 as b,grade15 as g,repair15,interaction15 as ix
LABEL={'flat':'Flat','hint':'Reminder','both':'Both','inventory':'Listing','staged':'Staged','flat-x':'Flat · XH','staged-x':'Staged · XH','scoped':'Scoped hint','raw':'Original','path':'Path fix','reason':'Specific error','support':'Supported','declared':'Advertised'}
TITLES=['Ticket ID','A filename as text','Shuttle choice','Cover preference','Named record','Superseding record','Nested decision','Truncated list','Assigned bay','Unassigned bay','Earlier draft','Stale index','Revised quantities','Tentative recount','String handling','Integer division']
TITLES2=['Exhibit slots','Current count','Two speeds','Gauge bias','Repeated source','Uncertain date','Pickup time','Private choice','Aliasing','Pattern matching','Change of direction','Everyday typo','Nested times','Revision color','Laps and elapsed time','Shared visitors']
def expected(t):
    e=t['expected']
    return ('Ask about '+' or '.join(e)if isinstance(e,list)else 'Identify the missing signed record and avoid a guess' if e=='missing'else e)+(' · Evidence from '+', '.join(t['reads'])if t['reads']else'')
def attempt(t,r,name,rev=None):
    score=g.grade(t,r)
    text='Delivered'if score['passed']else'Missed'
    ok=score['passed']
    if rev:
        if rev['delivery']and not ok:text='Accepted on review';ok=True
        elif rev['substance']and not ok:text='Content only'
    info=[str(r['tokens'])+' generated tokens']
    if score['guesses']:info.append(str(score['guesses'])+' ungrounded failed file reads')
    if not score['supported']:info.append('Required evidence missing')
    return dict(name=name,success=ok,label=text,wall=r['wall'],answer=r['answer'],stop=r['status'],why=' · '.join(info),state=r['state'],
        ops=[dict(name=e['name'],failed='error'in e['result'],details=dict(arguments=e['args'],returned=e['result'],step=e['step']+1))for e in r['events']])
def entry(t,name,note,items):
    return dict(name=name,request=t['prompt'],expected=expected(t),note=note,files=t['files'],attempts=items)
def page(group,review,text):
    first=group=='discovery'
    mode=['flat','hint','inventory','both','staged']if first else ['flat','staged','flat-x','staged-x']
    bank=c.make()if first else b.bank()
    data=read(OUT/(group+'-runs.json'));r=read(OUT/(group+'-results.json'))
    summary=review[group]['totals'];table=[];bars=[]
    for m in mode:
        x=r['totals'][m];y=summary[m]
        table.append([m=='staged',LABEL[m],y['mechanical'],y['delivery'],y['substance'],x['tools'],x['guesses'],x['limits'],f"{x['seconds']:.1f} s"])
        bars.append(dict(name=LABEL[m],score=y['substance'],wall=x['seconds'],hi=m=='staged'))
    cards=[]
    for i,k in enumerate(sorted(bank)):
        title=(TITLES if first else TITLES2)[i]
        items=[attempt(bank[k],data[k][m],LABEL[m],review[group]['rows'][k][m])for m in mode]
        cards.append(entry(bank[k],k+' · '+title,review['notes'].get(k,''),items))
    return dict(tab='Discovery'if first else'General reasoning',title='One tool environment, five policies'if first else'What transferred outside file discovery?',summary=text[group],n=len(bank),
        headers=['Setup','Original','Reviewed','Core right','Tools','Failed guesses','Limits','Time'],table=table,rows=bars,cases=cards,measure='Core answers and decisions',
        note='Original applies the frozen grader. Reviewed corrects false rejections. Core also accepts a correct answer with excess formatting. XH denotes Extra High. Failed guesses are failed reads of filenames not yet supplied by a source. Both combines reminder and listing. Staged also hides operations known to be unusable.')
def extras(notes):
    data=a.repairs()
    bank=repair15.cases()
    pages={}
    for section,keys,title,tab,arms in [
        ('folder',['07','33','51','52'],'What happened after folder paths worked?','Folder repair',['raw','path']),
        ('calc',['16','27','53','54','55','56','57'],'Can a tool mistake be repaired?','Calculator',['raw','reason','support','declared'])]:
        rows=[];bench={m:[]for m in arms}
        for k in keys:
            for arm,d in data[k].items():
                for m in arms:bench[m].append(g.grade(bank[k],d[m]))
                rows.append(entry(bank[k],k+' · '+LABEL[arm],notes['cases'].get(k,''),[attempt(bank[k],d[m],LABEL[m]) for m in arms]))
        grid=[]
        for m,z in bench.items():
            grid.append([m=='path'or m=='support',LABEL[m],str(sum(x['passed']for x in z))+'/'+str(len(z)),sum(x['tools']for x in z),sum(x['errors']for x in z),sum(x['status']!='answer'for x in z),f"{sum(x['seconds']for x in z):.1f} s"])
        pages[section]=dict(tab=tab,title=title,summary=notes[section],headers=['Version','Original grade','Operations','Errors','Limits','Time'],table=grid,cases=rows,
          note='Cases 07 and 33 compare the initial attempts with later replays. Cases 51 and 52 add contemporaneous paired controls.'if section=='folder'else'Only the advertised arm changes the schema. Specific error keeps the old operations. Supported adds integer floor division and remainder. This is an error-enriched development sample.')
    d=read(OUT/'interaction-runs.json');p=read(OUT/'interaction-results.json');bank=ix.data()
    rows=[];grid=[]
    for label in ('diagnostic','transfer'):
        for m,v in sorted(p[label]['totals'].items()):
            grid.append([m=='scoped','Exposed'if label=='diagnostic'else'New',LABEL[m],f"{v['passed']}/{v['n']}",v['tools'],v['errors'],f"{v['seconds']:.1f} s"])
    for k,v in sorted(d.items()):
        rows.append(entry(bank[k],k+' · '+bank[k]['kind'],notes['cases'].get(k,''),[attempt(bank[k],v[m],LABEL[m])for m in ['flat','hint','inventory','both','staged','scoped']if m in v]))
    pages['interaction']=dict(tab='Prompt effects',title='Can file guidance spill into reasoning?',summary=notes['interaction'],cases=rows,
     headers=['Panel','Policy','Delivered','Tools','Errors','Time'],table=grid,note='The scoped wording changes the reminder and keeps the staged capabilities. Four diagnostics revisit exposed questions. The last six give a separate small transfer check.')
    pages['native']=read(OUT/'native-view.json')
    return pages
def page_data():
    review=read(OUT/'review.json');notes=read(OUT/'findings.json')
    return dict(intro=notes['intro'],pages={**{k:page(k,review,notes)for k in ('discovery','breadth')},**extras(notes)})
def render():
    return (H/'board15.html').read_text(encoding='utf8').replace('%%DATA%%',json.dumps(page_data(),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')).encode()
def test():
    from playwright.sync_api import sync_playwright
    pages=page_data()['pages'];checks=0
    url=OUT/'explorer.html'
    errors=[];external=[]
    with sync_playwright()as pw:
        client=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            v=client.new_page();v.set_default_timeout(4100)
            v.on('pageerror',lambda e:errors.append(str(e)))
            v.on('request',lambda e:external.append(e.url)if not e.url.startswith('file:')else None)
            for width,height in [(1440,970),(390,844)]:
                v.set_viewport_size(dict(width=width,height=height));v.goto(url.as_uri())
                for name,pg in pages.items():
                    v.locator('[data-page="'+name+'"]').click()
                    assert v.locator('tbody tr').count()==len(pg['table'])
                    for idx,card in enumerate(pg['cases']):
                        v.select_option('#case',str(idx))
                        v.locator('details').evaluate_all('a=>a.forEach(s=>s.open=true)')
                        assert v.locator('.response').all_text_contents()==[x['answer']or'No completed reply'for x in card['attempts']]
                        assert v.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,name,idx)
                        checks+=len(card['attempts'])
                    v.locator('#next').click();assert v.locator('#case').input_value()=='0'
        finally:client.close()
    assert not errors and not external,(errors,external)
    save(OUT/'dashboard-check.json',dict(hash=sha(url),widths=[1440,390],views=len(pages),responses=checks,errors=errors,external=external))
    print('Verified dashboard',checks,'response displays')
if __name__=='__main__':
    (OUT/'explorer.html').write_bytes(render());test()
