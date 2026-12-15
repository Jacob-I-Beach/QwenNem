"""Render all observations from the two studies in a self-contained local page."""
from paths21 import *
def pack(main,bs,follow=None,follow_block=None,scope=None,scope_block=None):
    sets={}
    variants=[('main',main,bs)]
    if follow:variants.append(('follow',follow,[follow_block]))
    if scope:variants.append(('scope',scope,[scope_block]))
    for mode,d,blocks in variants:
        m=mode=='main'; arms='ABC'if m else'XY'if mode=='scope'else'UV'
        inputs=read(OUT/'inputs.json')['tasks'] if m else read(OUT/('scope'if mode=='scope'else'progress')/'protocol.json')['tasks']
        raw={k:v for b in blocks for k,v in b['data'].items()}
        fields='tag title accepted claim_error answer note cards opening escalated trigger file_delta first n searches wall tool_n deadline'.split()
        if m:fields+='review_content form raw supported scope evidence switch_time relaxed'.split()
        if mode=='scope':fields+=['scope']
        series={}
        for key in sorted(d['matches']):
            k=key+arms[-1]; q=d['rows'][k]
            cases={};src=dict(inputs[key]);src.pop('prompts')
            for a in arms:
                tag=key+a;r=d['rows'][tag];e=raw[tag]['events'][0]
                case=cases[a]={name:r[name]for name in fields}
                activity=case['actions']=[]
                for t in e['trace']:
                    if t['event']=='call':
                        activity.append(dict(tool=t['name'].split('__')[-1],arguments=t['args']))
                    if t['event']=='tool':
                        item=t['value'].get('output',t['value'])if type(t['value'])==dict else t['value']
                        if t['name']=='tool_search'and len(str(item))>320: item='Tool schema returned. Full receipt is in the JSON evidence.'
                        activity.append(dict(result=str(item)[:650]+(' …' if len(str(item))>650 else'')))
                cs=e['calls']
                case['cost']={'End of turn':r['stop'],'First answer text (s)':r['first'],'Total wall (s)':r['wall'],'Model requests':len(cs),
                   'Generated tokens':r['generated'],'Reading (s)':round(r['read'],3),'Generating (s)':round(r['decode'],3),
                   'Calls in order':[{'mode':c['effort'],'call':c['phase'],'input':c['engine']['prompt_tokens'],'cached':c['engine']['cached_tokens'],'read s':round(c['engine']['prefill_ms']/1000,3),'end':c['engine']['finish']}for c in cs]}
            groups=[q['group']]
            if q['escalated']:groups.append('switch')
            if len(set(t['accepted']for t in cases.values()))>1:groups.append('different')
            if any(t['deadline']for t in cases.values()):groups.append('timed')
            if any(t.get('scope') is False for t in cases.values()):groups.append('side')
            if any(t['claim_error']for t in cases.values()):groups.append('claim')
            if m and any(t['relaxed'] and not t['accepted']for t in cases.values()):groups.append('format')
            series[key]=dict(title='Latest arrival' if m and key=='15' else q['title'],prompt=q['job'],group=q['group'].capitalize(),groups=groups,rows=cases,input=src)
        grp={'all':'All projects','different':'Different outcomes','switch':'Switched effort' if m else'Reminder returned','timed':'Hit a deadline','claim':'Unsupported claims'}
        if m:grp.update(short='Everyday',analytical='Analytical',side='Unrequested changes',format='Presentation misses')
        else:grp.update({x:x for x in ['Unavailable','Delayed match','Local link']})
        if mode=='scope':grp.update(Save='Save requested',Report='Report only',side='Unrequested changes')
        group_labels={k:v for k,v in grp.items()if k=='all'or any(k in t['groups']for t in series.values())}
        desc='Fixed placement, 4,096 MiB parked history and a 90-second budget per project. Each project starts with the same request and files. B chooses once. C starts the same way and may switch to Extra High on a tool result or a failed answer check.' if m else 'Both versions start in direct mode. The second changes the guidance after two empty searches. Two current facts are unavailable, two sources appear after repeated attempts and two projects contain a pointer to the primary page.'
        limit='Each score covers the selected projects. A required clarification counts when it offers viable choices. Elapsed time includes unsuccessful attempts. All source tools used controlled snapshots.' if m else 'This separate diagnostic was designed after observing a repeated-search failure. Late matches are scripted by search count. Never add these outcomes to the main comparison.'
        names=[('Always Extra High','High','#315d8d'),('Choose once','Once','#067569'),('Allow escalation','Switch','#a85629')] if m else [('Standard search','Standard','#315d8d'),('Search with progress cue','Cue','#067569')]
        if mode=='scope':
            desc='Three pairs differ only in whether a separate file update is requested. X and Y run the same direct policy. Y adds this sentence to the system text. '+read(OUT/'scope/protocol.json')['guide']
            limit='Designed after all policies edited the source in project 19. Each pair should succeed both ways. Count unrequested changes and missed saves separately.'
            names=[('Original guidance','Original','#315d8d'),('Source and destination rule','Rule','#067569')]
        labels={a:dict(name=n,short=s,color=c)for a,(n,s,c)in zip(arms,names)}
        sets[mode]=dict(tasks=series,arms=labels,title='Three policies on the same work' if m else 'Can Qwen report without editing the source?'if mode=='scope'else 'Can Qwen stop without missing a lead?',desc=desc,limit=limit,groups=group_labels,first=next((k for k,t in series.items() if 'different'in t['groups']),next(iter(series))))
    if scope:sets['scope']['regression']=read(OUT/'scope/replay-results.json')
    return sets
