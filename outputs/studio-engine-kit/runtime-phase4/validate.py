"""Offline replay of Studio 04. No network, model or third-party dependencies."""
from pathlib import Path
import hashlib, json, re

BASE=Path(__file__).resolve().parent

def read(name):
    return json.loads((BASE/(name+'.json')).read_bytes())

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def runtime():
    pins=read('build')
    check(hashlib.sha256((BASE/'fixtures.py').read_bytes()).hexdigest()==pins['fixtures'],'fixture mismatch')
    runs=read('engine')
    order=['installed','standard','wide','wide','standard','installed']
    check([r['arm']for r in runs]==order,'crossover')
    for sample in ('tide','press'):
        trio=[r for r in runs if r['family']==sample]
        check(len(trio)==3 and [x['position']for x in trio]==([1,2,3]if sample=='tide' else [4,5,6]),sample)
        for field in ('digest','input','expected','output','step'):
            check(len({tuple(r[field]for r in job['calls']) for job in trio})==1,'mismatched '+field)
    for r in runs:
        arm=r['arm']
        launch=r['launch']
        check(launch['binary']==pins['installed' if arm=='installed' else 'binary'],'wrong engine')
        check(launch['context']==65536 and launch['enabled']==(arm=='wide'),'wrong profile')
        calls=r['calls']; rows=r['trace']
        check(len(calls)==5 and all(y['correct'] and y['output']==y['expected'] and y['finish']=='stop'for y in calls),'incomplete')
        check(all(c['input']>24576 for c in calls[::2]),'short control')
        used=[c['reused']for c in calls]
        expected=[calls[0]['input'],calls[2]['input']]if arm=='wide' else [4096 if arm=='installed'else 0]*2
        check(used==[0,0,expected[0],0,expected[1]],'return')
        trace='\n'.join(rows)
        if arm=='standard':
            check('Err(Size)' in trace and trace.count('miss=Empty')==2,'size limit')
        else:
            restored=re.findall(r'(?:STUDIO_LANE return=|STUDIO_INK_PREFIX restored )(\d+)',trace)
            check([int(v)for v in restored]==expected,'trace')
        if arm=='wide':
            ok=re.findall(r'bytes=(\d+) capacity=(\d+) headroom=Some\(\((\d+), (\d+)\)\) admitted=true',trace)
            check(len(ok)==2,'capture')
            for a in ok:
                size,cap,physical,commit=map(int,a)
                check(0<size<=cap<=960*2**20 and min(physical,commit)>=size+2**31,'admission')
                check('copy=Ok('+str(size)+')'in trace,'byte match')
    for arm,ms,tail,reader in [('installed',664847,420191,350705),('standard',722446,485475,407926),('wide',320272,80676,5683)]:
        group=[r['calls'] for r in runs if r['arm']==arm]
        check(sum(x['milliseconds']for job in group for x in job)==ms,'wall')
        check(sum(x['milliseconds']for job in group for x in job[1:])==tail,'interruption')
        check(sum(x['read_ms']for job in group for x in job[2::2])==reader,'input')

def retrieval():
    d=read('entity')
    for group,key,val in [('main','baseline',(6,23,24,1)),('main','release4',(22,24,24,4)),
                          ('transfer','baseline',(2,7,7,0)),('transfer','release4',(7,7,7,0)),
                          ('confirmation','baseline',(2,15,17,0)),('confirmation','candidate',(4,16,17,0)),
                          ('confirmation','release4',(8,17,17,0))]:
        result=d[group][key]
        check(result['hash']==d[group]['baseline']['hash'],'changed set')
        sums=result['summary']
        check(tuple(sums[k]for k in ('top1','top3','any','correct_gap'))==val,group)
        cases=result['cases']
        check(len(cases)==len(result['reversed'])==sums['n'],'counts')
        check(sum(row['rank']==1 for row in cases)==val[0],'first')
        check(sum(0<(row['rank']or 999)<=3 for row in cases)==val[1],'three')
        check(sum('+'in row['grade'] for row in cases)==val[2],'any')
        check(sum(row['correct']for row in cases)==val[0]+val[3],'overall')
    qs=read('public-queries')
    web=read('ranked')
    check(len(qs)==24 and len(web)==48,'web cases')
    for name,_,domain,hosts,terms,_ in qs:
        matched=[row for row in web if row['case']==name]
        check(sorted(row['arm']for row in matched)==['new','old'],'pairing')
        for row in matched:
            check(len(row['leads'])<=3,'rank cutoff')
            for hit in row['leads']:
                valid=any(hit['host']==h or hit['host'].endswith('.'+h) for h in hosts.split('|'))
                check(hit['hit']==(valid and hit['matched']==terms),'hit')
    for arm,first,anywhere in [('old',7,9),('new',9,10)]:
        bins=[row['leads'] for row in web if row['arm']==arm]
        check(sum(bool(h)and h[0]['hit']for h in bins)==first,'first public')
        check(sum(any(t['hit']for t in h)for h in bins)==anywhere,'public top 3')
    for mode, expected in [('new',True),('old',False)]:
        row=read('rendered')[mode]
        check(all(row[field]==expected for field in ('names','last','overview')),'sections')


