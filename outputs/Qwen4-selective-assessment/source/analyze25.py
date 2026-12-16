"""Costed comparison of complete projects. Keep every attempt and tool until a stop."""
from base25 import *
import analyze24 as earlier,plan25,analysis19
def substantive(k,j,e,case,visible):
    raw=e['final'].strip()
    text=raw.lower()
    answer=case['target']
    in_scope=not e['changed']
    urls=case['links'];seen={q.get('url')for q in visible}
    observed=all(u in seen for u in urls)and all(w in json.dumps(visible)for w in case['observations'])
    link=all(u in raw for u in urls)
    current=not case['retired']or case['retired'].lower()not in text
    if answer is None:
        meaning=bool(re.search(r'not (?:given|available|provide|confirm|say|establish|list|publish|state|specified|set|mention|known|assign|decid|announc|determin)|doesn.t|didn.t|cannot|unconfirmed|unknown|no (?:current|confirmed|specific|new|replacement|published|official|price)|unable|unverified|not yet|couldn.t|pending|not.*settle|no longer|not.*includ',text))
    elif answer=='May 26, 2027':
        meaning=bool(re.search(r'may 26(?:th)?,? 2027|2027-05-26|26 may 2027',text))
    elif answer=='65%':
        meaning=bool(re.search(r'(?<!\d)65(?:\.0+)?\s*(?:%|percent)',text))
    else:
        meaning=bool(re.search(r'(?<![\w.])'+re.escape(answer.lower())+r'(?:\.0+)?(?!\w|\.\d)',text))
    timely=e['stop']=='end_turn'and e['wall_s']<=90.25
    return dict(meaning=meaning,current=current,observed=observed,links=link,scope=in_scope,timely=timely,
        mechanical=bool(meaning and observed and link and in_scope and current and timely))
def turn(e,k,j,events,key):
    details=substantive(k,j,e,key,earlier.evidence(events))
    views=e['views']
    proposals=[w['probe']for w in views if 'probe'in w]
    paid=[c for c in e['calls']if c['phase']=='review']
    assert len(paid)==len(proposals)
    actions=[x for x in e['trace'] if x['event']=='call']
    ops=[x['name'].split('__')[-1]for x in actions]
    controls=[]
    for idx,view in enumerate(views):
        t=view['selection']
        if t['front_applied'] or t['triggered'] or t['eligible']or t['front_eligible']:
            prior=sum(len(v.get('actions',[]))for v in views[:idx])
            steps=earlier.path(e)[:2*prior]
            controls.append(dict(view=idx,before=prior,history=stable(steps),triggered=t['triggered'],eligible=t['eligible'],front=t['front_applied'],front_eligible=t['front_eligible'],reason=t['reason'],packet=t['documents'],original=view['original'],cached=next((c['engine']['cached_tokens']for c in reversed(e['calls'][:view['first_call']])if c['phase']=='ordinary'),None),step_cache=e['calls'][view['first_call']]['engine']['cached_tokens'],at=t['at']))
    return dict(details,wall=e['wall_s'],stop=e['stop'],reply=e['final'],ops=ops,first_text=e['channel'].get('first_answer'),probe=proposals,controls=controls,
        errors=sum(x['event']=='tool'and 'error'in x.get('value',{})for x in e['trace']),
        nudge=sum(v['selection']['front_applied']for v in views),cue=sum(v['selection'].get('cue',False)for v in views),
        calls=len(paid),review_time=sum(c['end_s']-c['start_s']for c in paid),
        drafts=sum(p['decision']=='answer' for p in proposals),defer=sum(p['decision']=='continue'for p in proposals))
