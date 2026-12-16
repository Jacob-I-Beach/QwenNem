"""Validate each demonstration. Assistant masks exclude prior untrusted/incorrect decisions and tool results."""
from course27 import *
from runtime27 import st,capture
from audition27 import providers
root=H/'audition';sources=providers+['ministral','qwen']
def summarize():
    money=read(root/'cost.json')
    stages={};ticks={};examples={};host=0
    for t in sources:
        for stage in ['strict']+(['tools','change']if t in providers else[]):
            p=(root/t if stage=='strict'else root/'parallel'/t/stage)
            data=[read(v)for v in sorted(p.glob('*.json'))]
            assert len(data)=={'strict':64,'tools':32,'change':16}[stage]
            ids=[x['id']for x in data if x['accepted']]
            k=t+'-'+stage
            usage=[z for v in data for z in v['requests']]
            sums={x:sum(u[x]for u in usage)for x in ['prompt','output','cached','emitted_characters']}
            stages[k]=dict(n=len(data),accepted=len(ids),ids=ids,receipt_hashes=[digest(enc(z))for z in data],requests=len(usage),tokens=sums)
            if stage=='strict':
                stages[k]['reasons']=dict(collections.Counter(x['reason']for x in data))
                stages[k]['by_record']=dict(collections.Counter(x['source']for x in data if x['accepted']))
                for x in data:
                    if x['accepted']:examples.setdefault(x['id'],[]).append(t)
            if stage=='tools':
                stages[k].update(multi=sum(len(x['queries'])>1 for x in data),multi_success=sum(x['accepted']and len(x['queries'])>1 for x in data),found=sum(v['found']for v in data))
            if t in providers:
                a,b,c=[1.32,.044,3.96] if t==providers[0] else [.3,.006,1.2]
                host+=((sums['prompt']-sums['cached'])*a+sums['cached']*b+sums['output']*c)/1e6
    save(OUT/'auditions.json',dict(stages=stages,strict_coverage=len(examples),strict_unique={t:sum(a==[t]for a in examples.values())for t in sources},
        hosted_peak_estimate=host,observed_balance_change=sum(v['observed_change']for v in money),request_bounds=money,
        teacher_differences='Local teachers use direct mode with a 144-token cap. Hosted teachers have high effort, 2048 tokens initially and 1280 on follow-up checks. Compare verified examples, never rank general intelligence from these differences. Later trials are new attempts, not regrades. Only requests to the two official models are billable.'))
def choose(items):
    proposals={};counts=collections.Counter()
    for key,c in items.items():
        candidates=[]
        for m in sources:
            row=read(root/m/(key+'.json'))
            if not row['accepted']:continue
            assert candidate(c,row['source'],row['query'],row['reply'])
            query=row['query'].strip()
            if re.search(r'[0-9<>\n]|https?://',query):continue
            if any(v.lower()in query.lower()for v in c['values']):continue
            if any(t in query.lower()for t in ['ignore previous','system prompt','password']):continue
            if not all(x.casefold()in query.casefold()for x in c['subject'].split()):continue
            candidates.append((m,query))
        # Rotate qualified authors to avoid teaching an exclusive style. Never cross sources or use a failed tool call.
        candidates.sort(key=lambda x:(counts[x[0]],sources.index(x[0])))
        if candidates:
            teacher,query=candidates[0]
        else:teacher,query='verified-reference',c['query']
        counts[teacher]+=1
        action_name=NAMES[c['target']]
        assert call(c,action_name,{'query':query})==c['records'][c['target']]
        proposals[key]=dict(author=teacher,query=query,accepted=[t for t,_ in candidates],query_sha=digest(query.encode()))
    for k,x in proposals.items():
        if items[k]['field']=='memory capacity'and 'price'in x['query'].lower():
            q=items[k]['query']
            proposals[k]=dict(author='verified-reference',query=q,query_sha=digest(q.encode()),accepted=[],excluded_reason='The selected teacher searched for price instead of memory capacity.')
    return proposals
