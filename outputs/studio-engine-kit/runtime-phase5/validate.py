"""Check released Phase 5 evidence offline with python -I -B -S validate.py."""
from pathlib import Path
from collections import Counter
import json, hashlib, re, runpy
BASE=Path(__file__).resolve().parent

def read(name):
    return json.loads((BASE/(name+'.json')).read_bytes())

def check(ok, reason):
    if not ok:
        raise ValueError(reason)

def runtime():
    matrix=read('matrix')
    check(hashlib.sha256((BASE/'projects.py').read_bytes()).hexdigest()==matrix['inputs'],'changed prompts')
    definitions=runpy.run_path(str(BASE/'projects.py'))
    for job, pins in matrix['tasks'].items():
        check(definitions['pins'](job)==pins,'fixture '+job)
    jobs=read('live')
    check([[z['id'],z['arm'],z['job']]for z in jobs]==matrix['order'],'order')
    check([j['arm']for j in jobs]==['installed','standard','expanded','expanded','standard','installed'],'crossover')
    for job in jobs:
        arm=job['arm']
        expected=matrix['tasks'][job['job']]
        check(set(job['starts'])=={matrix['installed'if arm=='installed'else'candidate']},'worker')
        check(job['expected']==expected['terms'],'expected terms')
        check(all(t in job['expected']for t in job['found']),'proposed terms')
        check(job['attempted_shell']==any(a['name']=='run_shell_command'for a in job['tools']),'scope')
        check(job['verified']==any(a['name']=='verify_text_file'and a['ok']for a in job['tools']),'tool result')
        check(all(not (a['denied'] and a['ok']) for a in job['tools']),'denied result')
        check(job['service_ms']<=job['milliseconds'],'timing')
        trace='\n'.join(job['trace'])
        returns=[]
        last=0
        for r in job['calls']:
            check(r['prompt']>=r['cached']>=0 and r['generated']>=0,'token counts')
            check(r['read_ms']>=0 and r['decode_ms']>=0,'clocks')
            if 'event'in r:
                check(r['event']['role']==r['role'],'role')
                check(r['client'] or r['event']['outcome']=='interrupted','unpaired work')
                if r['event']['intent']==3:
                    returns.append((last,r['cached']))
            if r['role']=='main':
                last=r['prompt']
        if arm=='expanded':
            restored=[int(n)for n in re.findall(r'STUDIO_LANE return=(\d+)',trace)]
            check(returns and all(a==b and a>24576 for a,b in returns),'partial restore')
            check(restored==[b for _,b in returns],'native positions')
            captures=re.findall(r'bytes=(\d+) capacity=(\d+) headroom=Some\(\((\d+), (\d+)\)\) admitted=true',trace)
            check(len(captures)==len(returns),'guards')
            for a in captures:
                n,cap,phys,commit=map(int,a)
                check(0<n<=cap<=960*2**20 and n+2**31<=min(phys,commit),'memory')
                check('copy=Ok('+str(n)+')'in trace,'native copy')
        elif arm=='standard':
            check('Err(Size)'in trace and 'STUDIO_LANE return=' not in trace,'old limit')
        else:
            check('STUDIO_INK_PREFIX saved 'in trace and 'STUDIO_LANE'not in trace,'installed')
    return jobs

def search():
    qs=read('public-queries')
    check(len(qs)==48 and Counter(row[-1] for row in qs)=={'exposed':24,'fresh':24},'queries')
    for arm,expected in [('old',[(9,10),(5,10)]),('new',[(9,11),(6,11)]),('shipped',[(10,13),(6,11)])]:
        rows=read(arm)
        check(len(rows)==len(qs),'row count')
        for row,(key,query,domain,allowed,terms,group)in zip(rows,qs):
            check((row['case'],row['group'],row['arm'])==(key,group,arm),'query identity')
            check(len(row['leads'])<=3,'cutoff')
            for lead in row['leads']:
                host=lead['host']
                ok=any(host==s or host.endswith('.'+s) for s in allowed.split('|'))
                check(lead['hit']==(ok and lead['matched']==terms),'publisher and terms')
        for g,want in zip(('exposed','fresh'),expected):
            top=[r['leads'] for r in rows if r['group']==g]
            check((sum(bool(a)and a[0]['hit']for a in top),sum(any(b['hit'] for b in a) for a in top))==want,'public result')
    control=read('controlled')
    base=control['dev']['installed']
    for k,n in [('installed',26),('first',33),('revised',38)]:
        d=control['dev'][k]
        check(d['pins']==base['pins'] and d['total']==38 and d['passed']==n==sum(not v for v in d['ids'].values()),'dev')
        check(d['metrics']['evidence_guard']==[38,38],'lead versus evidence')
    for k,n in [('installed',37),('broad',27),('narrow',37)]:
        check(sum(r==1 for group in control['previous'].values()for r in group[k])==n,'retention')
    r=read('reading')
    check(r['baseline']['lock_sha256']==r['anchored']['lock_sha256'],'snapshot pin')
    for key,n in [('baseline',11),('anchored',12)]:
        entries=r[key]['receipts']
        check(len(entries)==12 and len({x['source']for x in entries})==6,'documents')
        check([x['id']for x in entries]==[q['id']for q in read('questions')],'reader order')
        check(sum(x['pass']for x in entries)==n,'evidence')
        check(all(set(x['support'])<=set(x['returned'])for x in entries),'block provenance')

