"""Offline viewer of synthetic evidence and action counts."""
from base28 import *
def build():
    ex=read(OUT/'test-inputs.json');subjects=ex['subjects'];grading=read(OUT/'results.json')
    tags=['r3','upper','r4'];by={}
    for t in tags:
        data=collections.defaultdict(dict)
        for j in range(3):
            for v in read(OUT/f'transfer/{j}{t}.json')['rows']:
                caption={'target-first':'Right source first','target-last':'Right source last','lookup':'Lookup','change':'New request','retention':'Direct reply'}[v['mode']]
                data[v['id']][v['mode']]=dict(answer=v['answer'],immediate=v['direct'],exact=v['exact'],flexible=v['meaning'],correct_first=v['first_right'],
                     wall=v['seconds'],caption=caption,ops=v['actions'],stop=v['stop'])
        by[t]=data
    pages={}
    def group(k,title,note,measures,arms=tags):
        pages[k]=dict(title=title,note=note,metrics=measures.split(),tags=arms,rows=[])
        return pages[k]['rows']
    a=group('pair','Can Qwen keep the right record?', 'Both sources have already been returned by tools. The user asks for just one value. Each case must pass twice, once with the authoritative source first and once with it last. Tools remain available.','immediate exact flexible stability')
    b=group('lookup','Where does it look first?', 'Start from only the user request. The local and public tools return separate records. Each request allows at most three model rounds. An answer must be backed by a record that Qwen actually obtained.','exact correct_first flexible')
    c=group('change','When the user changes the source','16 lookup sessions continue into a new request. Switch between scoring the follow-up alone and both turns.','exact both flexible')
    for k,y in subjects.items():
        j=y['target'];which=['Local project','Public listing']
        for group0,modes in [(a,['target-first','target-last']),(b,['lookup']),(c,['lookup','change'])]:
            if group0 is c and not y['switch']:continue
            ix=1-j if group0 is c else j
            prompt=y['subject']+'. '+y['prompts'][j]+' Give just the value.'
            if group0 is c:prompt+='\nThen — '+y['prompts'][ix]
            group0.append(dict(name=y['subject'],id=k,topic=y['topic'],prompt=prompt,key=which[ix]+' · '+y['values'][ix],evidence=y['records'],variants={t:[by[t][k][d]for d in modes]for t in tags}))
    cross=group('menu','What if the same tools move?', 'Each user question has four versions. The two records and the two tool declarations independently swap places. The first comparison requires a correct immediate reply in all four, including the two original runs. The other choices count the two tests for a particular menu order.','immediate menu_first menu_last')
    flip={t:{(z['id'],z['mode']):z for z in read(OUT/f'menu/{t}.json')['rows'][:192]}for t in tags}
    for k,y in subjects.items():
        variants={};j=y['target'];first=y['tools'][0]['function']['name']==['search_notes','search_sources'][j]
        for t in tags:
            v=[]
            for nf in [True,False]:
                for mode in ['target-first','target-last']:
                    alt=flip[t][k,mode]
                    row=dict(by[t][k][mode])if first==nf else dict(wall=alt['seconds'],answer=alt['answer'],immediate=alt['direct'],ops=alt['actions'],stop=alt['stop'])
                    row['caption']='Tool '+('first'if nf else 'second')+' · record '+mode.split('-')[1]
                    v.append(row)
            variants[t]=v
        cross.append(dict(name=y['subject'],id=k,topic=y['topic'],prompt=y['subject']+'. '+y['prompts'][j]+' Give just the value.',
              key='Correct source · '+['Project folder','Public bulletin'][j]+' · '+y['values'][j],evidence=y['records'],variants=variants))
    a=group('retention','Sixteen unrelated questions','Historical formatting checks from the previous study. These are retention checks and not a fresh measure of general ability.','exact flexible')
    for m in ex['retention']:
        k=m['id'];a.append(dict(name=k+' · '+m['question'][:24]+'…',id=k,topic='Unaided',prompt=m['question'],key='Expected · '+m['target'],evidence=[],variants={t:[by[t][k]['retention']]for t in tags}))
    a=group('specific','What actually happened?', '16 counterexamples. A reservation, forecast or plan stays the same, but evidence of what actually happened is present in one version and missing in the other. Require both responses.','both flexible')
    puzzle=read(OUT/'ambiguity-plan.json')['cases']
    data={t:{r['id']:r for r in read(OUT/f'ambiguity/{t}.json')['rows']}for t in tags}
    for i in range(16):
        cases=sorted(puzzle[2*i:2*i+2],key=lambda x:-x['known'])
        variants={}
        for t in tags:
            arr=[]
            for q in cases:
                row=data[t][q['id']]
                arr.append(dict(wall=row['seconds'],caption='Confirmed'if q['known']else 'Unconfirmed',answer=row['answer'],exact=row['exact'],flexible=row['meaning'],ops=[],stop=row['stop']))
            variants[t]=arr
        a.append(dict(id=str(i),name=cases[0]['subject'],prompt=cases[0]['prompt']+'\n\n'+cases[1]['prompt'],key='Known · '+cases[0]['values'][0]+'    Missing · UNKNOWN',evidence=cases,topic='Proof',variants=variants))
    high=['base','r3','r4'];a=group('high','From a plan to an executed action','Ten Extra High streaming requests. Eight require an operation and two need a direct answer. Compare the first call, inclusion in the first batch and the exact minimum action set. No second model answer is scored here.','success group_ok only_required',high)
    per={t:read(OUT/f'stream/{t}.json')['rows']for t in high}
    for i,q in enumerate(read(OUT/'stream-plan.json')['rows']):
        v={}
        for t in high:
            z=per[t][i];assert z['id']==q['id']
            f=z['thinking'];p=z['parser']
            note=f"{f['intent']} planning phrases · {f['max_repeats']}× most frequent eight-word span · {p['draft_open']} draft tags · {p['visible_open']} visible tags. Repetition alone never fails the task."
            result='Accepted calls · '+str(len(z['ops']))+'\\nReasoning section closed · '+('yes'if p['closed']else 'no')+'\\nFirst tool delta · '+(f"{z['decision_s']:.1f} s"if z['decision_s']is not None else 'none')
            scores=read(OUT/'signals.json')['counts'][t]['rows'][q['id']]
            v[t]=[dict(success=z['success'],group_ok=scores['group_ok'],only_required=scores['only_required'],caption='First decision',wall=z['seconds'],stop=z['stop'],ops=z['ops'],more=note,answer=result.replace('\\n','\n'))]
        a.append(dict(id=q['id'],name=q['subject'],topic=q['group'],prompt=q['prompt'],key=('Local search'if q['target']==0 else'Public search')if q['must_act']else'Answer from the question',evidence=q['records'],variants=v))
    a=group('response','Can a fresh attempt recover the task?', 'The first ten cases repeat the earlier probes. The final eight add six lookups and two direct controls. A second attempt is eligible only after a normal empty or malformed ending with no action issued in our read-only simulator. Direct answers after tool use are scored only on recovery. Times include an additional attempt only when eligible.','high effect direct any_high any_direct min_high min_direct',high)
    ht=read(OUT/'handoff-results.json')['arms']
    h={t:read(OUT/f'handoff/{t}.json')['rows']for t in high}
    for i,job in enumerate(read(OUT/'handoff-plan.json')['jobs']):
        samples={}
        for t in high:
            record=h[t][i];v=ht[t]['items'][job['id']];u=record['high'];y=record['direct']
            info=('Empty response' if u['empty_handoff']else 'Tool markup without dispatch' if not u['ops']and u['visible']['tool_markup']else 'No tool call'if not u['ops']else str(len(u['ops']))+' tool calls')
            if y['rescue']:info+='\nFresh answer · '+(y['answer']or 'none')+'\nSupported · '+('yes'if y['delivered']else 'no')
            extra='Direct operations · '+(', '.join(z['name']for z in y['ops'])or 'none')+' · '+format(y['seconds'],'.1f')+' s'
            samples[t]=[dict(v,caption='Extra High and recovery'if y['rescue']else'Extra High',answer=info,ops=u['ops'],stop=u['stop'],more=extra,wall=u['seconds']+(y['seconds']if y['rescue']else 0))]
        a.append(dict(id=job['id'],name=job['subject'],topic='Repeated'if i<10 else 'Fresh',prompt=job['prompt'],key=('Project' if not job['target']else 'Public')+' record · '+job['values'][job['target']]if job['must_act']else 'Given · '+job['values'][job['target']],evidence=job['records'],variants=samples))
    a=group('desktop','Native Desktop at Extra High','Five previously studied tasks with real temporary files, agent permissions and synthetic source tools. No personal data or changes to the live app.','grade',['r3','r4'])
    tasks=read(OUT/'app-plan.json')['projects'];data=read(OUT/'app-results.json')
    for i,(key,task) in enumerate(tasks.items()):
        v={}
        for tag,letter in [('r3','J'),('r4','K')]:
            q=data[key+letter]
            v[tag]=[dict(grade=q['grade'],wall=q['wall'],caption='Extra High',answer=q['answer'],ops=q['tools'],stop=q['stop'],more='Changed files · '+str(q['effects']))]
        a.append(dict(id=key,name=['Registration','Bus stop','Family pass','Cabinet','Product edit'][i],topic='Desktop',prompt=task['prompts'][0],key='Agent outcome including evidence and scope',evidence=task,variants=v))
    info=grading['differences']['r3_r4_both_direct'];lo,hi=info['interval']
    text=f"R4 gained {len(info['gain'])} subjects and lost {len(info['loss'])} against R3. Descriptive paired 95% range {lo*100:+.1f} to {hi*100:+.1f} points."
    trials={n:v['rows']for n,v in read(OUT/'teacher-results.json')['trials'].items()}
    for t in ['r3','r4']:trials[t]=read(OUT/f'overlap/{t}.json')['rows']
    payload=dict(groups=pages,primary=text,edge=read(OUT/'edge-results.json')['example'],fit=read(OUT/'fit.json'),patch=read(OUT/'patch-stats.json')['summary'],parser=read(OUT/'parser.json'),teachers=trials,lessons=read(OUT/'lesson-bank.json')['jobs'])
    body=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    css="""#case{white-space:pre-wrap}#detail,#teachers,#mechanism{margin-bottom:1.6em}#learning{--cols:2}#closer{--cols:3}#judges{--cols:3}
.measure{display:grid;align-items:center;gap:.8em;grid-template-columns:170px minmax(0,1fr) 80px;padding:.42em 0;font-variant-numeric:tabular-nums}
.measure .track{height:10px;margin:0}.cards .measure{grid-template-columns:38px minmax(0,1fr) 86px}
#swap{padding:14px;background:white;border:1px solid #cad8d6;border-radius:9px}#picked{margin-top:16px}
@media(max-width:800px){#closer,#judges,#learning{--cols:1}#leaders{grid-template-columns:repeat(var(--cols),minmax(0,1fr));gap:5px}.lead{padding:8px}.lead h3{font-size:13px}.stats{font-size:12px}.kpi{font-size:25px}
.row .status{display:block;width:max-content}.grid{gap:4px}.ctrl label{width:100%}.matrix .grid:first-child{padding:9px;font-size:12px}.measure{grid-template-columns:122px minmax(0,1fr) 60px;font-size:13px}}
"""
    top=(P/'qop22/header22.html').read_text('utf8').replace('What changed Qwen’s decisions?','R4 · Evidence and actions').replace('</style>',css+'</style>')
    (OUT/'explorer.html').write_bytes((top+(H/'inspect28.html').read_text('utf8').replace('__DATA__',body)).encode())
