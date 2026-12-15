from base10 import *
import copy,collections,statistics
import judge10,grade8,tasks10
def preview():
    return {p.stem:read(p)for p in sorted((H/'runs').glob('*.json'))}
def summary(sessions,hidden,complete=True):
    expected=tasks10.ORDER
    keys=sorted(sessions,key=lambda k:sessions[k]['started'])
    assert keys==expected[:len(keys)],keys
    if complete:assert len(keys)==len(expected)
    grades={}
    for tag in keys:
        r=sessions[tag];k=tag[:2];t,=r['events'];job=tasks10.TASKS[k]
        assert r['live'] and r['ticket']==tag and not r['errors']and not r['game']
        assert r['input_hash']==digest(enc(job)) and r['initial']==grade8.files(job['files'])==t['before'] and t['after']==r['after']
        assert t['engine_events']==len(t['calls']) and all(c['effort']=='xhigh'for c in t['calls']if c['phase']=='ordinary')
        for c in t['calls']:
            if c['usage']:assert all(c['usage'][s]==c['engine'][s]for s in ('prompt_tokens','completion_tokens'))
        for v in t['views']:
            assert v['lesson']and v['current']and v['context_receipt']['count']==int(tag[2]=='T')
        channel=t['channel'];assert channel['opened'] and not channel['bad_lines']
        if t['stop']=='end_turn':assert channel['completed']is not None or channel['stored_confirmation']
        x=judge10.grade(r,hidden.get(tag,{}))
        checks=[grade8.result(z)for z in grade8.calls(t)if z['name']=='check_saved_function']
        x.update(checked_cases=[len(z.get('cases')or[])for z in checks],checker_status=[z.get('passed')for z in checks],
              permission=[u['tool']for u in channel['permissions']],delivery=channel['channel'],
              first_sha=t['calls'][0]['sha256'],first_cache=t['calls'][0]['engine']['cached_tokens'],visible_workspace=t['views'][0]['context_receipt']['workspace'],
              first_s=t['calls'][0]['end_s'],first_selected=t['views'][0].get('actions',[]),title=job['title'])
        if k in ('02','04')and x['checks']['result'] and hidden[tag].get('present'):
            src=r['files']['paired.py'if k=='02'else 'freight.py']
            assert digest(src.encode())==hidden[tag]['normalized_digest']
            assert hidden[tag]['source_sha256'] in (digest(src.encode()),digest(src.replace('\n','\r\n').encode()))
        grades[tag]=x
    def metrics(seq):
        if not seq:return {}
        wall=sum(g['seconds']for g in seq);passed=sum(g['passed']for g in seq)
        return dict(n=len(seq),passes=passed,elapsed=round(wall,3),median=round(statistics.median(u['seconds']for u in seq),3),
           jobs_minute=round(60*passed/wall,3),calls=sum(g['calls']for g in seq),tools=sum(len(g['tools'])for g in seq),tokens=sum(g['tokens']for g in seq),
           misses=[g['id']for g in seq if not g['passed']],write_requests=sum(len(g['writes'])for g in seq),states=dict(collections.Counter(g['stop']for g in seq)))
    table={}
    for area in ('primary','narrow','extended','repeat'):
        table[area]={}
        for a in 'CT':
            seq=[v for k,v in grades.items()if v['arm']==a and (len(k)==3 if area!='repeat' else len(k)==4) and (area in ('primary','repeat')or v['scope']==area)]
            table[area][a]=metrics(seq)
    pairs={}
    for k,x in tasks10.TASKS.items():
        if not all(k+a in grades for a in 'CT'):continue
        c,t=grades[k+'C'],grades[k+'T']
        assert c['visible_workspace']==t['visible_workspace']
        pairs[k]=dict(family=x['family'],scope=x['scope'],delta=int(t['passed'])-int(c['passed']),saved_s=round(c['seconds']-t['seconds'],4),first_move_changed=c['first_selected']!=t['first_selected'])
    repeat=[]
    for tag in tasks10.REPEATS:
        if tag not in grades:continue
        m,a=grades[tag[:3]],grades[tag]
        repeat.append(dict(tag=tag,identical=m['first_sha']==a['first_sha'],stable_grade=m['passed']==a['passed'],stable_first_tools=m['first_selected']==a['first_selected'],
            first_reply_same=m['reply']==a['reply'],first_cache=[m['first_cache'],a['first_cache']],elapsed=[m['seconds'],a['seconds']]))
    both={a:[tasks10.TASKS[k]['family']for j in range(1,13,2)if (k:=f'{j:02d}')in pairs and f'{j+1:02d}'in pairs and grades[k+a]['passed']and grades[f'{j+1:02d}'+a]['passed']]for a in 'CT'}
    return grades,dict(table=table,pairs=pairs,full_families=both,repeat=repeat,added=[k for k,z in pairs.items()if z['delta']>0],lost=[k for k,z in pairs.items()if z['delta']<0],
       count=len(keys),calls=sum(x['calls']for x in grades.values()),tools=sum(len(g['tools'])for g in grades.values()),method='First pass only in the main table. Three prompt suffixes C, T and r identify prior, additional coaching and repeat. Repeat is a separate breakdown. Each arm saw fresh files with the same path as the other. Distinct tasks within the same family are related.')
def trim(r):
    y=copy.deepcopy(r)
    for t in y['events']:
        for z in t['trace']:
            if z['event']=='tool'and z['name'].endswith('__read_source'):
                v=z.get('value',{})
                if not v.get('output'):continue
                try:val=json.loads(v['output'])
                except ValueError:continue
                if val.get('url','').startswith('https://docs.python.org/'):
                    entries=val.pop('passages',[])
                    val['text_digest']=digest(enc(entries))
                    val['terms']=[q for q in ['3.10','strict','zip']if q in str(entries)]
                    v['output']=json.dumps(val,ensure_ascii=False)
    return y
def scores(complete=False):
    import hidden10
    data=preview();final={};checks={}
    for tag,r in data.items():
        final[tag]=trim(r)
        f=H/'checks'/(tag+'.json')
        if tag[:2] in ('02','04'):
            if not f.exists():save(f,dict(observed=hidden10.hidden(r),receipt=digest(enc(r))))
            q=read(f);assert q['receipt']==digest(enc(r));checks[tag]=q['observed']
    x,y=summary(final,checks,complete)
    assert all(g['passed']==judge10.grade(data[k],checks.get(k,{}))['passed']for k,g in x.items())
    if complete:
        for name,val in [('sessions',final),('grades',x),('results',y),('hidden',checks)]:save(OUT/(name+'.json'),val)
        import csv
        with (OUT/'results.csv').open('w',encoding='utf8',newline='')as f:
            labels=['id','family','scope','arm','passed','seconds','tokens','calls','stop','tools','changed','checked_cases','delivery']
            w=csv.DictWriter(f,labels,extrasaction='ignore');w.writeheader()
            for k,v in sorted(x.items()):w.writerow(v)
    return x,y
if __name__=='__main__':
    g,t=scores('--publish'in sys.argv)
    for k,v in g.items():print(k,v['stop'],round(v['seconds'],1),v['checked_cases'],[a for a,z in v['checks'].items()if not z])
    print(t['table']['primary'],t['repeat'])
