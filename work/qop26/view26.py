"""Compact offline comparison viewer. Only synthetic statements and inspected replies are included."""
from base26 import *
def turn(x,label):
    return dict(caption=label,wall=x['wall'],stop=x['stop'],answer=x['answer'],ops=[a['name'] for a in x['actions']],actions=x['actions'])
def build():
    study=read(OUT/'summary.json')
    groups={}
    configs=dict(fixed=('Fresh responses in a fixed engine','Each variant gets the same 24 tool tasks and 12 unaided questions. The randomized direction is a magnitude control. Strict grading treats public search on a local task as a missed route. Switch to answer credit to keep a later supported recovery.'),
        adaptive=('Reversed runs with adaptive placement','The same cases run in reverse order under an engine that changes which experts are on the GPU. Treat this as an exposed replication.'),
        withdrawal=('Which updates worked together?','Eight previously seen cases. A changes attention, R changes recurrent outputs and F changes shared experts. N is the unchanged control. All is the combined edit. Choose first action or compare the final result.'),
        scope=('Local and public information','Six exploratory pairs share a subject and change the authoritative source. The second-stage combinations were chosen after observing the earlier build-ID case.'),
        desktop=('Qwen Code Desktop at Extra High','Five separately scored projects with real temporary files, simulated public sources and native permission handling. Only these trials use the Desktop agent.'))
    for section,arms in study['aggregates'].items():
        data={};bank=read(OUT/('scope-questions.json'if section=='scope'else'transfer-inputs.json'))
        items={v['id']:v for v in bank['items']};cfg=configs[section]
        for name in arms:
            for x in read(OUT/section/(name+'.json'))['rows'][1:]:
                k=x['id'];j=items[k];row=study['rows'][section][name][k]
                z=data.setdefault(k,dict(id=k,title=k,group=x['group'],request=next(t['content']for t in j['messages']if t['role']=='user'),
                    goal='Target • '+' + '.join(j['goal'])+'    First move • '+(j.get('first')or'answer'),material=j,versions={}))
                z['versions'][name]=dict(scores=dict(first=x['first_ok'],strict=x['delivered'],supported=row['supported_answer']),
                    turns=[turn(x,'Reply')],note='A public tool was called for a local task. Inspect the query and the final source separately.'if x['violation']else'')
        groups[section]=dict(title=cfg[0],intro=cfg[1],arms=list(arms),list=list(data.values()),metrics=['strict','supported','first'])
    x=read(OUT/'desktop-results.json');cfg=configs['desktop'];tasks=read(OUT/'desktop-plan.json');cases=[]
    for i,(k,task)in enumerate(tasks['items'].items()):
        versions={}
        for tag in ['noop','r2']:
            a=next(q for q in x['rows'].values()if q['task']==k and q['condition']==tag)
            versions[tag]=dict(scores=dict(strict=a['success'],handoff=a['success']or (tag=='noop'and k=='83')),
                turns=[dict(caption='Desktop',wall=a['wall'],stop=a['stop'],answer=a['answer'],ops=a['tools'])],
                note='The original answer identifies and quotes the correct announcement but omits its address.'if k=='83'and tag=='noop'else'')
        cases.append(dict(id=k,group='Extra High',title=['Registration','Bus stop','Family pass','Handover','Product choice'][i],request=task['prompts'][0],goal=tasks['required'][i],material=task,versions=versions))
    groups['desktop']=dict(title=cfg[0],intro=cfg[1],metrics=['strict','handoff'],list=cases,arms=['noop','r2'])
    sb=OUT/'breadth';res=read(sb/'summary.json');cards=read(sb/'cards.json')['cases'];data={}
    for tag in ['noop','r2']:
        for i in range(4):
            rows=read(sb/(str(i)+tag+'.json'))['rows']
            for t in range(0,len(rows),3):
                u={x['mode']:x for x in rows[t:t+3]};tool=u['tool'];idx=tool['index'];key=tool['case'];case=cards[key]
                label='public'if idx else'local'
                choice='search_sources'if idx else'search_notes'
                z=data.setdefault(key,dict(id=key,group=case['domain'],title=case['subject'],request=case['questions'][idx],
                  goal='Expected first tool • '+choice+'    Value • '+case['answers'][idx],material=case,versions={}))
                y=res['flags'][tag][key]
                z['versions'][tag]=dict(scores=dict(first=y['first'],exact=y['tool_exact'],mention=y['tool_supported'],both=y['pair_exact'],read=y['pair_mentions']),
                    turns=[turn(tool,'With tools · '+label),turn(u['local'],'Given both records · local'),turn(u['public'],'Given both records · public')])
    stats=res['differences']['first'];ci=stats['paired_bootstrap']
    groups['breadth']=dict(title='Which source does Qwen choose first?',arms=['noop','r2'],list=[data[k]for k in sorted(data)],
        metrics=['first','exact','mention','both','read'],intro='64 authored subjects across eight domains. Each version handles one lookup plus two opposing questions with both records supplied. Every subject counts once. Select a row to inspect the calls and replies.',
        primary=f"R2 gained {stats['gains']} first moves and lost {stats['losses']}. The paired 95% bootstrap range is {ci[0]*100:+.1f} to {ci[1]*100:+.1f} percentage points on this authored sample.")
    j=json.dumps(dict(groups=groups),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    css="""#responses{grid-template-columns:repeat(2,minmax(0,1fr))}.grid{grid-template-columns:minmax(120px,1.4fr) repeat(var(--cols),minmax(0,1fr))}.wide .cell{text-align:center}.wide.grid b{text-align:center}
    @media(max-width:800px){#responses{grid-template-columns:1fr}#leaders{grid-template-columns:repeat(2,minmax(0,1fr))}
    .grid{grid-template-columns:1.3fr repeat(var(--cols),minmax(0,1fr));gap:3px}.wide .grid{grid-template-columns:79px repeat(var(--cols),minmax(0,1fr));gap:1px}
    .wide .status{padding:1px 3px}.wide .grid b{font-size:10px}.wide .grid:first-child{padding:8px 6px}.ctrl label{width:100%}main{overflow-wrap:anywhere}#leaders h3{font-size:14px}.row .cell{padding:0}.row .status{padding:1px 4px}}
    """
    top=(P/'qop22/header22.html').read_text('utf8').replace('What changed Qwen’s decisions?','R2 weight trial').replace('</style>',css+'</style>')
    (OUT/'explorer.html').write_bytes((top+(H/'explore26.html').read_text('utf8').replace('__DATA__',j)).encode('utf8'))
def test(path):
    from playwright.sync_api import sync_playwright
    errors=[];network=[]
    with sync_playwright()as pw:
        b=pw.chromium.launch(channel='msedge',headless=True,args=['--disable-gpu','--disable-background-networking'])
        try:
            p=b.new_page();p.set_default_timeout(4500)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('request',lambda q:network.append(q.url)if not q.url.startswith('file:')else None)
            for w in [1440,390]:
                p.set_viewport_size(dict(width=w,height=840));p.goto(path.as_uri())
                for name,expected in [('breadth',64),('fixed',36),('withdrawal',8),('scope',12),('desktop',5),('adaptive',36)]:
                    if name=='adaptive'and not p.locator('#tab-adaptive').count():continue
                    p.click('#tab-'+name);assert p.locator('.row').count()==expected
                    p.locator('.row').last.click();p.locator('#case details summary').click()
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,name)
                    p.click('#back');p.select_option('#metric',index=1)
                    p.select_option('#subset','changes');p.select_option('#subset','all')
                    if name!='desktop':p.select_option('#group',index=1)
                    assert p.locator('.row').count()>0
                p.click('#tab-breadth')
                assert p.locator('#responses article').count()==2
        finally:b.close()
    assert not network and not errors,(network,errors)
    return dict(widths=[1440,390],external_requests=0,errors=0,sha256=sha(path))
if __name__=='__main__':
    build();record=test(OUT/'explorer.html');print(record);save(OUT/'ui.json',record)