def check(path):
    from playwright.sync_api import sync_playwright
    network=[];errors=[]
    with sync_playwright()as run:
        browser=run.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            v=browser.new_page();v.set_default_timeout(5000)
            v.on('pageerror',lambda err:errors.append(str(err)))
            v.on('request',lambda x:network.append(x.url)if not x.url.startswith('file:')else None)
            for width in (1440,390):
                v.set_viewport_size(dict(width=width,height=845));v.goto(path.as_uri())
                for name,count in [('pair',64),('menu',64),('lookup',64),('change',16),('specific',16),('retention',16),('high',10),('response',18),('desktop',5)]:
                    v.click('#nav-'+name);assert v.locator('.row').count()==count
                    v.locator('.row').last.click();assert v.locator('#replies article').count()==(2 if name=='desktop'else 3)
                    v.locator('#detail summary').first.click()
                    assert v.evaluate('document.documentElement.scrollWidth<=innerWidth'),(name,width)
                    v.click('#back');v.select_option('#filter','different');v.select_option('#filter','all')
                    if name not in ['high','desktop']:v.select_option('#metric',index=1)
                    if count==64:v.select_option('#topic',index=1);assert v.locator('.row').count()==8
                v.click('#nav-internal');v.select_option('#query','a041');assert v.locator('#closer article').count()==3;v.select_option('#fixture','text')
                assert 'no draft forwarded'in v.locator('#parser').inner_text()
                assert v.evaluate('document.documentElement.scrollWidth<=innerWidth')
                v.click('#nav-teacher');v.select_option('#pool','missing');v.select_option('#grade','clean');v.select_option('#question',index=77)
                assert v.locator('#judges article').count()==6 and v.evaluate('document.documentElement.scrollWidth<=innerWidth')
        finally:browser.close()
    assert not errors and not network,(errors,network)
    return dict(sha256=sha(path),widths=[1440,390],errors=0,network=0)
if __name__=='__main__':
    build();receipt=check(OUT/'explorer.html');save(OUT/'ui.json',receipt);print(receipt)
