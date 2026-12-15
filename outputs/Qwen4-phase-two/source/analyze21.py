"""Pair every decision with the paid requests, observed evidence and changed outputs. No training."""
from paths21 import *
import grade21 as grade,collections,random,itertools,csv,io,math
ARMS='ABC'
def detail(paths):
    plan=read(OUT/'protocol.json');inputs=read(OUT/'inputs.json')['tasks'];keys=read(OUT/'outcomes-key.json')['criteria']
    allrows={};files={};n=0;primers=[];config=[];checks={}
    for i,seq in enumerate(plan['blocks']):
        obj=paths[i]
        marker=f'{91+i}A'
        assert obj['tags']==[marker]+seq
        cfg=obj['config']
        assert cfg['slots']==963 and cfg['policy']['frozen']and cfg['policy']['profile']=='numerical' and cfg['cache_ram']==4096
        assert cfg['flags_checked']==read(OUT/'preflight.json')['ordinary']['flags']
        config.append(cfg['engine'])
        j=0
        for id in obj['tags']:
            v=obj['data'][id];e,=v['events'];calls=e['calls'];views=e['views']
            assert v['ticket']==id and not v['game']and not v['errors']
            again=obj['records'][j:j+len(calls)];usage=obj['usage'][j:j+len(calls)]
            assert len(again)==len(usage)==len(calls)==e['engine_events']>0
            for x,a,t in zip(calls,again,usage):
                assert x['engine']==t
                assert a['before']['mask']==obj['records'][0]['before']['mask'] and a['before']['hash']==a['after']['hash']==a['prefilled']['hash']==obj['records'][0]['before']['hash']
                assert a['before']['swaps']==a['after']['swaps']
            j+=len(calls)
            if id==marker:
                primers.append(dict(tag=id,calls=len(calls),stop=e['stop'],seconds=e['wall_s'],first_cached=usage[0]['cached_tokens']))
                continue
            task=id[:2];arm=id[2]
            assert v['initial']=={k:digest(t.encode())for k,t in inputs[task]['files'].items()}
            rts=[]
            for view in views:
                r=view['routing'];c=calls[r['start_call']]
                assert c['phase']=='ordinary'
                assert r['preset']==arm
                assert (c['effort']=='xhigh')==(r['high']and not r.get('retry'))
                if r.get('retry'):assert calls[r['start_call']+1]['phase']=='retry'
                rts.append(r)
            desc=dict(keys[task],task=inputs[task])
            if keys[task]['grade']['mode']=='code':
                check=grade.hidden(v,keys[task]['grade']);checks[id]=check
            else:check=None
            g=grade.score(desc,v,check)
            high=sum(c['effort']=='xhigh'for c in calls if c['phase']!='auxiliary')
            aux=sum(c['phase']=='auxiliary'for c in calls)
            fresh=[m['prompt_tokens']-m['cached_tokens']for m in usage]
            escalate=next((x for x in rts if x['escalated']),None)
            receipt=lambda x:dict(first=x.get('at'),content=x.get('initial_input'),observations=x['visible_observations'],seen=x['evidence_hash'])
            first_paid=rts[0]['start_call']
            change_call=escalate['start_call']+int(bool(escalate.get('retry')))if escalate else None
            g.update(tag=id,arm=arm,case=task,worker=i,index=seq.index(id),order=seq.index(id)%3+1,n=len(calls),high=high,direct=len(calls)-high-aux,aux=aux,
                opening=calls[first_paid]['effort'],registered=rts[0]['initial_input'],input_bytes=calls[first_paid]['sha256'],schema=calls[first_paid]['schema'],
                file_hash=digest(enc(v['initial'])),profile=again[first_paid]['before']['hash'],initial_logits=again[first_paid]['logits']['digest'],
                first_n=usage[first_paid]['prompt_tokens'],first_cached=usage[first_paid]['cached_tokens'],
                initial_cost=usage[first_paid]['prefill_ms']*.001,
                escalated=bool(escalate),trigger=(escalate.get('retry')or escalate['reason'])if escalate else[],
                reason=rts[0]['reason'],retry=bool(escalate and escalate.get('retry')),switch_at=change_call,
                switch_new=fresh[change_call]if escalate else None,switch_cached=usage[change_call]['cached_tokens']if escalate else None,
                switch_input=usage[change_call]['prompt_tokens']if escalate else None,switch_seconds=usage[change_call]['prefill_ms']/1000 if escalate else None,
                switch_time=(escalate.get('retry_at')or escalate['at'])if escalate else None,interruption=sum(1 for ix in range(1,len(calls)) if calls[ix-1]['phase']=='auxiliary' and calls[ix]['phase']!='auxiliary'),
                prompt=sum(z['prompt_tokens']for z in usage),cached=sum(z['cached_tokens']for z in usage),new=sum(fresh),generated=sum(z['completion_tokens']for z in usage),read=sum(z['prefill_ms']for z in usage)*.001,decode=sum(z['decode_ms']for z in usage)*.001,
                receipts=[dict(phase=t['phase'],effort=t['effort'],body=t['sha256'],finish=t['engine']['finish'],prefill=t['engine']['prefill_ms']/1000,prompt=t['engine']['prompt_tokens'],reused=t['engine']['cached_tokens'])for t in calls])
            allrows[id]=g;n+=len(calls)
        assert j==len(obj['usage'])==len(obj['records'])
    assert len(allrows)==72 and len(set(config))==1
    return dict(rows=allrows,primers=primers,checks=checks,requests=n)
