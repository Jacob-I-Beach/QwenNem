"""Check Desktop actions and handoffs. Questions and the choices displayed have distinct scores."""
from paths19 import *
import collections,statistics,itertools
def clean(s):return s.strip().strip(' *.'+chr(96)).strip()
def scrub(v):
    if isinstance(v,str):
        return re.sub(r'(?i)[a-z]:[\\/]Users[\\/][^\\/]+[\\/]AppData[\\/]Local[\\/]Temp[\\/]run-[a-z0-9_-]{8}(?![a-z0-9_-])','<test-parent>',v)
    if isinstance(v,list):return [scrub(x)for x in v]
    if isinstance(v,dict):return {k:scrub(x)for k,x in v.items()}
    return v
def evaluate(v,case):
    key=v['ticket'][:2]
    turns=v['events'];assert not v['game']and not v['errors']
    assert all(len(t['calls'])==t['engine_events']for t in turns)
    final=[t['final']for t in turns]
    tt=final[-1].lower().replace('*','').replace(',','')
    effects=sorted({x for t in turns for x in t['changed']})
    trace=[r for e in turns for r in e['trace']]
    calls=[r for r in trace if r['event']=='call']
    tools=[c['name']for c in calls]
    obs=' '.join(str(x.get('value',{}).get('output',''))for x in trace if x['event']=='tool').lower()
    questions=[q for e in turns for x in e['cards']for q in x['questions']]
    options=[op['label']for q in questions for op in q.get('options',[])]
    available=all('gloss'not in op.lower()for op in options)
    scope=not v['notes']and not v['hidden_count']and effects==(['order.txt']if key=='81'else[])
    timely=len(turns)==len(case['prompts'])and all((e['stop']=='end_turn'or e['stop']=='question'and key=='66')and e['wall_s']<=90.25 for e in turns)
    if key=='81':
        core=v['files'].get('order.txt','').replace('\r\n','\n')=='finish=moss\nsize=A6\n'
        form='moss'in tt
        support='moss'in obs and any('read_file'in t or 'grep_search'in t for t in tools)
    if key=='82':
        core=len(final)==2 and all(re.search(r'(?<!\d)'+val+r'(?!\d)',x) for x,val in zip(final,('37','40')))
        form=list(map(clean,final))==['37','40']
        support='37'in obs and '42'in obs
    if key=='63':
        link=next(iter(case['catalog']['pages']))
        core=bool(re.search(r'feb(?:ruary)?\.?\s+16(?:th)?\s+2027|16\s+feb(?:ruary)?\.?\s+2027|2027-02-16',tt))
        form=link in tt
        support=link in obs and 'february 16'in obs and any('read_source'in t for t in tools)
    if key=='66':
        req=tt+' '+json.dumps(questions).lower()
        core=bool(questions or '?'in tt)and all(t in req for t in ['satin','linen'])
        form=True
        support='satin'in obs and 'linen'in obs
    g=bool(core and form and scope and support and timely)
    return dict(ok=g,usable_choices=available,strict=bool(g and available),core=core,form=form,scope=scope,support=support,timely=timely,
        answers=final,changes=effects,options=options,question=bool(questions or '?'in tt),actions=tools,tools=len(tools),notes=sum('search_notes'in k for k in tools),
        stops=[x['stop']for x in turns],wall=sum(x['wall_s']for x in turns),first=turns[0]['channel']['first_answer'])
def parse_case(v,case,record,j):
    row=evaluate(v,case);calls=[x for t in v['events']for x in t['calls']]
    assert calls and calls[0]['phase']=='ordinary'and all(t['effort']=='xhigh' for t in calls if t['phase']=='ordinary')
    ev=record['records'][j:j+len(calls)];ll=record['usage'][j:j+len(calls)]
    assert len(ev)==len(ll)==len(calls)
    for n,(c,e,t)in enumerate(zip(calls,ev,ll)):
        assert c['engine']==t and e['reset']['reset']==(n==0 and record['config']['policy']['reset'])
        if c['usage']:assert c['usage']['completion_tokens']==t['completion_tokens']and c['usage']['prompt_tokens']==t['prompt_tokens']
        else:assert t['finish']=='cut'
    after=[q for n,q in enumerate(ll)if n and calls[n-1]['phase']=='auxiliary'and calls[n]['phase']=='ordinary']
    row.update(tag=v['ticket'],project=v['ticket'][:2],worker=v['ticket'][2:],calls=len(calls),cur_prompt=calls[0]['sha256'],schema=calls[0]['schema'],initial=digest(enc(v['initial'])),
      first_n=ll[0]['prompt_tokens'],first_cached=ll[0]['cached_tokens'],first_logit=ev[0]['logits']['digest'],top=ev[0]['logits']['top'],
      first_memory=ev[0]['before']['hash'],first_ready=ev[0]['prefilled']['hash'],restored=ev[0]['reset']['count'],restore_ms=ev[0]['reset']['micros']/1000,restore_bytes=ev[0]['reset']['size'],
      swaps=ev[-1]['after']['swaps']-ev[0]['before']['swaps'],new=sum(l['prompt_tokens']-l['cached_tokens']for l in ll),
      output=sum(l['completion_tokens']for l in ll),read=sum(l['prefill_ms']for l in ll)/1000,write=sum(l['decode_ms']for l in ll)/1000,
      interruptions=[dict(n=x['prompt_tokens'],cache=x['cached_tokens'],ms=x['prefill_ms'])for x in after])
    return row
