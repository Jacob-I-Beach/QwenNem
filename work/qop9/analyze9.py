"""Local evidence and timing checks. No new requests, no historical score changes."""
from base9 import *
import copy,collections,statistics,grade8,scoring9,cases9,decision9
def slim(r):
    x=copy.deepcopy(r)
    if r['ticket'][:2]not in ('07','08'):return x
    def trim(text):
        text=re.sub(r'(?m)(?:^>.*(?:\n|$))+','[source quote omitted]\n',text)
        return re.sub(r'(?<!\w)["“][^"”\n]{90,}["”]','[source quote omitted]',text)
    for ev in x['events']:
        ev['final']=trim(ev['final'])
        for z in ev['trace']:
            if z['event']=='answer':z['text']=trim(z['text'])
            if z['event']=='tool'and z['name'].endswith('__read_source'):
                v=z['value']
                if not v.get('output'):continue
                try:d=json.loads(v['output'])
                except ValueError:continue
                if not isinstance(d,dict):continue
                b=d.pop('passages',[])
                d['source_digest']=digest(enc(b))
                d['observed_terms']=[u for u in ['3.12','3.9','3.10','steps','pairwise','nextafter']if u in str(b).lower()]
                v['output']=json.dumps(d,ensure_ascii=False)
    return x
def sum1(rs):
    total=sum(z['seconds']for z in rs)
    return dict(n=len(rs),successes=sum(z['passed']for z in rs),seconds=round(total,3),rate=round(60*sum(z['passed']for z in rs)/total,3)if total else 0,
      median=round(statistics.median(z['seconds']for z in rs),3)if rs else None,tools=sum(z['tool_requests']for z in rs),calls=sum(z['calls']for z in rs),
      tokens=sum(z['tokens']for z in rs),attempts=sum(z['attempts']for z in rs),selected=sum(z['selected']for z in rs),
      missing=[z['key']for z in rs if not z['passed']],stops=dict(collections.Counter(z['stop']for z in rs)))
def row(r,tasks):
    k=r['ticket']
    assert r['live'] and not r['errors']and not r['game'] and r['input_hash']==digest(enc(tasks[k[:2]]))
    assert r['initial']==grade8.files(tasks[k[:2]]['files'])
    t,=r['events'];o=t['channel'];calls=t['calls']
    assert t['before']==r['initial'] and t['after']==r['after']
    assert len(calls)==t['engine_events']
    assert all(c['engine']['completion_tokens']==c['usage']['completion_tokens']and c['engine']['prompt_tokens']==c['usage']['prompt_tokens']for c in calls if c['usage'])
    assert all(c['effort']=='xhigh'for c in calls if c['phase'] in ('ordinary','answer'))
    assert all(v['current']and v['lesson']and not v['prior_messages']for v in t['views'])
    assert len(t['views'])==len(t['decisions'])
    assert o['opened']and not o['bad_lines']
    assert t['stop']!='end_turn'or o['completed'] is not None
    assert not any(z['attempted']for z in t['decisions'])or k.endswith('S')
    assert sum(z['attempted']for z in t['decisions'])==sum(c['phase']=='answer'for c in calls)<=2
    for z in t['decisions']:
        if z['attempted']:
            assert z['why']=='available'and calls[z['index']]['phase']=='answer'
            if z.get('delivered'):assert z['reply_sha']==decision9.fp(t['final'].strip())
    g=scoring9.grade(r)
    last=calls[-1]
    activated=next((z for z in t['decisions']if z['why']=='available'),None)
    anchor=activated['at']if activated else None
    textrows=o.get('text',[])
    visible=next((x['at']for x in textrows if x['round']==len(calls)),None)
    released=last.get('end_s')if last.get('finish')=='stop'else None
    stored=any(row['sub']=='turn_result' for row in o['after'])
    decision_seconds=sum((x['end_s']-x['start_s'])for x in calls if x['phase']=='answer')
    g.update(first_decision_s=anchor,first_packet=activated['key'] if activated else None,
      cost_s=round(decision_seconds,4),after_first_s=round(g['seconds']-anchor,4)if anchor else None,
      delivery=dict(text_event=visible,engine_end=released,completion=o['completed'],saved_result=stored,
      result_before_cancel=any(row['sub']=='turn_result'for row in o['before_cancel']),permissions=o['permissions'],
      after_engine=round(o['completed']-released,4) if o['completed']and released else None),
      choices=[z.get('reason','cut')for z in t['decisions']if z['attempted']],first_sources=activated['sources']if activated else [],
      first_attempt_cleared=bool(activated and activated['delivered']))
    return g
def compare(sessions,tasks,full=True):
    order=sorted(sessions,key=lambda tag:sessions[tag]['started'])
    assert order==cases9.ORDER[:len(order)]
    assert len(set(s['sid'] for s in sessions.values()))==len(order)
    if full:assert len(order)==24
    rows={k:row(sessions[k],tasks)for k in sorted(sessions)}
    def stats(ks):return {a:sum1([rows[k+a]for k in ks if k+a in rows])for a in 'CS'}
    pairs={}
    for k in sorted(tasks):
        if not all(k+a in rows for a in 'CS'):continue
        c,s=[rows[k+a]for a in 'CS']
        same=bool(c['first_packet'] and c['first_packet']==s['first_packet'])
        pairs[k]=dict(matched_read=same,gain=int(s['passed'])-int(c['passed']),saved_s=round(c['seconds']-s['seconds'],4),
            after_read_saved_s=round(c['after_first_s']-s['after_first_s'],4) if same else None)
    match=[k for k,z in pairs.items()if z['matched_read']]
    summary=dict(all=stats(tasks.keys()),paired=pairs,matched_ids=match,matched=stats(match),
        after_matching_read_s={a:round(sum(rows[k+a]['after_first_s']for k in match),3)for a in 'CS'},
        stage_cost=round(sum(z['cost_s']for z in rows.values()),3),
        model_calls=sum(g['calls']for g in rows.values()),requested_tools=sum(g['tool_requests']for g in rows.values()),
        answered_early_wrong=[k for k,z in rows.items()if z['early_miss']],
        common_passes=[k for k in pairs if all(rows[k+a]['passed']for a in 'CS')],
        identical_prompt_groups=[['01','02'],['03','04'],['05','06']],
        added=[k for k,z in pairs.items()if z['gain']>0],lost=[k for k,z in pairs.items()if z['gain']<0])
    return rows,summary
def run(full):
    raw={p.stem:read(p)for p in (H/'runs').glob('*.json')}
    sessions={k:slim(r)for k,r in raw.items()};tasks=read(OUT/'protocol.json')['jobs']
    rows,summary=compare(sessions,tasks,full)
    assert all(z['passed']==scoring9.grade(raw[k])['passed']for k,z in rows.items())
    if full:
        save(OUT/'sessions.json',sessions);save(OUT/'grades.json',rows);save(OUT/'results.json',summary)
        import csv
        fields=['id','family','passed','seconds','calls','tool_requests','answer','evidence','format','timely','clean','attempts','selected','stop','cost_s','after_first_s','early_miss']
        with (OUT/'results.csv').open('w',encoding='utf8',newline='')as stream:
            w=csv.DictWriter(stream,fields,extrasaction='ignore');w.writeheader()
            for z in rows.values():w.writerow(z)
    for k,v in rows.items():print(k,round(v['seconds'],1),v['stop'],v['passed'],v['choices'],v['delivery']['after_engine'])
    print(summary['all'])
if __name__=='__main__':run('--publish'in sys.argv)