def paired(rows):
    out={}
    for k in sorted({x['case']for x in rows.values()}):
        a,b,c=[rows[k+arm] for arm in ARMS]
        def same(field):return len(set(t[field] for t in (a,b,c)))==1
        initial_equal=b['input_bytes']==c['input_bytes']
        p=0
        for left,right in zip(b['receipts'],c['receipts']):
            if left['body']!=right['body']:break
            p+=1
        out[k]=dict(initial_match=same('registered'),schema=same('schema'),files=same('file_hash'),placement=same('profile'),
            cached=same('first_cached'),opening_bc=b['opening']==c['opening'],same_bc=initial_equal,
            logits_bc=b['initial_logits']==c['initial_logits'],same_all=same('input_bytes'),bc_matching_calls=p,
            escalated=c['escalated'],shared_until_switch=c['escalated']and p>=c['switch_at'],
            same_observed_result=b['answer']==c['answer']and b['options']==c['options']and b['changed']==c['changed'],
            common_prefix_seconds=[a['initial_cost'],b['initial_cost'],c['initial_cost']])
    return out
def metrics(rows,ok='raw'):
    def group(v):
        if not v:return dict(n_cases=0)
        d={k:sum(u[k]for u in v)for k in ('scope','meaning','core','form','raw','timely','artifact','evidence','permission','required_question','asked','unexpected','deadline','tool_n','wall','n','generated','cached','new','read','decode','escalated','retry','direct','high','aux','interruption')}
        d.update(n_cases=len(v),complete=sum(x[ok]for x in v),per_min=60*sum(x[ok]for x in v)/d['wall'],median=statistics.median(x['wall']for x in v),
           p90=sorted(x['wall']for x in v)[math.ceil(.90*len(v))-1],edits=sum(x['action_expected']for x in v),correct_edits=sum(x['action_expected']and x['artifact']and x['scope']for x in v),
           first_visible=sum(x['first']is not None for x in v),asked_when_needed=sum(x['required_question']and x[ok]for x in v),
           high_starts=sum(x['opening']=='xhigh'for x in v),failures=sorted(x['case']for x in v if not x[ok]))
        if ok=='accepted':d.update(content=sum(x['review_content']for x in v),claims=sum(x['accepted']and not x['claim_error']for x in v),claim_errors=sum(x['claim_error'] for x in v))
        return d
    out={};res={}
    for subset in ('all','short','analytical','escalated','same','direct-start','high-start'):
        def keep(q):
            return subset=='all'or q['group']==subset or subset=='escalated'and q['escalated'] or subset=='same'and not q['escalated'] or subset=='direct-start'and q['opening']=='none'or subset=='high-start'and q['opening']=='xhigh'
        keys=sorted(q['case']for q in rows.values()if q['arm']=='C'and keep(q))
        out[subset]={arm:group([rows[k+arm]for k in keys])for arm in ARMS}
        if not keys:continue
        a,b,c=(out[subset][k]['wall']for k in ARMS)
        res[subset]=dict(AB=a-b,AC=a-c,BC=b-c,share=(a-b)/(a-c)if a>c else None)
    return out,res
def differences(rows,ok='accepted'):
    out={}
    keys=sorted({z['case']for z in rows.values()})
    for l,r in ('AB','AC','BC'):
        a={k:rows[k+l]for k in keys};b={k:rows[k+r]for k in keys}
        def sums(kk):return sum(b[i][ok]-a[i][ok]for i in kk),sum(b[i]['wall']-a[i]['wall']for i in kk)
        rng=random.Random(949811)
        boot=[sums(rng.choices(keys,k=len(keys)))for _ in range(10000)]
        ci=lambda i:[sorted(t[i]for t in boot)[j]for j in (249,9749)]
        out[l+r]=dict(gain=[k for k in keys if b[k][ok]and not a[k][ok]],loss=[k for k in keys if a[k][ok]and not b[k][ok]],net=sums(keys),net_interval=ci(0),time_interval=ci(1),speed_wins=sum(b[i]['wall']<a[i]['wall']for i in keys),
          mean_saving_excluding_deadlines=sums([k for k in keys if not a[k]['deadline']and not b[k]['deadline']])[1]/max(1,sum(not a[k]['deadline']and not b[k]['deadline'] for k in keys)))
    return out
def raw():
    d=detail([read(OUT/('block-'+str(i)+'.json'))for i in range(6)])
    d.update(matches=paired(d['rows']));d['metrics'],d['seconds']=metrics(d['rows'])
    save(OUT/'machine.json',d)
    print('First input checks',{k:sum(x[k]for x in d['matches'].values())for k in ('initial_match','files','cached','schema','placement','same_bc','logits_bc')})
    print('raw',[(k,x['complete'],round(x['wall'],2))for k,x in d['metrics']['all'].items()])
    return d
def record(notes):
    p=H/'adjudication.json';d=read(p)if p.exists()else{}
    for key,content,admit,error,note in notes:
        rows=read(H/('receipts/'+key+'.json'))
        e=rows['events'][0]
        assert key==rows['ticket'] and note
        v=dict(review_content=bool(content),accepted=bool(admit),claim_error=bool(error),note=note,
              proof=digest(enc([e['final'],e['changed'],e['cards'],e['stop']])))
        if v['accepted']:assert e['stop']in ('end_turn','question')and v['review_content']
        if key in d:assert d[key]==v
        d[key]=v
    save(p,d);print('Reviewed',len(d),'accepted',sum(x['accepted']for x in d.values()))
if __name__=='__main__':raw()
