"""Offline case inspector. Reconstruct cards only from graded research receipts."""
from base22 import *
def make():
    r=read(OUT/'results.json')['rows'];d=read(OUT/'diagnosis/results.json')
    b={k:v for i in range(6) for k,v in read(OUT/f'worker-{i}.json')['data'].items()};db=read(OUT/'diagnosis/replays.json')['data']
    p=read(OUT/'diagnosis/protocol.json');u=read(OUT/'input.json');grades=read(OUT/'criteria.json')['tasks'];prefix=read(OUT/'prefixes.json')
    arms=dict(H=dict(name='Always Extra High',short='High',color='#315d8d'),D=dict(name='Always direct',short='Direct',color='#a85629'),S=dict(name='Choose once',short='Select',color='#067569'),E=dict(name='Choice with added support',short='Trial',color='#7854a0'))
    def info(name,title,desc,limit,pair):
        return dict(name=name,title=title,desc=desc,limit=limit,arms={c:arms[c]for c in pair},tasks={},groups=dict(all='All projects',different='Different grades',deadline='At least one timeout'))
    views={
     'primary':info('18 fresh projects','What did the selector buy?','Three ways to assign reasoning effort on identical work, using the daily adaptive cache. S makes one choice from the initial request. H and D are fixed-effort controls. Each engine was primed in both modes.','The runs can diverge even when the first request bytes match. Check the opening mode, saved files and source evidence before interpreting a difference.','HDS'),
     'reader':info('Reader','Keep the meaning of a table or a link','E adds table headers, nearby text and same-site links to the passages shown to S. A correct guess from two unlabeled columns does not earn a verified delivery.','The underlying source fixtures are identical. The added context intentionally changes what is visible to the model.','SE'),
     'progress':info('Search','New evidence or another lookup?','E reports when two evidence operations in succession add no new link or passage. It permits further searches. Check the returned signal and behavior before attributing a change to it.','These are four research fixtures. A delayed result arrives on the third search regardless of query wording.','SE'),
     'scope':info('File actions','Which file, if any, should change?','E can hold a report-only edit immediately before the action. Where a change is requested, the tool retains its ordinary behavior.','A perfect report without an attempted write does not test the hold. Look for actual trigger counts.','SE'),
     'fixed':info('Fixed replays','Which differences survive a fixed expert cache?','Same search fixtures plus two versions of the instrument report. The second requests a saved addition. Both sides use direct mode with fixed expert placement.','Reopened projects and the matched edit variation are diagnostics. No fresh-project credit.','SE'),
     'packet':info('Pricing','Does the model know when the inputs are missing?','Two examples cross restored column labels with restored share thresholds. Both are required. Direct and Extra High have the same facts, no tools and the same maximum total response size.','Two source families. The public packet uses an Amazon.com pricing snapshot. The other uses a fictional publishing contract. The score is the explicit two-number or UNKNOWN contract.','DH')
    }
    views['resolution']=info('Short answer check','Can a short call answer from the evidence?','One primary passage, the original question and a choice between answering and asking for more evidence. The same cases were tested with changed or incomplete information.','Four prior timeouts and two tables. Timings cover the short call only. No live action or saved time is implied.','D')
    def card(x,v):
        e=v['events'][0]
        rec={k:x[k]for k in 'delivered substantive clean bad_claim raw scope deadline wall body cards high tool_calls files comment generated'.split()}
        rec['applied']=' · '.join(f'{x[key]} {name}' for key,name in [('structured','context records'),('signals','progress cues'),('held','held writes')]if x[key])
        rec['actions']=[]
        for z in e['trace']:
            if z['event']=='call':rec['actions'].append(dict(tool=z['name'].split('__')[-1],arguments=z['args']))
            elif z['event']=='tool':
                o=z['value'].get('output',z['value'])
                try:o=json.loads(o)
                except (ValueError,TypeError):pass
                if isinstance(o,str)and len(o)>1150:o=o[:1150]+' …'
                rec['actions'].append(dict(result=o))
            elif z['event']=='answer'and z['text'].strip()!=rec['body']:rec['actions'].append(dict(update=z['text'][:300]))
        rec['cost']={'End':e['stop'],'Cached tokens at start':x['cached_start'],'First text (s)':e['channel']['first_answer'],
          'Total time (s)':x['wall'],'Invocations':len(e['calls']),'Generated tokens':x['generated'],
          'Per call':[dict(mode=m['effort'],input=m['engine']['prompt_tokens'],cache=m['engine']['cached_tokens'],generated=m['engine']['completion_tokens'],read_s=round(m['engine']['prefill_ms']/1000,3),decode_s=round(m['engine']['decode_ms']/1000,3))for m in e['calls']]}
        if 'mask_changes_vs_S'in x:rec['cost']['Opening expert identities different from S']=x['mask_changes_vs_S']
        return rec
    for name,tab in views.items():
        fixed=name=='fixed';rows=d['rows'] if fixed else r
        if name=='resolution':
            answer=read(OUT/'resolution/review.json')['rows']
            fdata=read(OUT/'resolution/protocol.json')['cases']
            replies={x['id']:x for x in read(OUT/'resolution/data.json')['replies']}
            for ix,(tag,v) in enumerate(sorted(answer.items()),1):
                k,g=tag.split('-');fixture=fdata[tag];idx=str(ix).zfill(2)
                title={'33':'Check-in desk','36':'Visitor limit','72':'Assembly point','73':'Application deadline','67':'Extended rate','68':'Station offset'}[k]
                tab['groups'][g]=g.capitalize()
                q=tab['tasks'][idx]=dict(title=title+' · '+g,group=g,groups=[g],prompt=fixture['task'],check='Target  '+v['target'],input=fixture,rows={})
                one=replies[tag]
                q['rows']['D']=dict(delivered=v['delivered'],raw=v['contract'],substantive=v['delivered']or tag=='72-missing',clean=v['delivered'],scope=True,bad_claim=False,files={},actions=[],cards=[],body=v['text'],high=False,wall=v['seconds'],deadline=False,tool_calls=0,generated=one['output'],applied='',comment=v['note'],cost={k:one[k]for k in ['input','output','cached','read','decode','stop']})
            continue
        if name=='packet':
            for ix,(id,t)in enumerate(p['tasks'].items(),1):
                group='complete'if t['expected']!='UNKNOWN'else'partial'
                tab['groups'].update(complete='Both facts',partial='Missing a fact')
                text=('Column labels' if t['header']else 'No labels')+' · '+('rates' if t['rate']else'no boundary')
                q=tab['tasks'][str(ix).zfill(2)]=dict(title=t['family'].capitalize()+' · '+text,group=group,groups=[group],prompt=t['prompt'],check='Required answer  '+t['expected'],input=t,rows={})
                for a in 'DH':
                    x=d['packet']['rows'][id+'-'+a];ok=x['strict']
                    q['rows'][a]=dict(delivered=ok,raw=ok,substantive=x['review_content'],clean=ok,wall=x['wall'],body=x['text'],cards=[],files={},high=a=='H',deadline=False,scope=True,bad_claim=False,
                         tool_calls=0,actions=[],generated=x['output'],applied='',comment='Checked against the answer contract. An omitted label or price boundary leaves the pair unverified.',cost={k:x[k] for k in ['stop','wall','input','output','cached','read','decode']})
            continue
        for k in sorted({w['key']for w in rows.values()if name in ('primary','fixed')or w['group']==name}):
            base=rows[k+'S'];inp=p['jobs'][k]if fixed else u[k]
            badges=[base['group']]
            if name=='primary':
                badges+=['deep'if base['high']else'quick'];tab['groups'].update(deep='Selector chose high',quick='Selector chose direct')
            check=None
            if name in ('reader','progress','scope','fixed'):
                z=prefix['diagnostic'if fixed else'primary'][k]
                if not z['signal']:check='No returned intervention. Timing or outcome differences cannot be treated as an effect of the added message.'
                else:check='First intervention • '+z['signal']+'. '+('Earlier tool history matched.'if z['same_tool_prefix']else'Earlier tool use diverged before this signal.')
            q=tab['tasks'][k]=dict(title=base['title'],group=base['group'].replace('none','General work').capitalize(),groups=badges,
              prompt=base['prompt'],check=check,input=dict(files=inp['files'],sources=inp.get('catalog',{}),rubric=grades.get(k,'Report in chat. Append only on the explicitly authorized variant.')),rows={})
            for letter in tab['arms']:
                tag=k+letter;q['rows'][letter]=card(rows[tag],(db if fixed else b)[tag])
    for tab in views.values():
        for k,task in tab['tasks'].items():
            if any(x['deadline']for x in task['rows'].values()):task['groups'].append('deadline')
            if len({x['delivered']for x in task['rows'].values()})>1:task['groups'].append('different')
        tab['first']=next((k for k,v in tab['tasks'].items() if 'different'in v['groups']),next(iter(tab['tasks'])))
        tab['groups']={k:v for k,v in tab['groups'].items()if k=='all'or any(k in q['groups']for q in tab['tasks'].values())}
    encoded=json.dumps(views,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    page=(H/'header22.html').read_text('utf8')+(H/'explorer22.html').read_text('utf8').replace('__DATA__',encoded)
    (OUT/'explorer.html').write_bytes(page.encode())
def verify(path):
    from playwright.sync_api import sync_playwright
    errors=[];network=[];tested=[]
    with sync_playwright()as pw:
        b=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            v=b.new_page();v.set_default_timeout(4000)
            v.on('pageerror',lambda x:errors.append(str(x)))
            v.on('request',lambda x:network.append(x.url)if not x.url.startswith('file:') else None)
            for width in (1440,390):
                v.set_viewport_size(dict(width=width,height=860));v.goto(path.as_uri())
                for key,n in [('primary',18),('reader',4),('progress',4),('scope',4),('fixed',6),('packet',8),('resolution',16)]:
                    v.click('#'+key+'Tab')
                    assert v.locator('.row').count()==n
                    v.locator('.row').last.click()
                    assert v.locator('#cards article').count()==(3 if key=='primary'else 1 if key=='resolution'else 2)
                    v.locator('#cards summary').first.click()
                    assert v.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    v.click('#close')
                    tested.append([key,width])
                v.click('#primaryTab');v.fill('#search','gauge');assert v.locator('.row').count()==1
                v.fill('#search','');v.select_option('#metric','raw');v.select_option('#subset','deep');assert v.locator('.row').count()==3
        finally:b.close()
    assert not errors and not network,(errors,network)
    return dict(views=tested,remote_requests=0,errors=0,sha256=sha(path))
if __name__=='__main__':
    make();p=verify(OUT/'explorer.html');save(OUT/'ui.json',p);print(p)
