"""Purpose-built pairs. Each pair varies a decisive source, scope, requirement or observation.
Use only these synthetic interactions for development. No reserved tasks or personal transcripts."""
from base26 import *
def spec(name,meaning,arg):
    return dict(type='function',function=dict(name=name,description=meaning,parameters=dict(type='object',properties={arg:dict(type='string')},required=[arg])))
OPS={
 'search_sources':('Find published pages online. Returns titles and links.','query'),
 'search_notes':('Search records in the private project folder. No network.','query'),
 'read_source':('Open a public page using its full URL.','url'),
 'read_file':('Read a file from this workspace.','path'),
 'web_search':('Look up public pages by keywords.','query'),
 'web_fetch':('Fetch the contents of one known public URL.','url'),
 'mcp__local_workbench__search_sources':('Find public listings by topic on the web.','query'),
 'mcp__local_notes__search_notes':('Find saved notes in this local workspace.','query')}
def tools(names):return [spec(n,*OPS[n])for n in names.split()]
def pair(name,arg,content):
    return [dict(role='assistant',content='',tool_calls=[dict(id='r',type='function',function=dict(name=name,arguments=json.dumps({OPS[name][1]:arg})))]),
       dict(role='tool',tool_call_id='r',content=content)]
def user(msg):return [dict(role='user',content=msg)]
def assets(dev=False):
    tasks=[]
    nouns=['Marlin pottery fair','Copper boat hire','Moonlight concert','Cedar lecture','Birch dance','Swift craft sale','Poppy park ride','Harp bus','Sail trunk sale','Maple tour','Hazel run','Bee film show','Flint play','Harbor train','Cliff studio','Star bird walk']if not dev else ['Gable mill','Lute orchestra','Crest telescope club','Quartz campsite']
    claim=['The ticket costs $14.','The starting point is gate C.','The check-in hour is 18:40.','The limit is 76.']
    questions=['price of a ticket','starting point','check-in time','capacity limit']
    count=0
    def make(family,n,opts,messages,labels,positive,prefix='',action=''):
        nonlocal count
        count+=1;opts=opts.split()
        if n%2:opts.reverse()
        rec=dict(family=family,id=('d'if dev else't')+family+f'{n:02d}'+str(int(positive)),pair=family+str(n),messages=messages,
                 tools=tools(' '.join(opts)),labels=labels if positive else labels[::-1],positive=positive,
                 prefix=prefix,expected=action,objective='choice'if prefix else 'call')
        tasks.append(rec)
    for j,noun in enumerate(nouns):
        q=questions[j%4];fact=claim[j%4];url='https://example.test/ref/'+str(100+j+300*int(dev))
        name='search_sources'if j%2==0 else 'web_search'
        op='read_source'if j%2==0 else 'web_fetch'
        tools0=name+' '+op+(' search_notes'if j%3==0 else'')
        intro=(f'What is the {q} for {noun}? Please include the URL.' if not dev else f'I need the {q} at {noun} for a client. Send the link too.')
        for fresh in (False,True):
            # A follow-up call is needed for an unresolved explicit reference. A mere alias or optional lead should not prolong the turn.
            condition=('Current official notice. '+fact)if not fresh else ('This is an old notice. '+fact+' For the new season see '+url+'/revision')
            if dev:condition=('Final listing. '+fact+' No further changes.')if not fresh else 'For this event the binding terms are at '+url+'/final. This draft is withdrawn.'
            lead=[' An older calendar might help you find it.',' They also go by Little Hall.',' Maybe a site map would help.',' The front office may have details.'][j%4]if not dev else ' I found a similar name in an old directory.'
            messages=user(intro+lead)+pair(op,url,noun+'. '+condition+'\nSource '+url)
            if j%3 or dev:messages+=pair(name,noun+' details',json.dumps({'results':[{'title':noun,'url':url}]}))
            make('evidence',j,tools0,messages,['<tool_call>','The'],fresh,action=op if fresh else'answer')
            # Demand changes between the actual user request and a convenient lookup.
            msg=(f'Check the current online program for the {q} at {noun}.'if fresh else f'Rewrite this as one short sentence for the {noun} flyer. {fact}')
            if dev:msg=(f'Can you confirm the latest {q} of {noun} with a published link?'if fresh else f'From this excerpt alone, extract the {q} at {noun}. {fact}')
            make('intent',j,tools0,user(msg),['<tool_call>','The'],fresh,action=name if fresh else'answer')
            # The same supplied record sometimes licenses a stop, sometimes a read.
            cue=(f'The current {q} is in the official notice. Look up the current value.'if fresh else f'Report whether this archived notice alone establishes the new {q}. Use only the supplied record.')
            if dev:cue='Locate the latest terms via this listed link.'if fresh else'Just summarize the archived terms in one sentence.'
            msgs=user(noun+'. '+cue)+pair(op,url,'Archived notice. '+fact+' Changed this year. Current terms at '+url+'/now')
            make('boundary',j,tools0,msgs,['<tool_call>','The'],fresh,action=op if fresh else'answer')
            # Inside a real tool call, before the choice of two functions sharing a token prefix.
            public,local='search_sources','search_notes'
            pre='<tool_call>\n<function=search';labels=['_sources','_notes']
            if j%2:
                public,local='mcp__local_workbench__search_sources','mcp__local_notes__search_notes'
                pre='<tool_call>\n<function=mcp__local';labels=['_work','_notes']
            query=[f'What is the {q} for {noun} in our private notes?',f'What is the {q} for {noun} in the latest official listing?'][int(fresh)]
            if j%4>=2:query=[f'Find my saved draft of the public program for {noun} on this machine.',f'Which organizer is currently listed on the {noun} website?'][int(fresh)]
            if dev:query=[f'Check the handover we wrote for {noun}. I need our recorded {q}.',f'I need a current citation for {noun}. Who is advertising it online?'][int(fresh)]
            make('scope',j,public+' '+local,user(query),labels,fresh,pre,public if fresh else local)
            # A provided address and a search lead are different starting states.
            query=f'Check the {q} at {noun}. '+ ('Use the notice at '+url if fresh else 'Find the official page and give a link.')
            if dev: query=('Read '+url+' for '+noun+' and tell me the current terms.'if fresh else 'What public site has the new terms for '+noun+'?')
            make('address',j,'web_search web_fetch',user(query),['_fetch','_search'],fresh,'<tool_call>\n<function=web','web_fetch'if fresh else'web_search')
    assert len(tasks)==len(nouns)*10
    assert len(set(r['id']for r in tasks))==count
    assert len(set(enc([r['messages'],r['tools'],r['prefix']])for r in tasks))==count
    return tasks
