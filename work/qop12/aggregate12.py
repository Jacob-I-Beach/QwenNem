"""Offline scoring and native event reconciliation."""
from base12 import *
import csv
import graded12 as a,grade8,choice12 as rule,jobs12 as jobs,collections,statistics
def summarize(items):
    keys=['voluntary','question','premature','blocked','would_block','followup','artifact','authority','verified','completed','unassisted','calls','tools','tokens']
    t=sum(z['seconds']for z in items)
    return dict(n=len(items),**{key:sum(int(z[key])for z in items)for key in keys},elapsed=round(t,3),first_elapsed=round(sum(z['first_s']for z in items),3),rate=round(60*sum(z['completed']for z in items)/t,3)if t else None)
def analyze(runs,proof,readings,complete):
    order=jobs.order(readings)
    actual=sorted(runs,key=lambda k:runs[k]['started'])
    assert actual==order[:len(runs)]and (not complete or actual==order)
    rows={}
    for tag in actual:
        q=runs[tag]
        rows[tag]=a.score(q,proof[tag],readings[tag[:2]])
        assert q['events'][0]['initial_report']['files']=={k:q['initial'][k]for k in ('engine.py','cases.json')}
        assert all(v['before']==(q['events'][i-1]['after']if i else q['initial']) for i,v in enumerate(q['events']))
    def rowset(area,arm):
        return [z for z in rows.values()if z['arm']==arm and (area=='all'or (z['expected']=='ask')==(area=='open'))]
    tables={group:{arm:summarize(rowset(group,arm))for arm in rule.ARMS}for group in ('all','open','settled')}
    matched=[]
    for k in jobs.cases():
        if complete:
            assert len(set(runs[tag]['events'][0]['views'][0]['context_receipt']['workspace']for tag in actual if tag[:2]==k))==1
            assert len(set(digest(enc(runs[tag]['events'][0]['initial_report'])) for tag in actual if tag[:2]==k))==1
        for pair,feature in [('CP','reminder'),('RX','reminder'),('CR','opinion'),('PX','opinion'),('CH','hold'),('XG','hold')]:
            if not all(k+c in rows for c in pair):continue
            u,v=[rows[k+c]for c in pair]
            matched.append(dict(task=k,arms=pair,feature=feature,first_payload_equal=u['first_hash']==v['first_hash'],
                delta_choice=int(v['voluntary'])-int(u['voluntary']),delta_complete=int(v['completed'])-int(u['completed']),
                seconds=round(v['seconds']-u['seconds'],4),denied=v['blocked']))
    comparisons={}
    for feat in ['reminder','opinion','hold']:
        sub=[m for m in matched if m['feature']==feat]
        comparisons[feat]=dict(n=len(sub),choice_wins=sum(m['delta_choice']>0 for m in sub),choice_losses=sum(m['delta_choice']<0 for m in sub),
            complete_wins=sum(m['delta_complete']>0 for m in sub),complete_losses=sum(m['delta_complete']<0 for m in sub),extra_s=round(sum(m['seconds']for m in sub),3))
    return rows,dict(table=tables,pairs=matched,contrasts=comparisons,total=summarize(list(rows.values())),turns=sum(len(q['events'])for q in runs.values()),method='Each reading cost was charged to every arm that consumes it, but the actual call ran only once per task. Main-effect pairs are descriptive, not independent replications. A blocked first edit cannot earn first-choice credit. H and G were scheduled conditionally. Compare their common triggered set, never their raw total against the four common arms.')
def stored(full=False):
    sources={p.stem:read(p)for p in (H/'runs').glob('*.json')}
    proof={}
    for tag,r in sources.items():
        q=H/'checks'/(tag+'.json')
        if not q.exists():save(q,dict(source=digest(enc(r)),tests=a.tests(tag[:2],r)))
        chk=read(q);assert chk['source']==digest(enc(r));proof[tag]=chk['tests']
    rows,summary=analyze(sources,proof,read(OUT/'readings.json'),full)
    if full:
        for n,d in [('sessions',sources),('verification',proof),('grades',rows),('results',summary)]:save(OUT/(n+'.json'),d)
        import csv
        with (OUT/'decisions.csv').open('w',encoding='utf8',newline='')as f:
            w=csv.DictWriter(f,fieldnames='id expected first_move voluntary read_spec premature blocked followup artifact verified authority timely completed seconds reader_s'.split(),extrasaction='ignore')
            w.writeheader()
            for k in sorted(rows):w.writerow(rows[k])
    return rows,summary
def ledger(runs,readings):
    from collections import deque
    order=jobs.order(readings)
    native=[z['engine']for tag in order for t in runs[tag]['events']for z in t['calls']]
    opinions=[readings[k]['call']for k in jobs.cases()]
    first=int(opinions[0]['at'])-1
    with (APP/'state/usage.json').open('rb')as f:
        data=[{k:v[k]for k in native[0]}for line in deque(f,maxlen=720)if line.strip()and(v:=json.loads(line))['at']>=first]
    # Match the first record by time, prompt and generation counts.
    pos=next(i for i,x in enumerate(data)if x['at']==int(opinions[0]['at'])and x['prompt_tokens']==opinions[0]['usage']['prompt_tokens']and x['completion_tokens']==opinions[0]['usage']['completion_tokens'])
    seq=data[pos:pos+len(native)+4]
    assert seq[4:]==native
    assert all(all(x[k]==c['usage'][k]for k in ('prompt_tokens','completion_tokens')) for c,x in zip(opinions,seq[:4],strict=True))
    save(OUT/'usage.json',dict(n=len(seq),native=len(native),reader=seq[:4],sha=digest(enc(seq)),tokens=sum(u['completion_tokens']for u in seq),note='Contiguous live engine ledger for the clarification study only. Extra charges for a shared counterfactual reader are not real requests.'))
if __name__=='__main__':
    full='--publish'in sys.argv
    r,t=stored(full)
    if full:ledger(read(OUT/'sessions.json'),read(OUT/'readings.json'))
    for k,v in r.items():print(k,v['first_move'],v['voluntary'],v['blocked'],v['completed'],round(v['seconds']),v['stops'])
    print(len(r),t['contrasts'])