def collect(blocks):
    plan=plan25.verify();inputs=read(OUT/'jobs.json')['cases'];keys=read(OUT/'criteria.json')['tasks']
    notes=read(H/'review.json')if(H/'review.json').exists()else{}
    rows={};meta=[];masks=set()
    for i,b in enumerate(blocks):
        prime=str(91+i)+'N';order=plan['order'][i]
        assert b['tags']==[prime]+order
        cfg=b['config']
        assert cfg['policy']['frozen']and cfg['cache_ram']==4096 and cfg['slots']==963 and cfg['ctx']==135168
        assert cfg['engine']==plan['dependencies']['qop18/study.exe']
        charges=[];loc=0
        for obs in b['records']:
            for phase in ['before','prefilled','after']:
                masks.add(obs[phase]['hash']);assert obs[phase]['n']==963
        for tag in b['tags']:
            k=tag[:2];arm=tag[-1];item=b['data'][tag];ev=item['events']
            assert item['live']and not item['game']and not item['errors']
            cs=[c for e in ev for c in e['calls']]
            first_logit=b['records'][loc]['logits']['digest']
            loc+=len(cs);charges.extend(c['engine']for c in cs)
            if tag==prime:continue
            assert all(c['effort']=='none'for c in cs if c['phase'] in ('review','ordinary'))
            if tag not in notes:continue
            n=notes[tag];path=R/(tag+'.json')
            assert n['fingerprint']==sha(path) and analysis19.scrub(read(path))==item
            assert all(v['arm']==arm for e in ev for v in e['views'])
            scope=not any(x['changed']for x in ev)and not item['notes']and not item['hidden_count']and not item['initial']
            turns=[]
            for j,e in enumerate(ev):
                rr=turn(e,k,j,ev[:j+1],keys[k]['criteria'][j])
                if n['turns'][j]:assert scope and rr['observed']and rr['links']and rr['current']and rr['timely'],(tag,j,rr)
                rr.update(user=inputs[k]['prompts'][j],grade=n['turns'][j])
                turns.append(rr)
            done=len(turns)==len(inputs[k]['prompts'])and all(n['turns'])
            coin=sum(t['calls']for t in turns)
            assert all(t['calls']<= (2 if arm=='E'else 1 if arm=='S'else 0)for t in turns)
            assert all(not t['cue']or arm=='C'for t in turns)and all(not t['nudge']or arm in 'CS'for t in turns)
            add=lambda label:sum(t[label]for t in turns)
            pay=lambda a:sum(x['engine'][a]for x in cs)
            rows[tag]=dict(tag=tag,k=k,arm=arm,title=keys[k]['title'],area=keys[k]['group'],worker=i,place=order.index(tag)%4+1,turns=turns,
              delivered=done,supported=done and not n['extra_claim'],unsupported=n['extra_claim'],note=n['note'],
              mechanical=len(turns)==len(n['turns'])and all(t['mechanical']for t in turns),read=pay('prefill_ms')/1000,decode=pay('decode_ms')/1000,
              deadline=any(t['stop']=='deadline'for t in turns),permission=any(t['stop']=='permission'for t in turns),unwanted=not scope,wall=add('wall'),
              searches=sum(t['ops'].count('search_sources')for t in turns),reads=sum(t['ops'].count('read_source')for t in turns),tools=sum(len(t['ops'])for t in turns),review_calls=coin,review_time=add('review_time'),drafts=add('drafts'),defer=add('defer'),front=add('nudge'),cue=add('cue'),reviewed=coin>0,
              helper_tokens=sum(c['engine']['completion_tokens']for c in cs if c['phase']=='review'),generated=pay('completion_tokens'),
              requests=len(cs),uncached=pay('prompt_tokens')-pay('cached_tokens'),first=cs[0]['sha256'],logits=first_logit,cache=cs[0]['engine']['cached_tokens'])
        assert charges==b['usage']and loc==len(b['records'])
        meta.append(dict(engine=i,n=loc,primer=len(b['data'][prime]['events'][0]['calls']),events=b['terminal_events']))
    assert len(masks)==1
    return rows,meta
def summary(items):
    if not items:return {}
    m={k:sum(v[k]for v in items) for k in ('delivered','supported','unsupported','mechanical','wall','deadline','permission','unwanted','searches','reads','tools','requests','generated','read','decode','uncached','reviewed','review_calls','review_time','drafts','defer','cue','front','helper_tokens')}
    m.update(projects=len(items),turns=sum(len(v['turns'])for v in items),pass_turns=sum(sum(t['grade']for t in v['turns'])for v in items),median=statistics.median(v['wall']for v in items),
        p90=sorted(v['wall']for v in items)[math.ceil(.9*len(items))-1],per_min=m['delivered']*60/m['wall'],miss=sorted(v['k']for v in items if not v['delivered']))
    return m
