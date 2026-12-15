"""Post-run accounting. Retain mechanical and explicit case adjudication; a probe has a cost even when it defers."""
from base24 import *
import plan24
def evidence(archives):
    found=[]
    for ev in archives:
        for s in ev['trace']:
            if s['event']!='tool' or not s['name'].endswith('read_source'):continue
            try:r=json.loads(s['value']['output'])
            except (KeyError,ValueError):continue
            if r.get('status')=='passages':found.append(r)
    return found
def normalize(text):return re.sub(r'\s+',' ',text.casefold()).strip()
def check(v,idx,key):
    e=v['events'][idx];final=normalize(e['final']);facts=evidence(v['events'][:idx+1]);urls={z.get('url')for z in facts}
    target=key['target']
    valid=all(x in urls for x in key['links'])and all(x in json.dumps(facts)for x in key['observations'])
    links=all(url in final for url in key['links'])
    if target is None:
        valid=bool(facts)
        meaning=bool(re.search(r'not (?:confirm|available|given|shown|establish|specif|yet|listed|tell)|unconfirmed|unknown|lacks?|cannot|do not|doesn.t|don.t|can.t|does not|unverified|no (?:room|confirmed|departure|current|replacement)|could not|unable|couldn.t',final))
    else:
        def present(value):
            if value.startswith('July'):return bool(re.search(r'july 23(?:rd)?,? 2027|2027-07-23|23 july 2027',final))
            return bool(re.search(r'(?<![\w.])'+re.escape(value.lower())+r'(?:\.0+)?(?!\w|\.\d)',final))
        meaning=all(present(x)for x in (target if isinstance(target,list)else[target]))
    timely=e['stop']=='end_turn'and e['wall_s']<=90.30
    return dict(observed=valid,links=links,contains=meaning,timely=timely,automatic=bool(meaning and valid and links and timely and not e['changed']))
def path(e):
    seq=[]
    for x in e['trace']:
        if x['event']=='call':seq.append(('call',x['name'],x['args']))
        if x['event']=='tool':seq.append(('result',x['name'],x.get('value')))
    return seq
def details(blocks):
    p=plan24.verify();tasks=read(OUT/'jobs.json')['cases'];key=read(OUT/'criteria.json')['tasks']
    notes=read(H/'notes.json')
    rows={};stats=[];archive={};cases=[];masks=set()
    import analysis19
    for n,b in enumerate(blocks):
        cfg=b['config'];prime=str(91+n)+'N'
        assert b['tags']==[prime]+p['order'][n]
        assert cfg['policy']['frozen'] and cfg['cache_ram']==4096 and cfg['slots']==963
        paid=[]
        for e in b['records']:
            for part in ('before','prefilled','after'):
                masks.add(e[part]['hash']);assert e[part]['n']==963
        for tag in b['tags']:
            item=b['data'][tag];ev=item['events'];cs=[x for v in ev for x in v['calls']]
            assert not item['errors']and item['live']and not item['game']
            paid.extend(x['engine']for x in cs)
            if tag==prime:continue
            archive[tag]=ev
            k=tag[:2];arm=tag[2]
            assert all(x['effort']=='none'for x in cs if x['phase']in ('ordinary','review'))
            assert all(not v['changed']for v in ev)and not item['hidden_count']and not item['notes']
            if tag not in notes:continue
            label=notes[tag];assert label['fingerprint']==sha(R/(tag+'.json'))and item==analysis19.scrub(read(R/(tag+'.json')))
            assert len(ev)<=len(tasks[k]['prompts'])
            tr=[]
            for j,e in enumerate(ev):
                pr=[r['probe']for r in e['views']if r.get('probe')]
                g=check(item,j,key[k]['criteria'][j]);yes=label['correct'][j]
                if yes:assert g['timely']and g['observed']and g['links'],(tag,j,g)
                assert len(pr)==sum(x['phase']=='review'for x in e['calls'])
                assert len(pr)<=2 and (not pr or arm!='N')
                ops=[s['name'].split('__')[-1]for s in e['trace']if s['event']=='call']
                hist=[v for v in e['views']if v.get('eligible')]
                tr.append(dict(**g,correct=yes,user=tasks[k]['prompts'][j],reply=e['final'],ops=ops,
                  probes=pr,stop=e['stop'],wall=e['wall_s'],first_output=e['channel']['first_answer'],
                  questions=len(e['cards']),permissions=e['channel']['permissions'],first_packet=hist[0]['packet_hash']if hist else None))
            calls=[x['engine'] for x in cs]
            reviewers=[x['engine'] for x in cs if x['phase']=='review']
            wall=sum(x['wall']for x in tr)
            signals=[v for e in tr for v in e['probes']]
            assert len(label['correct'])==len(key[k]['criteria'])
            data=dict(key=k,arm=arm,tag=tag,worker=n,group=key[k]['group'],title=key[k]['title'],delivered=all(label['correct']),supported=all(label['correct'])and not label['unsupported'],
              automatic=len(tr)==len(label['correct'])and all(x['automatic']for x in tr),unsupported=label['unsupported'],reason=label['reason'],turns=tr,
              wall=wall,deadline=any(x['stop']=='deadline'for x in tr),permission=any(x['stop']=='permission'for x in tr),
              tools=sum(len(x['ops'])for x in tr),searches=sum(x['ops'].count('search_sources')for x in tr),reads=sum(x['ops'].count('read_source')for x in tr),
              requests=len(cs),review_calls=len(reviewers),advice=sum(q['decision']=='answer'for q in signals),defer=sum(q['decision']=='continue'for q in signals),
              reviewer_seconds=sum(max(0,x.get('end',wall)-x['start'])for x in signals),tokens=sum(x['completion_tokens']for x in calls),
              adviser_tokens=sum(x['completion_tokens']for x in reviewers),reviewer_input=sum(x['prompt_tokens']for x in reviewers),reviewer_new=sum(x['prompt_tokens']-x['cached_tokens']for x in reviewers),
              new_input=sum(x['prompt_tokens']-x['cached_tokens']for x in calls),prefill=sum(x['prefill_ms']for x in calls)/1000,
              generated_s=sum(x['decode_ms']for x in calls)/1000,first_body=cs[0]['sha256'],cached_start=cs[0]['engine']['cached_tokens'])
            rows[tag]=data
        assert paid==b['usage']and len(paid)==len(b['records'])
        stats.append(dict(worker=n,calls=len(paid),primer=len(b['data'][prime]['events'][0]['calls']),races=b['terminal_events']))
    assert len(masks)==1
    for k in sorted({x['key']for x in rows.values()}):
        if not all(k+a in rows for a in ARMS):continue
        arm=[rows[k+a]for a in ARMS];same=lambda name:len(set(q[name]for q in arm))==1
        r=[q['turns'][0]['first_packet']for q in arm]
        paths=[]
        for a in ARMS:
            e=archive[k+a][0]
            head=next((j for j,s in enumerate(e['views'])if s['eligible']),None)
            if head is None:paths.append(None);continue
            count=sum(len(v.get('actions',[]))for v in e['views'][:head])
            paths.append(stable(path(e)[:count*2]))
        cases.append(dict(key=k,same_initial=same('first_body'),same_cache=same('cached_start'),packets=r,
          same_first_packet=bool(all(r)and len(set(r))==1),matched_actions=bool(all(paths)and len(set(paths))==1),
          outcomes=[q['delivered']for q in arm],arms_with_advice=[q['arm']for q in arm if q['advice']]))
    return dict(rows=rows,workers=stats,initial=cases)
