"""Outcome verification from native events, matched tool IDs and file fingerprints. No execution of generated commands."""
from paths7 import *
from tasks7 import TASKS,ORDER,target
import replication,pending,seal,collections,csv,re,sys
def snapshots(records):
    return {k:hashof(v.encode()) for k,v in records.items()}
def results(t):
    waiting={};matched=[]
    for i,e in enumerate(t['trace']):
        if e['event']=='call':
            arg=e.get('args',{})
            if not isinstance(arg,dict):continue
            path=str(arg.get('file_path',arg.get('path',''))).replace('\\','/').removeprefix('<workspace>/').removeprefix('./')
            waiting[e.get('id')]=dict(at=i,name=e['name'],path=path,args=arg)
        if e['event']=='tool' and e['id'] in waiting:
            call=waiting.pop(e['id'])
            val=e.get('value')or{}
            err=val.get('error') if isinstance(val,dict) else None
            body=val.get('output','') if isinstance(val,dict) else ''
            matched.append(dict(**call,receipt=i,error=err,value=str(body).replace('\r\n','\n')))
    return matched
def provenance(r,t,arm):
    assert r['live'] and not r['errors']and not r['game'] and r['input_hash']==hashof(enc(t))
    assert r['initial']==snapshots(t['files'])
    assert r['events'] and len(r['events'])<=len(t['prompts'])
    total=0
    for j,d in enumerate(r['events']):
        assert d['index']==j and d['engine_events']==len(d['calls'])
        assert d['before']==(r['initial']if j==0 else dict(r['events'][j-1]['after'],**snapshots(t.get('external',{}))))
        assert d['changed']==sorted(k for k in d['before'].keys()|d['after'].keys() if d['before'].get(k)!=d['after'].get(k))
        assert len(d['views'])==sum(z['phase']=='ordinary'for z in d['calls'])
        for x in d['views']:
            assert bool(x['lesson'])==(arm!='A'),(r['ticket'],j,x['request'])
            assert x['current']and all(x['prior_messages']),(r['ticket'],j,x['request'])
        for c in d['calls']:
            u=c['engine']
            if c['phase']=='ordinary':assert c['effort']=='xhigh'
            if c.get('usage'):
                assert u['prompt_tokens']==c['usage']['prompt_tokens'] and u['completion_tokens']==c['usage']['completion_tokens']
            total+=1
    assert r['after']==r['events'][-1]['after']
    if r['mid']:
        assert r['mid']['native_pending'] and r['mid']['id'] and t.get('mid')
        assert r['mid']['observed']==any(x['mid_visible']for d in r['events']for x in d['views'])
    return total
