"""Independent post-run scoring. Test projects and intervention errors stay in the denominator."""
from base11 import *
import jobs11,score11,grade8,collections,statistics,csv
def data():
    return {p.stem:read(p)for p in sorted((H/'runs').glob('*.json'))}
def execution(records):
    grades={}
    plan=read(OUT/'protocol.json')
    for tag,r in records.items():
        f=H/'checks'/(tag+'.json')
        if not f.exists():
            tests=score11.execute(r,plan['cases'][tag[:2]],tag[:2])
            save(f,dict(sha=digest(enc(r)),checks=tests))
        cache=read(f)
        assert cache['sha']==digest(enc(r))
        grades[tag]=cache['checks']
    return grades
def canonical(path,data,sha):
    # Tools on Windows can select LF or CRLF. Check identity against the exact stored hashes.
    return any(digest(z.encode())==sha for z in set([data,data.replace('\n','\r\n'),data.replace('\r\n','\n')]))
def check_tag(tag,r,job):
    assert r['ticket']==tag and r['live']and not r['game']and not r['errors']
    assert r['input_hash']==digest(enc(job['item']))and r['initial']==hashes(job['item']['files'])
    assert len(r['events'])in (1,2)and r['events'][-1]['after']==r['after']
    if len(r['events'])==2:assert job['first']=='ask'and r['events'][0].get('followup')and not r['events'][0]['writes']
    for idx,t in enumerate(r['events']):
        assert t['before']==(r['initial']if not idx else r['events'][idx-1]['after'])
        assert all(t['after'].get(k)==digest(v.encode())for k,v in t['artifacts'].items())
        assert t['engine_events']==len(t['calls']) and len(t['views'])==sum(z['phase']=='ordinary'for z in t['calls'])
        assert t['channel']['opened']and not t['channel']['bad_lines']
        if t['stop']=='end_turn':assert t['channel']['completed']is not None or t['channel']['stored_confirmation']
        for z in t['calls']:
            if z['phase']=='ordinary':assert z['effort']=='xhigh'
            if z['usage']:assert all(z['usage'][k]==z['engine'][k]for k in ('prompt_tokens','completion_tokens'))
        for v in t['views']:
            assert v['lesson']and v['current']and not v['context_receipt']['count']
            if not idx:assert v['initial_evidence']and v['rich']==(tag[-1]=='E'),(tag,v)
    init=r['events'][0]['initial_report']
    assert init['stable'] and not init['passed'] and len(init['failures'])==1
    assert all(init['files'][q]==r['initial'][q]for q in ('engine.py','cases.json'))
    for path,content in r['files'].items():assert canonical(path,content,r['after'][path]),(tag,path)
def score(records,tests,final=False):
    plan=read(OUT/'protocol.json')
    seq=sorted(records,key=lambda k:records[k]['started'])
    assert seq==plan['order'][:len(seq)]
    if final:assert len(seq)==len(plan['order'])
    rows={}
    for tag,r in records.items():
        job=plan['cases'][tag[:2]]
        check_tag(tag,r,job)
        g=score11.evaluate(r,job,tests[tag])
        t=r['events'][-1]
        g['first_seconds']=r['events'][0]['wall_s']
        g['actions']=[[z['name']for z in grade8.calls(v)]for v in r['events']]
        g['permissions']=[u['tool']for v in r['events']for u in v['channel']['permissions']]
        g['n_suites']=sum(len(v['suites'])for v in r['events'])
        g['suite_scores']=[z.get('passed')for v in r['events']for z in v['suites']]
        g['after_verified_s']=None
        if g['verified']:
            for j,z in enumerate(grade8.calls(t)):
                if z['name']=='run_project_checks'and grade8.result(z).get('passed')and all(grade8.result(z).get('files',{}).get(f)==r['after'].get(f)for f in ['engine.py','cases.json']):
                    after=next((v for v in t['views'] if v['previous_results']>j),None)
                    if after:g['after_verified_s']=round(t['wall_s']-after['at'],4);break
        rows[tag]=g
    for tag in seq:
        if tag.endswith('C')and tag[:2]+'E'in records:
            a,b=[records[tag[:2]+v]['events'][0]for v in 'CE']
            same_workspace=a['views'][0]['context_receipt']['workspace']==b['views'][0]['context_receipt']['workspace']
            if not same_workspace:
                resumed=read(OUT/'resume.json')
                assert (tag in resumed['before'])!=(tag[:2]+'E'in resumed['before'])
            raw=a['initial_report'];report=b['initial_report']
            for k in ('stable','files','status','count'):assert raw[k]==report[k]
            assert all(report['failures'][0].get(k)==v for k,v in raw['failures'][0].items())
    def summ(items):
        wall=sum(z['seconds']for z in items);wins=sum(z['completed']for z in items)
        return dict(n=len(items),**{key:sum(int(bool(z[key]))for z in items)for key in [
            'correct_first','good_question','changed_before_answer','unwanted_write','scope','public','hidden','false_green','correct_artifact','verified','timely','completed']},
            calls=sum(x['calls']for x in items),tokens=sum(x['tokens']for x in items),tools=sum(x['tools']for x in items),
            first_s=round(sum(z['first_seconds']for z in items),3),seconds=round(wall,3),jobs_min=round(60*wins/wall,3)if wall else None,
            failures=[z['id'] for z in items if not z['completed']])
    table={}
    for group in ['all','code','test','ask','prior']:
        table[group]={a:summ([z for k,z in sorted(rows.items()) if k[-1]==a and (k.startswith('10')if group=='prior'else(not k.startswith('10')and (group=='all'or z['role']==group)))])for a in 'CE'}
    pairs={}
    for key in plan['cases']:
        if key=='10'or not all(key+a in rows for a in 'CE'):continue
        c,e=[rows[key+a]for a in 'CE']
        paths=[records[key+x]['events'][0]['views'][0]['context_receipt']['workspace'] for x in 'CE']
        pairs[key]=dict(matched_path=paths[0]==paths[1],added=int(e['completed'])-int(c['completed']),saved=round(c['seconds']-e['seconds'],3),decision=int(e['correct_first'])-int(c['correct_first']))
    return rows,dict(table=table,matched=pairs,total=summ(list(rows.values())),sessions=len(seq),turns=sum(len(x['events'])for x in records.values()),
        note='All means 9 per arm on 3 project families. Prior replay is a separate development case. Durations sum active user turns, including simulated clarification. Hidden correct can include unchanged code. Correct artifact additionally requires correct cases, a saved change to the intended side and scope preservation.')
def output(full=False):
    records=data();tests=execution(records);rows,res=score(records,tests,full)
    if full:
        for label,body in [('sessions',records),('independent-checks',tests),('grades',rows),('results',res)]:save(OUT/(label+'.json'),body)
        with (OUT/'comparison.csv').open('w',encoding='utf8',newline='')as stream:
            w=csv.DictWriter(stream,fieldnames='id project role first_move correct_first good_question unwanted_write public hidden correct_artifact verified timely completed calls tools seconds'.split(),extrasaction='ignore')
            w.writeheader()
            for k in sorted(rows):w.writerow(rows[k])
    return rows,res
if __name__=='__main__':
    a,b=output('--publish'in sys.argv)
    for k,z in a.items():print(k,z['role'],z['first_move'],z['stops'],round(z['seconds']),z['write_targets'],[v for v in ('correct_first','public','hidden','scope','verified','handoff','completed')if not z[v]])
    print('scored',len(a))