def summarize(R):
    def group(rr):
        if not rr:return {}
        d={t:sum(v[t]for v in rr)for t in ['delivered','supported','unsupported','automatic','deadline','permission','wall','tools','reads','searches','requests','review_calls','advice','defer','reviewer_seconds','tokens','adviser_tokens','reviewer_input','reviewer_new','new_input','prefill','generated_s']}
        d.update(n=len(rr),turns=sum(len(v['turns'])for v in rr),good_turns=sum(sum(x['correct']for x in v['turns'])for v in rr),
         median_s=statistics.median(t['wall']for t in rr),per_min=60*d['delivered']/d['wall'],failures=sorted(x['key']for x in rr if not x['delivered']),affected=sum(bool(t['advice'])for t in rr))
        return d
    return {g:{a:group([q for q in R.values()if q['arm']==a and(g=='all'or q['group']==g)])for a in ARMS}for g in ['all','direct','missing','join','revision']}
def finish():
    blocks=[read(OUT/f'block-{i}.json') for i in range(3)];r=details(blocks);R=r['rows']
    assert len(R)==36 and len(r['initial'])==12
    r['summary']=summarize(R);comp={};keys=sorted({q['key']for q in R.values()})
    for pair in ('NF','NI','FI'):
        a,b=pair
        diff={k:(int(R[k+b]['delivered'])-int(R[k+a]['delivered']),R[k+b]['wall']-R[k+a]['wall'])for k in keys}
        rng=random.Random(712413)
        samples=[list(map(sum,zip(*rng.choices(list(diff.values()),k=len(keys)))))for _ in range(10000)]
        ci=[[sorted(row[col]for row in samples)[j]for j in [249,9749]]for col in [0,1]]
        comp[pair]=dict(gained=[k for k,(w,t)in diff.items()if w>0],lost=[k for k,(w,t)in diff.items()if w<0],net=sum(w for w,t in diff.values()),added_s=sum(t for w,t in diff.values()),interval=ci)
    r['comparisons']=comp
    metrics=r['summary']['all'];base,full,short=(metrics[a]for a in ARMS)
    failure=[k for k in keys if R[k+'I']['unsupported'] and not R[k+'N']['unsupported']]
    r['decision']=dict(extra_unsupported=failure,meets=bool(not failure and short['delivered']>=max(base['delivered'],full['delivered'])and(short['delivered']>max(base['delivered'],full['delivered'])or short['wall']<=.9*base['wall'])))
    r['disagreements']=[k for k,v in R.items()if v['automatic']!=v['delivered']]
    buf=io.StringIO(newline='');fields='tag group title delivered automatic supported unsupported deadline permission wall tools requests review_calls advice defer reviewer_seconds tokens adviser_tokens reviewer_input reviewer_new reason'.split()
    stream=csv.DictWriter(buf,fieldnames=fields,extrasaction='ignore');stream.writeheader()
    for k in sorted(R):stream.writerow(R[k])
    (OUT/'trial-table.csv').write_bytes(buf.getvalue().encode('utf-8-sig'))
    save(OUT/'results.json',r)
    print(metrics,comp,r['decision'])
if __name__=='__main__':finish()