def dialogue():
    probes=read('protocol-cases')
    check(len(probes)==len(set(x['case']for x in probes))==19,'probe count')
    check(sum(bool(p['prior_intrusions'])for p in probes)==14,'baseline context')
    check(all(not p['revised_intrusions'] and not p['revised_missing']for p in probes),'context')
    trials=read('turns')
    for key,items in trials.items():
        for t in items:
            check(t['label'] in read('dialogue') and t['duration']>=0,'turn')
            check(len(t['requests'])==t['reviews']+len(t['frames']),'request count')
            check(all(0<=r['cached']<=r['prompt'] and r['generated']>=0 for r in t['requests']),'tokens')
            for f in t['frames']:
                if f['has_session_scope']:
                    check(not any(f[k] for k in ('has_profile_path','has_recall','tools','host_receipt')),'ambient input')
                    check(all(r in ('system','user','assistant') for r in f['roles']),'scope role')
            if 'short_reply' in t:
                check(hashlib.sha256(t['short_reply'].encode()).hexdigest()==t['answer_digest'],'reply')
    for k in ['first','rescope','other']:
        t={r['label']:r for r in trials[k]}
        check(t['badge']['short_reply']=='AZURE-41','old reference')
        check(t['probe']['short_reply']=='UNKNOWN','new start')
        check(t['remember']['short_reply']=='INDIGO-62','continuity')
        for label in ['probe','next','remember']:
            f=t[label]['frames'][0]
            check(f['has_session_scope'] and 'AZURE-41' not in f['markers'] and not f['has_previous_mention'],'old fact')
        if k=='other':
            check(t['probe']['model']=='inkling2-mini-local','model')
            continue
        check(t['after']['short_reply']=='INDIGO-62' and t['after']['frames'][0]['markers']==['INDIGO-62'],'restart')
        check(t['original']['short_reply']=='AZURE-41' and t['original']['frames'][0]['tools']==0,'restore text')
        check(t['post']['frames'][0]['tools']==38 and not t['post']['frames'][0]['has_session_scope'],'normal')
    for k in ('tone','casual'):
        t={r['label']:r for r in trials[k]}
        check(t['name']['words']==1 and t['expand']['words']==3,'format')
        check(t['once']['short_reply']=='UNKNOWN' and t['once']['frames'][0]['markers']==[],'one answer')
        check(t['oldagain']['short_reply']=='POPPY-23','restore on next')
    t={r['label']:r for r in trials['publisher']}
    check(t['explain']['frames'][0]['host_receipt'] and not t['explain']['tools'],'audit')
    check(t['scope']['tools']==['search_sources']*4,'missing evidence')
    first=read('stopped')
    check(first['complete'] is False and len(first['calls'])==first['requests']==14,'stopped')
    check(sum(r['status']!='pending' for r in first['calls'])==first['returned']==12 and
          all(not r['leads'] for r in first['calls']),'failed search')
    mid=read('intermediate')
    check(not mid['complete'] and mid['returned']==12 and len(mid['events'])==mid['requests']==13,'second attempt')
    page=mid['page']
    check(page['old']==dict(total=38,shown=6,matched=0,first=False) and
          page['new']==dict(total=38,shown=4,matched=2,first=True),'links')
    last={r['label']:r for r in trials['release']}
    check(last['reaudit']['frames'][0]['host_receipt'] and not last['reaudit']['tools'],'last audit')
    check(last['lateReset']['short_reply']=='UNKNOWN' and last['lateReset']['frames'][0]['roles']==['system','user'],'combined')
    check(not last['consent']['requests'] and last['probe2']['short_reply']=='HAZEL-78','ambiguous exit')
    check(last['probe2']['frames'][0]['has_session_scope'] and not last['notguess']['tools'],'normal exit')
    check(sum(map(len,trials.values()))==61 and sum(len(r['requests'])for group in trials.values() for r in group)==81,'totals')
    live=trials['links']
    check(live[0]['tools']==['search_sources','read_source'] and not live[1]['tools'],'live sequence')
    p=read('page')
    check(p['called_full_read'] and p['coverage']=='selected_passages' and p['shown']==16 and p['total']==99,'overclaim')
    check(p['evidence_blocks']==[74,75] and p['observation_in_answer'],'source')
    check(p['cpu_receipt']['blockCounts']==['Read 1 returned 16 of 99 extracted blocks'] and p['cpu_receipt']['partial']==1,'receipt')
    return trials

def panel():
    text=(BASE/'index.html').read_text('utf-8')
    data=json.loads(text.split('id="records">',1)[1].split('</script>',1)[0])
    for field,stem in dict(turns='turns',probes='protocol-cases',entity='entity',web='ranked',
                           questions='public-queries',engine='engine').items():
        check(data[field]==read(stem),'dashboard '+field)
    check(data['notes'].keys()==data['turns'].keys(),'dashboard notes')

if __name__=='__main__':
    runtime()
    retrieval()
    completed=dialogue()
    panel()
    print('Phase 4 verified. 19 boundary probes, 58 entity cases, 24 public questions,',
          sum(map(len,completed.values())),'completed turns, 30 direct requests.')