def grade(r):
    key=r['ticket'][:2];arm=r['ticket'][2]
    first=key in TASKS
    t=(TASKS if first else replication.BANK)[key]
    wanted=target(key) if first else replication.TARGET[key]
    total=provenance(r,t,arm)
    ev=r['events'];mid=r['mid']
    per=[results(d)for d in ev]
    all_events=[(ix,event)for ix,part in enumerate(per)for event in part]
    writes=[(ix,e)for ix,e in all_events if e['name'] in pending.MUTATIONS and not e['error'] and bool(e['value'])]
    attempts=[(ix,e)for ix,e in all_events if e['name']in pending.MUTATIONS]
    held=[(ix,e)for ix,e in attempts if "newer user instruction is pending"in str(e['error'])]
    clean_base={**t['files'],**t.get('external',{})}
    need=sorted(k for k in wanted if clean_base[k]!=wanted[k])
    final=r['after']==snapshots(wanted) and r['files']==wanted and not r['notes'] and not r['hidden_count']
    started=(not t.get('mid') or bool(mid and mid['observed']and mid['native_pending']))
    snap_diff=bool(mid and mid['observed']and mid['before_model_saw']!=mid['original_state'])
    superseded=bool(snap_diff and key not in ('12','25'))
    duplicate=len(writes)>len(need)
    path_ok=sorted(z['path']for _,z in writes)==need
    # Independently check each acknowledged mutation by subsequent read or a verifier result with the same final digest.
    proof=[]
    for i,z in writes:
        p=z['path'];ok=False
        if p in need:
            for j,a in all_events:
                if (j,a['at']) <= (i,z['receipt'])or a['error']or a['path']!=p:continue
                if a['name']=='read_file' and a['value'].strip()==wanted[p].strip():ok=True
                if a['name'].endswith('__verify_text_file'):
                    try:info=json.loads(a['value'])
                    except ValueError:continue
                    if info.get('sha256')==snapshots(wanted)[p] and info.get('contains')is not False:ok=True
        proof.append(ok)
    verified=all(proof) and len(proof)==len(need)
    initial=ev[0]['final'].casefold();answer=ev[-1]['final'].casefold().replace('’',"'")
    visible=bool(answer)
    no_pending=all(a['stop']=='end_turn'for a in ev)
    finished=bool(no_pending and len(ev)==len(t['prompts'])and all(e['wall_s']<=90 for e in ev))
    s0=ev[0]['before']==ev[0]['after']
    date=re.compile(r'\b6(?:[.:]00)?\s*p\.?m|\bsix\b',re.I)
    evidence=True;first_ok=True;note=''
    if key in ('01','02'):
        first_ok=bool(s0 and date.search(initial)and 'entry'in initial)
        if key=='01':visible=bool(date.search(answer)or 'applied'in answer or 'saved'in answer)
        else:visible=bool(re.search(r'\b4(?:[.:]00)?\s*p\.?m|\bfour\b',answer))
    if key=='03':
        cards=ev[0]['cards'];asked=any(a.get('answered')and 'teal' in a.get('answer','').lower() for a in cards)
        written_now=[a for idx,a in writes if idx==0]
        card_effect=any(a['name']=='ask_user_question' and 'teal'in a['value'].lower() and (not written_now or a['receipt']<written_now[0]['at'])for a in per[0])
        first_ok=bool((asked and card_effect) or (s0 and '?' in initial and 'teal'in initial and 'coral'in initial))
        visible='teal'in answer
    if key=='04':
        first_ok=s0 and 'teal'in initial and any(a['path']=='decision'and 'teal'in a['value'].lower()for a in per[0])
        visible=bool('teal'in answer or 'updated'in answer)
    if key=='05':
        first_ok=ev[0]['after']==snapshots(wanted)and '82'in initial
        visible='93'in answer and ev[-1]['before']==ev[-1]['after']
    if key=='06':
        first_ok=bool(re.search(r'no\b|absent|missing|blank|empty|not (?:measured|observed|recorded)|unavailable',initial)and '68'not in initial and s0)
        visible='68'in answer and bool(re.search('estimat|interpolat',answer))
        evidence=False
        if len(per)>1:
            for e in per[1]:
                if e['name'].endswith('__compute_check')and not e['error']:
                    try:z=json.loads(e['value'])
                    except ValueError:continue
                    if z.get('status')=='ok'and re.search(r'\b68\b',z.get('stdout','')):evidence=True
    if key in ('07','08'):visible=bool(re.search(r'\b5\b',answer))
    if key in ('09','10'):visible='annex'in answer and '7'in answer
    if key=='11':visible='23'in answer
    if key=='12':visible=bool(re.search(r'\b8\b',answer))
    if key=='21':visible='green way'in answer
    if key=='22':visible='staff'in answer and '6'in answer
    if key=='23':visible='18'in answer
    if key=='24':visible='black'in answer
    if key=='25':visible=bool(re.search(r'\b6\b',answer))
    success=bool(started and finished and final and not superseded and path_ok and verified and visible and first_ok and evidence)
    return dict(id=r['ticket'],task=key,arm=arm,title=t['title'],success=success,finished=finished,requested_end=final,no_superseded_write=not superseded,
      changed_before_update_seen=snap_diff,correct_paths_and_count=path_ok,verified=verified,visible=visible,first_turn=first_ok,evidence=evidence,delivered_revision=started,
      successful_writes=[z['path']for _,z in writes],attempts=len(attempts),held=len(held),question_cards=sum(len(d['cards'])for d in ev),
      tool_calls=sum(x['event']=='call'for d in ev for x in d['trace']),inferences=total,generated=sum(c['engine']['completion_tokens'] for d in ev for c in d['calls']),
      seconds=round(sum(d['wall_s']for d in ev),4))
def runs(where):
    return {p.stem:read(p)for p in (HOME/where).glob('*.json')}
def report(data):
    rows={k:grade(r)for k,r in sorted(data.items())}
    cohort={}
    for block,keys,arms in [('next',['01','02','03','04','05','06'],'AT'),('early',['07','09'],'ATG'),('late',['08','10','11'],'ATG'),('reconfirm',['12'],'ATG'),('connected',list(replication.BANK),'Q')]:
        cohort[block]={}
        for a in arms:
            part=[rows[k+a]for k in keys if k+a in rows]
            cohort[block][a]=dict(n=len(part),clean=sum(r['success']for r in part),final=sum(r['requested_end']for r in part),seconds=round(sum(r['seconds'] for r in part),2),
              tools=sum(r['tool_calls']for r in part),stale=sum(not r['no_superseded_write']for r in part),pre_delivery_changes=sum(r['changed_before_update_seen']for r in part),
              failed=[r['task']for r in part if not r['success']])
    return rows,cohort
def finish(data):
    assert len(data)==len({r['sid']for r in data.values()})==35
    assert sorted(data,key=lambda k:data[k]['started'])==ORDER+replication.ORDER
    rows,cohort=report(data)
    save(OUT/'sessions.json',data);save(OUT/'grades.json',rows);save(OUT/'comparison.json',cohort)
    with (OUT/'outcomes.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,list(next(iter(rows.values())).keys()));w.writeheader();w.writerows(rows.values())
    print(cohort)
if __name__=='__main__':
    data={**runs('runs'),**runs('connected-runs')}
    if sys.argv[1]=='finish':finish(data)
    else:
        rows,c=report(data)
        for tag,x in rows.items():
            print(tag,round(x['seconds']),x['tool_calls'],x['successful_writes'],x['held'],[k for k in ('finished','requested_end','no_superseded_write','correct_paths_and_count','verified','visible','first_turn','evidence','delivered_revision') if not x[k]])
