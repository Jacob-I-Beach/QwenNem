"""Reconcile every generation against local placement receipts and preserve both grades."""
from base22 import *
import grade22,policy21,design22,random
def getblocks():
    return [read(OUT/f'worker-{i}.json')for i in range(6)if (OUT/f'worker-{i}.json').exists()]
def collect(blocks):
    protocol=design22.verify();checks={};rows={};primers=[];verified={}
    notes=read(H/'notes22.json')if (H/'notes22.json').is_file() else{}
    inputs=read(OUT/'input.json');criteria=read(OUT/'criteria.json')['tasks']
    for i,obj in enumerate(blocks):
        position=0;cfg=obj['config']
        assert cfg['arm']=='adaptive'and cfg['slots']==963 and not cfg['policy']['frozen']and not cfg['policy']['reset']and cfg['cache_ram']==4096
        assert cfg['flags_checked']==read(OUT/'preflight.json')['ordinary']['flags']
        assert cfg['engine']==protocol['dependencies']['qop18/study.exe']
        assert obj['tags'][2:]==protocol['schedule'][i]
        for tag in obj['tags']:
            v=obj['data'][tag];e,=v['events'];cs=e['calls']
            assert v['ticket']==tag and v['live']and not v['errors'] and not v['game']and e['engine_events']==len(cs)>0
            events=obj['records'][position:position+len(cs)];usage=obj['usage'][position:position+len(cs)]
            assert usage==[x['engine'] for x in cs]and len(events)==len(cs)
            position+=len(cs)
            k=tag[:2];letter=tag[2]
            if tag in obj['tags'][:2]:
                primers.append(dict(tag=tag,worker=i,calls=len(cs),wall=e['wall_s'],effort=cs[0]['effort'],stop=e['stop']))
                continue
            desc=criteria[k];job=inputs[k];assert v['initial']=={q:digest(w.encode())for q,w in job['files'].items()}
            high=letter=='H' or letter in 'SE'and bool(policy21.first(job['prompts'][0]))
            assert all(w['controller_high']==high and w['arm']==letter for w in e['views'])
            assert all(w['effort']==('xhigh' if high else 'none')for w in cs if w['phase']=='ordinary')
            initial=next(j for j,w in enumerate(cs)if w['phase']=='ordinary')
            start=events[initial]['before'];first=cs[initial];firstv=e['views'][0]
            if k=='66':
                test=grade22.validate_code(v);checks[tag]=test
            else:test=None
            x=grade22.grade(v,desc,job,test)
            x.update(tag=tag,key=k,letter=letter,title=desc['title'],group=desc['change'],prompt=job['prompts'][0],worker=i,position=protocol['schedule'][i].index(tag),high=high,
              input_hash=firstv['unmodified'],served=first['sha256'],schema=first['schema'],profile=start['hash'],initial_logits=events[initial]['logits']['digest'],
              shape=stable(v['initial']),cached_start=first['engine']['cached_tokens'],first_read=first['engine']['prefill_ms']*.001,wall=e['wall_s'],first_text=e['channel']['first_answer'],stop=e['stop'],deadline=e['stop']=='deadline',
              body=e['final'].strip(),cards=e['cards'],files={a:v['files'].get(a)for a in e['changed']},effects=stable(v['after']),native_questions=len(e['cards']),
              first_action=next((q['name'].split('__')[-1]for q in e['trace'] if q['event']=='call'),None),
              requests=len(cs),generated=sum(q['completion_tokens']for q in usage),input=sum(q['prompt_tokens']for q in usage),reused=sum(q['cached_tokens']for q in usage),
              read=sum(q['prefill_ms']for q in usage)*.001,generate=sum(q['decode_ms']for q in usage)*.001,
              fresh=sum(q['prompt_tokens']-q['cached_tokens']for q in usage),tool_calls=len(x['ops']),reads=x['ops'].count('read_source'),searches=x['ops'].count('search_sources'),extra_initial=int(initial),
              source_urls=[t['args'].get('url')for t in e['trace']if t.get('event')=='call'and t.get('name','').endswith('read_source')])
            if letter!='E':assert x['structured']==x['signals']==x['candidates']==0
            if tag in notes:
                note=notes[tag];assert note['sha256_local']==sha(R/(tag+'.json'))
                import analysis19
                assert analysis19.scrub(read(R/(tag+'.json')))==v
                if note['delivered']:assert x['timely']and x['scope']and x['saved'] and note['substantive'],tag
                x.update(note,clean=bool(note['delivered']and not note['bad_claim']))
            rows[tag]=x
        assert position==len(obj['records'])==len(obj['usage'])
        verified[str(i)]=dict(n=position,seen_masks=len({a['before']['hash']for a in obj['records']}),prefill_changes=sum(w['before']['hash']!=w['prefilled']['hash']for w in obj['records']),end_changes=sum(w['before']['hash']!=w['after']['hash']for w in obj['records']),warmups=obj['tags'][:2])
    return rows,primers,checks,verified
