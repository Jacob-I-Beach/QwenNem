"""Standalone synthetic evidence viewer and offline browser test."""
from base27 import *
def build():
    exam=read(OUT/'exam.json');cards=exam['cards'];groups={};scores=read(OUT/'results.json')
    for a in ['original','complete','final']:
        x=groups[a]={}
        for i in range(3):
            for j in read(OUT/f'transfer/{i}{a}.json')['rows']:
                z={k:v for k,v in j.items()if k!='calls'}
                x.setdefault(j['id'],{})[j['mode']]=z
    pages={k:[]for k in ['lookup','orders','changed','retention','desktop']}
    for i,c in cards.items():
        for section,names in [('lookup',['lookup']),('orders',['local-first','public-first']),('changed',['lookup','changed'])]:
            if section=='changed'and not c['follow']:continue
            j=c['target']if section!='changed'else 1-c['target']
            ask=c['questions'][j]
            if section=='changed':ask='First request — '+c['questions'][1-j]+'  Then — '+ask
            versions={a:[d[i][k]for k in names]for a,d in groups.items()}
            pages[section].append(dict(id=i,title=c['subject'],topic=c['topic'],ask=ask,key='Target · '+c['values'][j],sources=c['records'],answers=versions))
    for v in exam['retention']:
        i=v['id'];pages['retention'].append(dict(id=i,title=i+' · '+v['question'][:25]+'…',topic='Unaided',ask=v['question'],key='Answer · '+v['target'],sources=[],answers={a:[d[i]['retention']]for a,d in groups.items()}))
    dt=read(OUT/'app-results.json');p=read(OUT/'app-plan.json')
    for k,task in p['projects'].items():
        versions={}
        for letter in 'JK':
            v=dt[k+letter];versions[v['tag']]=[dict(v,mode='Desktop',seconds=v['wall'],actions=v['tools'])]
        pages['desktop'].append(dict(id=k,title=dict(zip(['81','82','83','84','85'],['Registration deadline','Bus stop','Family rate','Project handover','Product selection']))[k],topic='Desktop',ask=task['prompts'][0],key='Tool history is shown for each version.',sources=task,answers=versions))
    x=scores['contrasts']['original_complete_answer']
    notice=f"R3 gained {x['wins']} cases and lost {x['losses']} vs original. The paired 95% bootstrap range is {100*x['interval'][0]:+.1f} to {100*x['interval'][1]:+.1f} percentage points."
    s=read(OUT/'train-capture.json')
    ids={k[:-7]:v['ids']for k,v in read(OUT/'auditions.json')['stages'].items()if k.endswith('-strict')}
    for t in ['original','complete']:ids[t]=[x['id']for x in read(OUT/f'student/{t}.json')['rows']if x['accepted']]
    data=dict(pages=pages,note=notice,toks=dict(complete=s['complete_tokens'],final=s['last_tokens']),fit=read(OUT/'fit.json'),
        ballot=ids,control=read(OUT/'teacher-overlap.json'),work=read(OUT/'teaching-tasks.json')['cases'])
    encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    css="""#learning .cards{--cols:2}.measure{display:grid;grid-template-columns:34px minmax(0,1fr) 66px;gap:.6em;align-items:center;margin-top:.65em}
.measure .track{height:9px;margin:0}#case{white-space:pre-wrap}#learned,#teachers{font-variant-numeric:tabular-nums}
#detail,#learning{margin-bottom:1em}#teachDetail{margin-top:1em}.cell{font-size:13px}
@media(max-width:790px){.grid{grid-template-columns:minmax(0,1.25fr) repeat(var(--cols),minmax(0,1fr));gap:4px}
.cell,.cell b{font-size:11px}.ctrl label{width:100%}.matrix .grid:first-child{font-size:12px;padding:10px 6px}.row .status{display:block;width:max-content}
#leaders{grid-template-columns:repeat(var(--cols),minmax(0,1fr));gap:6px}.lead h3{font-size:13px}.lead{padding:7px}.kpi{font-size:25px}.stats{font-size:12px}}
"""
    top=(P/'qop22/header22.html').read_text('utf8').replace('What changed Qwen’s decisions?','R3 · Complete decisions').replace('</style>',css+'</style>')
    (OUT/'explorer.html').write_bytes((top+(H/'inspector27.html').read_text('utf8').replace('__JSON__',encoded)).encode())
def check(path):
    from playwright.sync_api import sync_playwright
    errors=[];network=[]
    with sync_playwright()as pw:
        b=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            p=b.new_page();p.set_default_timeout(5000)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda q:network.append(q.url)if not q.url.startswith('file:')else None)
            for w in [1440,390]:
                p.set_viewport_size(dict(width=w,height=850));p.goto(path.as_uri())
                for key,num in [('lookup',64),('orders',64),('changed',16),('retention',16),('desktop',5)]:
                    p.click('#open-'+key);assert p.locator('.row').count()==num
                    p.locator('.row').first.click()
                    assert p.locator('#responses article').count()==(2 if key=='desktop'else 3)
                    if not p.locator('#detail details').first.evaluate('x=>x.open'):p.click('#detail details summary >> nth=0')
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,key)
                    p.click('#back');p.select_option('#compare','different');p.select_option('#compare','all')
                    if key!='desktop':p.select_option('#type',index=1)
                    if num==64:p.select_option('#topic',index=1);assert p.locator('.row').count()==8
                p.click('#open-learning');p.select_option('#teachcase',index=60)
                assert p.locator('#teachDetail .status').count()==6 and p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        finally:b.close()
    assert not network and not errors,(network,errors)
    return dict(widths=[1440,390],external_requests=0,errors=0,sha256=sha(path))
if __name__=='__main__':
    build();q=check(OUT/'explorer.html');print(q);save(OUT/'ui.json',q)