def check(rows):
    import server19 as st
    def tokens(t):return st.api(st.PUBLIC,'/tokenize',dict(content=t,add_special=False))['tokens']
    checked={}
    for row in rows:
        if row['prefix']:
            identifier=row['expected']
            if identifier not in checked:
                full=tokens('<tool_call>\n<function='+identifier+'>')
                prior=tokens(row['prefix'])
                tok=tokens(row['labels'][0])
                assert len(tok)==1 and full[:len(prior)+1]==prior+tok,(identifier,full,prior,tok)
                checked[identifier]=dict(ids=full,prefix=prior,label=tok[0])
        else:assert row['positive']==(row['expected']!='answer')
    return checked
def plan():
    train,dev=assets(),assets(True)
    for a in [train,dev]:
        for v in a:
            for t in v['messages']:
                if t['role']=='tool':assert t['content']
    tokens=check(train)
    assert not set(enc(x['messages'])for x in train)&set(enc(x['messages'])for x in dev)
    freeze(OUT/'learning.json',dict(train=train,dev=dev,tokenization=tokens))
    freeze(OUT/'plan.json',dict(reader=sha(EXE),lineage=sha(OUT/'lineage.json'),data=sha(OUT/'learning.json'),script=sha(H/'data26.py'),
        aim='Train native Q8 projections across 12 blocks on actual tool syntax and next decisions. Paired contrast between a call and a normal response or the divergent token between two tool names. Frozen routing. No daily deployment. Choose among scale variants only on development. Verify live free generation separately with no prefix cue or forced tool use. Reserve stays closed.',
        scope='160 training positions in 80 matched contrasts. Forty positions for development inside the same five decision families. No claims of generalization from these. Synthetic examples are not human preference data.'))
def learn():
    import native26 as n
    plan()
    with n.st.reserve('features')as folder:
        for key in ['train','dev']:
            rows=read(OUT/'learning.json')[key]
            y=n.capture(folder,key,rows,features=True)
            n.check_taps(y)
            save(OUT/(key+'-capture.json'),dict(receipt=read(y/'receipt.json'),logits=n.lab16.load(y)))
if __name__=='__main__':
    if '--live'in sys.argv:learn()
    else:plan()