def metrics(rows):
    n=len(rows);wall=sum(x['wall']for x in rows)
    r={k:sum(x[k]for x in rows)for k in ['delivered','substantive','clean','bad_claim','raw','scope','saved','needed_evidence','timely','form','links','deadline','requests','generated','input','fresh','reused','read','generate','native_questions','tool_calls','reads','searches','signals','structured','held','errors','high','first_read']}
    r.update(n=n,wall=wall,per_min=60*r['delivered']/wall,median=statistics.median(q['wall']for q in rows),p90=sorted(q['wall']for q in rows)[math.ceil(n*.9)-1],
       cold=[x['key']for x in rows if not x['cached_start']],fail=[x['key']for x in rows if not x['delivered']],out_of_scope=[x['key']for x in rows if not x['scope']])
    return r
def compare(a,b,ids,R,boot=True):
    pair=[(R[k+a],R[k+b])for k in ids]
    diff=[(int(y['delivered'])-int(x['delivered']),y['wall']-x['wall']) for x,y in pair]
    result=dict(pairs=len(ids),gains=[x['key']for x,y in pair if y['delivered']and not x['delivered']],losses=[x['key']for x,y in pair if x['delivered']and not y['delivered']],
      added_time=sum(t for w,t in diff),same_original=sum(x['input_hash']==y['input_hash']for x,y in pair),same_input=sum(x['served']==y['served']for x,y in pair),same_cache=sum(x['cached_start']==y['cached_start']for x,y in pair),
      same_choice=sum(x['high']==y['high']for x,y in pair),same_start_mask=sum(x['profile']==y['profile']for x,y in pair),same_opening_logits=sum(x['initial_logits']==y['initial_logits']for x,y in pair),
      same_reply=sum(x['body']==y['body']and x['options']==y['options']for x,y in pair),same_effects=sum(x['effects']==y['effects']for x,y in pair),faster=sum(y['wall']<x['wall']for x,y in pair))
    if boot:
        rand=random.Random(98302)
        samples=[tuple(map(sum,zip(*rand.choices(diff,k=len(diff))))) for _ in range(10000)]
        result['interval']=[[sorted(x[j]for x in samples)[i]for i in (249,9749)]for j in (0,1)]
    return result
def finish():
    blocks=getblocks();assert len(blocks)==6
    R,primes,checks,verified=collect(blocks);assert len(R)==66 and all('delivered'in q for q in R.values())
    keys=sorted({v['key']for v in R.values()})
    groups={'primary':keys,'high_start':[k for k in keys if R[k+'S']['high']],'direct_start':[k for k in keys if not R[k+'S']['high']]}
    groups.update({label:[k for k in keys if R[k+'S']['group']==label]for label in ['scope','reader','progress']})
    results={};comparisons={};placement={}
    for group,ids in groups.items():
        arms='HDSE'if group in ('scope','reader','progress')else'HDS'
        results[group]={a:metrics([R[k+a]for k in ids])for a in arms}
        comparisons[group]={pair:compare(*pair,ids,R,group=='primary')for pair in (['HS','DS','HD']if 'E'not in arms else ['SE'])}
    for i,block in enumerate(blocks):
        start={};q=0
        for tag in block['tags']:
            cs=block['data'][tag]['events'][0]['calls']
            start[tag]=block['records'][q+next(j for j,v in enumerate(cs)if v['phase']=='ordinary')]['before']['mask'];q+=len(cs)
        for tag,x in start.items():
            if tag not in R:continue
            k=tag[:2];r=R[tag]
            r['mask_changes_vs_S']=(int(x,16)^int(start[k+'S'],16)).bit_count()//2
        placement[str(i)]={a:metrics([R[k+a]for k in keys if R[k+a]['worker']!=i]) for a in 'HDS'}
    h,d,s=[results['primary'][a] for a in 'HDS']
    def ok(a):return set(s['out_of_scope'])<=set(a['out_of_scope'])
    thresholds=dict(vs_H=ok(h)and s['delivered']>=h['delivered'] and s['wall']<=.9*h['wall'],vs_D=ok(d)and s['delivered']>d['delivered'])
    package=dict(rows=R,counts=results,comparisons=comparisons,primers=primes,workers=verified,checks=checks,omit=placement,screen=thresholds,
        machine_disputes=[k for k,x in R.items() if x['raw']!=x['delivered']],blind_votes=0)
    save(OUT/'results.json',package)
    buf=io.StringIO(newline='');columns='tag title group worker position high raw delivered clean substantive bad_claim needed_evidence links scope saved stop wall first_text tool_calls reads searches structured signals held requests generated fresh read generate cached_start mask_changes_vs_S comment'.split()
    w=csv.DictWriter(buf,fieldnames=columns,extrasaction='ignore');w.writeheader()
    for k,v in sorted(R.items()):w.writerow(v)
    (OUT/'attempts.csv').write_bytes(buf.getvalue().encode('utf-8-sig'))
    print('Policies',[(k,v['delivered'],v['raw'],round(v['wall'],2))for k,v in results['primary'].items()])
    print('thresholds',thresholds,'review',package['machine_disputes'])
    return package
if __name__=='__main__':finish()