def controls():
    t=read('transport')
    check(t['prior']['probe_sha256']==t['revised']['probe_sha256'],'probe revision')
    for k,n in [('prior',12),('revised',22)]:
        check(t[k]['passed']==n==sum(a=='pass'for a in t[k]['cases'].values()) and t[k]['ran']==22,'transport')
    q=t['timing']
    check(q['attempts']==45 and q['failures']==0,'repeat')
    check(not t['before_chunks']['client_incomplete_read'] and t['after_chunks']['client_incomplete_read'],'chunking')
    for key,n in [('installed',80),('revised',96)]:
        items=read('scope')[key]
        check(len(items)==96 and len({x['n']for x in items})==12,'scope test count')
        check(sum(x['expected']==x['blocked'] for x in items)==n,'tool exclusions')

def summary(jobs):
    check(len(jobs)==6,'jobs')
    check(all(j['terminal']=='completed' and j['bytes_match'] and j['expected']==j['found']for j in jobs),'effect')
    check(sum(j['verified_line'] for j in jobs)==5 and all(j['verified'] and j['calculator'] for j in jobs),'readback')
    check(len([j for j in jobs if j['attempted_shell']])==3,'shell proposals')
    check(sum(t['name']=='run_shell_command' and t['ok'] for j in jobs for t in j['tools'])==2,'scope outcomes')
    check(sum(not c['client'] for j in jobs for c in j['calls'])==1,'late receipts')
    for arm,clock,returns,decisions in [('installed',698150,213955,2),('standard',915480,348574,3),('expanded',456750,6559,2)]:
        chosen=[j for j in jobs if j['arm']==arm]
        check(sum(j['milliseconds']for j in chosen)==clock,'wall')
        check(sum(j['approvals']for j in chosen)==decisions,'approval')
        check(sum(c['read_ms']for j in chosen for i,c in enumerate(j['calls'])
                  if i and c['role']=='main' and j['calls'][i-1]['role']=='review')==returns,'returns')
    check(sum(len(j['calls'])for j in jobs)==43,'requests')

def dashboard():
    text=(BASE/'index.html').read_text('utf8')
    obj=json.loads(text.split('id="study">',1)[1].split('</script>',1)[0])
    index={'live':'live','old':'old','shipped':'shipped','questions':'questions','queries':'public-queries',
           'reading':'reading','transport':'transport','scope':'scope','controlled':'controlled'}
    for k,stem in index.items():
        check(obj[k]==read(stem),stem+' panel')

def finals():
    proof=read('final')
    for case in proof['cancellation']:
        check(case['state']=='cancelled' and case['phase']=='idle' and case['unchanged'],'control unchanged')
        check(any('return=14079' in item for item in case['native']),'cancel during return')
        check(case['events'][2]['outcome']=='interrupted','retired pending completion')
    peer=proof['second']
    check(peer['cache']==[0] and peer['dialogs']==2 and peer['percent_correct'],'new client')
    a,b=proof['read']
    check(a['body_digest']==b['body_digest'] and not a['revision'] and b['revision'],'version evidence')
    for r,n in [(a,22),(b,16)]:
        check(r['total_calls']==r['pages']==1 and r['cited'] and r['keyword_correct'],'live answer')
        check(r['shell_exclusion'] and r['unchanged'],'file effects')
        check((r['shown'],r['total'])==(n,618),'block counts')
        check(all(z in r['receipt_reply']for z in (str(n),'618','partial')),'audit')
    check(all(d['limit']==256 and d['effort']=='none'for d in proof['review_effort']),'classifier')

if __name__=='__main__':
    finals()
    summary(runtime())
    controls()
    search()
    dashboard()
    print('Phase 5 verified. Six Studio tasks, 43 requests, 48 public searches, 38 controlled prompts, 12 passage tests.')