def build():
    data=pack(read(OUT/'results.json'),[read(OUT/('block-'+str(i)+'.json'))for i in range(6)],read(OUT/'progress/results.json'), read(OUT/'progress/data.json'),read(OUT/'scope/results.json'),read(OUT/'scope/data.json'))
    page=(H/'explorer21.html').read_text('utf8').replace('__DATA__',enc(data).decode('utf-8').replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026'))
    (OUT/'explorer.html').write_bytes(page.encode('utf8'))
def verify(path):
    from playwright.sync_api import sync_playwright
    small=[];errors=[];external=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            page=b.new_page();page.set_default_timeout(4200);page.on('pageerror',lambda exc:errors.append(str(exc)))
            page.on('request',lambda req:external.append(req.url)if not req.url.startswith('file:')else None)
            for width in (1440,390):
                page.set_viewport_size(dict(width=width,height=900))
                page.goto(path.resolve().as_uri())
                assert page.locator('.row').count()==24 and page.locator('.lead').count()==3
                def check_width():
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                check_width()
                page.fill('#search','Violet Tern')
                assert page.locator('.row').count()==1
                page.locator('.row').click();assert page.locator('#cards article').count()==3
                page.locator('#cards details summary').first.click()
                check_width();page.locator('#close').click()
                page.fill('#search','')
                page.select_option('#metric','relaxed');page.select_option('#subset','analytical')
                assert page.locator('.row').count()==12
                page.click('#followTab')
                assert page.locator('.row').count()==6 and page.locator('.lead').count()==2
                page.select_option('#subset','Delayed match')
                assert page.locator('.row').count()==2
                page.locator('.row').last.click();check_width()
                page.click('#scopeTab');assert page.locator('.row').count()==6
                page.select_option('#subset','Save');assert page.locator('.row').count()==3
                page.locator('.row').first.click();check_width()
                page.click('#mainTab')
                assert page.locator('.row').count()==24
                small.append(width)
        finally:b.close()
    assert not errors and not external,(errors,external)
    return dict(widths=small,verified=True,remote_requests=len(external),script_errors=len(errors),sha256=sha(path))
if __name__=='__main__':
    build();proof=verify(OUT/'explorer.html');save(OUT/'ui-check.json',proof);print(proof)