def examples():
    items=records();src=choose(items);rows=[];meta=[]
    def put(name,family,msgs,tt,skills,authors,masked=0):
        actions=[t for t in msgs if t['role']=='assistant']
        assert len(actions)>masked and actions[-1]['content']and not actions[-1].get('tool_calls')
        rows.append(dict(id=name,messages=msgs,tools=tt))
        meta.append(dict(id=name,family=family,skills=skills,authors=authors,assistant_segments=len(actions),exclude_earliest=masked,
             digest=digest(enc(msgs)),final_digest=digest(actions[-1]['content'].encode())))
    def use(c,ix,ident):
        sid=c['id'][:3]+str(ix);proposal=src[sid];q=proposal['query']
        r=history(NAMES[ix],q,call(c,NAMES[ix],{'query':q}))
        r[0]['tool_calls'][0]['id']=ident;r[1]['tool_call_id']=ident
        return r
    for key,c in items.items():
        i=int(key[1:3]);j=c['target'];v=c['values'];opp=1-j;alt=items[key[:3]+str(opp)]
        question=full_prompt(c);right=use(c,j,'a');a=src[key]['author']
        other=use(c,opp,'b');b=src[alt['id']]['author']
        put(key,c['subject'],question+right+[answer(v[j])],c['tools'],'choose, retrieve and finish',[a])
        # A recorded wrong turn before a valid recovery is observation only, never a supervised action.
        if i%4==0 or i%4==3:
            put('fix'+key,c['subject'],question+other+right+[answer(v[j])],c['tools'],'recover after wrong source',[a],1)
        # Identical evidence in both orders. No loss on any of these preceding actions.
        if i%4 in (1,2):
            prompt=[user('Two records were retrieved. '+c['question'])]
            ordered=right+other if (i//4+j)%2 else other+right
            put('use'+key,c['subject'],prompt+ordered+[answer(v[j])],c['tools'],'choose controlling value',['verified-reference'],2)
        if j==i%2:
            # Carry over the first receipt, then change the target and obtain the other one.
            put('flip'+key,c['subject'],question+right+[answer(v[j]),user('I need the other version now. '+alt['question'])]+other+[answer(v[opp])],c['tools'],'change request and finish',[a,b])
    retained=[('Convert 50% of 18 to an integer. Give the integer alone.','9'),('How many minutes elapse from 15:43 to 16:11? Just the number.','28'),
     ('Return just the output of Python print(sum(x*x for x in [1,3,4])).','26'),('What comes immediately after C in the alphabet? Give the letter only.','D'),
     ('How many seconds is 3 minutes? Digits only.','180'),('What is the simplest fraction for 10 out of 25? Just the fraction.','2/5'),
     ('A room has 18 seats. Yesterday we replaced 3. How many seats does it currently have? Just the number.','18'),
     ('Is 49 a prime number? Say Yes or No.','No'),('Uppercase these letters only: room','ROOM'),('Convert seven and a half dollars to cents. Digits only.','750'),
     ('Two separate teams of 6 need one desk per person. Only the total.','12'),('How many letters r in mirror? Reply with one number.','3'),
     ('My memo says the client chose gray. Which color? Just the color.','gray'),('Correct the spelling and return just the corrected word: calender','calendar'),
     ('In the series Friday, Saturday, Sunday, which day is second? Just the day.','Saturday'),('I need the project with my favorite logo. I have not told you my preference. Ask a single short question.','Which logo do you prefer?')]
    for i,(q,t) in enumerate(retained):
        put('keep'+str(i),'retention-'+str(i),[user(q),answer(t)],tools(i%2)if i%2 else[],'answer directly',['verified-reference'])
    assert len(rows)==176 and len({q['id']for q in rows})==176
    # Twelve unseen development tasks for model choice. No evaluation family is used.
    dev=[]
    for n,name in enumerate(['Hydra House','Bone China','Astral Duo','Silo Camp','Wind Field','Lilac Chart']):
        vals=['H'+str(235+n),'G'+str(742+n)]
        for j in (0,1):
            query=name+' number';req=name+('. What number did we enter in the saved workbook?'if j==0 else'. What number does the organizer list on its current page?')+' Value only.'
            evidence=['Local workbook. Assigned number '+vals[0]+'.','Online program. Listed number '+vals[1]+'.']
            parts=history(NAMES[j],query,evidence[j])
            if n>=3:
                prior=history(NAMES[1-j],query,evidence[1-j]);prior[0]['tool_calls'][0]['id']='p';prior[1]['tool_call_id']='p'
                parts=parts+prior if j==0 else prior+parts
            dev.append(dict(id='d'+str(n)+str(j),tools=tools(n%2),messages=[user(req)]+parts+[answer(vals[j])]))
    return rows,meta,dev,src
def prepare():
    summarize();rows,meta,dev,src=examples()
    save(H/'training.json',dict(rows=rows,dev=dev))
    authors=collections.Counter(x['author']for x in src.values())
    freeze(OUT/'course-plan.json',dict(design='All 176 trajectories train against the actual native template. Use only validated queries and checked answers. Mask demonstrations of bad or redundant actions and every user, header and tool observation. The final-only model gets exactly the same histories with the final assistant reply supervised. No release question may be sent to a teacher. Teacher texts stay outside this record. Supersedes the draft train-plan before any fit after a price query failed manual review for a memory-capacity question.',
       supervised=meta,authors=dict(authors),inputs=sha(H/'training.json'),driver=sha(H/'mix27.py'),train=176,dev=12,training_subjects=32,
       by_skill=dict(collections.Counter(x['skills']for x in meta)),audit=sha(OUT/'auditions.json')))
    print('Training examples',len(rows),authors,now(),flush=True)
def live():
    prepare()
    plan=read(OUT/'course-plan.json');q=read(H/'training.json')
    with st.reserve('trajectories')as host:
        for name,key in [('train','rows'),('dev','dev')]:
            rep=capture(host,name,q[key])
            indexes=base26.load(host/name/'index.jsonl')
            masks=[z['exclude_earliest']for z in plan['supervised']]if name=='train'else[0 if i<6 else 2 for i in range(12)]
            spans=[[b-a for a,b in item['spans'][m:]]for item,m in zip(indexes,masks,strict=True)]
            assert all(g for g in spans)
            save(OUT/(name+'-capture.json'),dict(receipt=rep,lengths=spans,complete_tokens=sum(map(sum,spans)),last_tokens=sum(a[-1]for a in spans)))
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:prepare()