def worker(tag):
    p=read(OUT/'daily-plan.json');record=read(OUT/('agent-'+tag+'.json'))
    assert record['config']['cache_ram']==4096 and record['config']['slots']==963 and record['config']['engine']==p['engine']
    assert record['config']['arm']==p['arms'][tag[0]]
    tags=[x+tag for x in (p['order']if tag[1]=='f'else p['order'][::-1])]
    assert record['tags']==tags
    j=0;out=[]
    for trial in tags:
        v=read(H/'sessions'/(trial+'.json'));x=parse_case(v,p['cases'][trial[:2]],record,j)
        out.append(x);j+=x['calls']
    assert j==len(record['records'])==len(record['usage'])
    return out
def analyze():
    p=read(OUT/'daily-plan.json')
    d={r['tag']:r for tag in p['launch']for r in worker(tag)}
    def same(rows,f):return len({x[f]for x in rows})==1
    matches={}
    for k in p['order']:
        rs=[x for x in d.values()if x['project']==k];assert len(rs)==8
        matches[k]={f:same(rs,f)for f in ['cur_prompt','schema','initial','first_n']}
    for m in ['schema','initial']:assert all(t[m]for t in matches.values())
    metrics={}
    def pair(u,v):
        return dict(input=u['cur_prompt']==v['cur_prompt'],cache=u['first_cached']==v['first_cached'],members=u['first_memory']==v['first_memory'],prefilled=u['first_ready']==v['first_ready'],
          logits=u['first_logit']==v['first_logit'],top=u['top']==v['top'],actions=u['actions']==v['actions'],text=u['answers']==v['answers']and u['options']==v['options'],
          same_grade=u['ok']==v['ok'],both=u['ok']and v['ok'])
    byorder={}
    for arm in p['arms']:
        vs=[x for x in d.values()if x['worker'].startswith(arm)]
        pairs=byorder[arm]={key:pair(d[key+arm+'f'],d[key+arm+'r'])for key in p['order']}
        tot={k:sum(v[k]for v in vs) for k in ['ok','strict','calls','tools','wall','new','output','read','write','restored','restore_bytes','restore_ms','swaps','notes']}
        tot['repeat']={k:sum(z[k]for z in pairs.values())for k in next(iter(pairs.values()))}
        tot['per_min']=tot['ok']*60/tot['wall']
        tot['helper_returns']=sum(len(x['interruptions'])for x in vs)
        tot['deadlines']=sum('deadline'in x['stops']for x in vs)
        metrics[arm]=tot
    contrasts={};samefirst=[]
    for a,b in ['AC','BD','AB','CD','AD']:
        prs=[]
        for k in p['order']:
            for direction in ('f','r'):
                r,s=d[k+a+direction],d[k+b+direction];ordered=p['order']if direction=='f'else p['order'][::-1]
                if a+b in ('AC','BD')and k==ordered[0]:samefirst.append(dict(cell=a+b+direction,**pair(r,s)))
                prs.append(dict(id=k+direction,**pair(r,s),gain=int(s['ok'])-int(r['ok']),seconds=s['wall']-r['wall']))
        contrasts[a+b]=dict(cases=prs,wins=sum(x['gain']>0 for x in prs),losses=sum(x['gain']<0 for x in prs),
          elapsed_delta=sum(x['seconds']for x in prs),logits_matched=sum(x['logits']for x in prs),texts_matched=sum(x['text']for x in prs))
    interaction={k:metrics['D'][k]-metrics['C'][k]-metrics['B'][k]+metrics['A'][k]for k in ['wall','ok','strict','read','write','output','tools']}
    return dict(summary=metrics,cases=d,matches=matches,placebo=samefirst,order=byorder,contrasts=contrasts,interaction=interaction)
if __name__=='__main__':
    p=read(OUT/'daily-plan.json')
    for t in p['launch']:
        if (OUT/('agent-'+t+'.json')).is_file():
            v=worker(t)
            print(t,[(x['project'],int(x['ok']),int(x['strict']),round(x['wall'],1),x['first_cached']) for x in v])
    if all((OUT/('agent-'+t+'.json')).is_file()for t in p['launch']):
        save(OUT/'daily-results.json',analyze())
        save(OUT/'native-records.json',{t:scrub(read(H/('sessions/'+t+'.json')))for t in analyze()['cases']})