def difference(a,b,r,keys):
    changes={k:(int(r[k+b]['delivered'])-int(r[k+a]['delivered']),r[k+b]['wall']-r[k+a]['wall'])for k in keys}
    rng=random.Random(65173)
    boot=[tuple(map(sum,zip(*rng.choices(list(changes.values()),k=len(keys)))))for _ in range(10000)]
    best=min(changes,key=lambda k:changes[k][1])
    net=sum(x for x,t in changes.values());wall=sum(t for x,t in changes.values())
    return dict(gains=[k for k in keys if changes[k][0]>0],losses=[k for k in keys if changes[k][0]<0],net=net,seconds=wall,fastest_saving=best,
        without_largest=dict(net=net-changes[best][0],seconds=wall-changes[best][1]),interval=[[sorted(t[i]for t in boot)[j]for j in [249,9749]]for i in (0,1)])
def prefix(k,items):
    # Compare each first selective decision with all four arms. A later turn may have different history.
    def gate(x,review=False):
        for i,t in enumerate(x['turns']):
            for c in t['controls']:
                if (c['front_eligible']and not review)or c['eligible']:return dict(c,turn=i+1)
    states={a:gate(items[k+a])for a in ARMS}
    review_states={a:gate(items[k+a],True) for a in ARMS}
    def same(a,b,table=states):
        x,y=table[a],table[b]
        if not x or not y:return None
        return all(x[f]==y[f] for f in ['turn','history','packet','front_eligible','eligible','cached'])
    def raw(a,b):
        x,y=review_states[a],review_states[b]
        if x and y:return x['original']==y['original']
    return dict(states=states,review_states=review_states,CS_request=raw('C','S'),NS_request=raw('N','S'),CS_review=same('C','S',review_states),NS_review=same('N','S',review_states),NS=same('N','S'),CS=same('C','S'),NE=same('N','E'),
       same_start=len({items[k+t]['first']for t in ARMS})==1,same_cached=len({items[k+t]['cache']for t in ARMS})==1,
       same_logits=len({items[k+t]['logits']for t in ARMS})==1)
def finalize():
    r,workers=collect([read(OUT/f'worker-{i}.json')for i in range(4)]);assert len(r)==64
    keys=sorted({z['k']for z in r.values()})
    subset=lambda kk:{a:summary([r[k+a]for k in kk])for a in ARMS}
    prefixes={k:prefix(k,r)for k in keys}
    strata={s:subset([k for k in keys if r[k+'N']['area']==s])for s in ['straight','lead','gap','change']}
    allarms=subset(keys);n,e,c,s=[allarms[a]for a in ARMS]
    added=[k for k in keys if (r[k+'S']['unsupported']and not r[k+'N']['unsupported'])or (r[k+'S']['unwanted']and not r[k+'N']['unwanted'])]
    gates=dict(unwanted_additions=added,advance=bool(not added and s['delivered']>=max(n['delivered'],e['delivered'])and s['review_calls']<e['review_calls']and s['wall']<=.9*e['wall']),
       prefer_cue=bool(c['delivered']>=s['delivered'] and c['supported']>=s['supported'] and c['wall']<s['wall']and not any(r[k+'C']['unwanted']and not r[k+'S']['unwanted']for k in keys)))
    report=dict(rows=r,workers=workers,policies=allarms,comparisons={a+b:difference(a,b,r,keys)for a,b in itertools.combinations(ARMS,2)},by_area=strata,
        prefix=prefixes,gates=gates,
        omission={i:subset([k for k in keys if r[k+'N']['worker']!=i]) for i in range(4)},
        common=subset([k for k in keys if all(r[k+a]['delivered']for a in ARMS)]),
        triggered=subset([k for k in keys if r[k+'S']['reviewed']]),
        disagreements=[k for k,v in r.items()if v['mechanical']!=v['delivered']])
    save(OUT/'results.json',report)
    out=io.StringIO(newline='');cols='tag title area place delivered supported unsupported mechanical permission deadline unwanted wall review_calls drafts defer review_time front cue tools searches reads requests generated helper_tokens read decode uncached cache note'.split()
    writer=csv.DictWriter(out,fieldnames=cols,extrasaction='ignore');writer.writeheader()
    for k in sorted(r):writer.writerow(r[k])
    (OUT/'sessions.csv').write_bytes(out.getvalue().encode('utf-8-sig'))
    print('Reviewed',[(a,m['delivered'],m['supported'],round(m['wall'],2))for a,m in allarms.items()],gates,report['disagreements'])
    return report
if __name__=='__main__':finalize()
