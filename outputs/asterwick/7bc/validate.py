"""Recompose synthetic requests and grades. This script cannot start inference."""
import sys, json, hashlib, subprocess, runpy, re
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import treatment,projects,choices,catalog,archive_case,broker_case,stress_item

def need(value,reason):
    if not value:raise ValueError(reason)

def sha(name):
    return hashlib.sha256((D/name).read_bytes()).hexdigest()

def data(name):
    return json.loads((D/(name+'.json')).read_bytes())

def decisions(label):
    panel=data('panel')
    v=data(label)
    primary=label=='judgment'
    names=treatment.ARMS if primary else ('native',)
    need(len({c['id']for c in panel})==24 and Counter(c['want']for c in panel)=={'direct':8,'retrieve':8,'ask':8},'membership')
    plan=treatment.ordered(panel) if primary else [(p,'native')for p in panel]
    pin=v['lock']
    need(pin['panel']==sha('panel.json') and projects.digest(plan)==pin['cases'],'question digest')
    need(pin['fixture']==sha('treatment.py' if primary else 'catalog.py'),'fixture version')
    need(pin['pins']=={k:sha(k)for k in ('projects.py','choices.py','treatment.py','plan.md')},'shared protocol')
    need(len(v['runs'])==len(plan)==pin['attempts'] and v['requests']==sum(len(r['calls'])for r in v['runs']),'coverage')
    for (p,m),r in zip(plan,v['runs']):
        need((p['id'],m,p['want'])==(r['id'],r['mode'],r['condition']),'schedule')
        packet=treatment.build(p,m) if primary else catalog.packet(p)
        need(p['response'] not in json.dumps(packet),'no leak')
        need(r['calls'][0]['initial']==projects.digest(packet),'request receipt')
        need(choices.outcome(p,r['actions'],r['handoff'],r['finish'])==r['metrics'],'grade')
        need(len(r['calls'])==len(r['trace'])<=4 and sum(c['tokens']for c in r['calls'])<=768,'limits')
        need(all(0<=c['cached']<=c['prompt']for c in r['calls']),'cache count')
        need(r['trace'].count('menu')<=1,'at most one reveal')
        if primary and m in ('immediate','reminder'):
            need('menu'not in r['trace'],'schema already present')
        if r['actions'] and 'invalid'not in r['actions']:
            need('call'in r['trace'],'action receipt')
    def tally(t):
        rows=[r for r in v['runs']if r['mode']==t]
        flags=lambda k:sum(r['metrics'][k]for r in rows)
        return [flags('complete'),flags('route'),flags('form'),sum(r['metrics']['route']for r in rows if r['condition']=='retrieve')]
    counts=[tally(n) for n in names]
    if primary:need(counts==[[5,9,14,8],[7,11,15,8],[9,13,13,8],[13,19,14,7]],'cell counts')
    print(label,'complete, route, form, necessary',counts)
    return counts

def press(label):
    v=data(label)
    cap=768 if label=='broker'else 2048
    need(v['lock']['fixture']==sha('broker_case.py'),'source fixture')
    need(v['lock']['order']==[[i['project'],i['arm']]for i in v['runs']],'order')
    for x in v['runs']:
        records=x['records']
        need(len(records)==6,'six jobs')
        if x['arm']=='planned':
            need([e['intent']for e in x['events']]==[1,2,3,2,3,1],'paused protocol')
            need(all(e['outcome']=='complete'for e in x['events']),'completion')
            need(records[-1]['switched'] and not records[-1]['cached'],'other client')
        else:need(not x['events'],'stock worker')
        prior=[]
        for i,r in enumerate(records):
            request,answer=broker_case.build(x['project'],i,prior)
            request['max_tokens']=cap
            digest=hashlib.sha256(json.dumps(request,separators=(',',':')).encode()).hexdigest()
            need(r['request']==digest and r['step']==i,'broker bytes')
            need(r['expected']==answer and r['answer']==r['raw'].strip(),'receipt')
            need(r['exact']==(r['answer']==answer and r['finish']=='stop'),'broker grade')
            need(r['generated']<=cap and r['cached']<=r['prompt'],'request budget')
            prior.append(r['raw'])
        print(label,x['project'],x['arm'],sum(r['exact']for r in records),round(sum(r['seconds']for r in records),3))
    for project in {r['project']for r in v['runs']}:
        a,b=[r['records']for r in v['runs']if r['project']==project]
        need([r['request'] for r in a]==[r['request'] for r in b],'mismatched prompts')

def books():
    v=data('archive')
    need(v['lock']['fixture']==sha('archive_case.py'),'archive generator')
    for k,run in zip(('duplicate','covered'),v['runs'],strict=True):
        need(run['condition']==k and run['exclusive'],'single run')
        rows=run['rows']
        need([r['job']for r in rows]==list(archive_case.ORDER),'sequence')
        for i,r in enumerate(rows):
            item,target=archive_case.request(r['job'],rows[0]['raw'])
            need(r['input']==archive_case.fingerprint(item),'history')
            need(r['answer']==r['raw'].strip().lower() and r['correct']==(target==r['answer']),'archive answer')
            need(r['reused']<=r['positions'] and r['positions']>=(5 if r['job']=='detour'else 131072),'length')
            need(all(0<=b<=m==4*2**30 for n,b,m,d in r['memory_events']),'host bound')
            need(k=='covered' or not r['skips'],'policy isolation')
        need(rows[4]['reused']<=256,'stale')
        print(k,sum(r['correct'] for r in rows),sum(r['wall_ms']for r in rows)/1000)
    need([p['input']for p in v['runs'][0]['rows']]==[p['input']for p in v['runs'][1]['rows']],'archive input change')

def links():
    subprocess.run([sys.executable,'-I','-B','-S',str(D/'check.py')],cwd=D,check=True)
    d=data('navigation')
    need([r['id']for r in d]==[r['id']for r in data('summary')['rows']],'same sample')
    need(all(r['requests']==0 and r['turn_limited']for r in d),'no new traffic')
    need(sum(bool(r['before'])for r in d)==1,'previous exposure')
    need(sum(bool(r['after']and r['after']<=r['shown']<=12)for r in d)==4,'link visibility')
    need(sum(bool(r['after']and e['control']['live'])for r,e in zip(d,data('summary')['rows']))==3,'covered controls')

def follow():
    old=data('archive')
    x=data('detour')
    need(x['lock']['engine']==x['build']['hash'] and x['lock']['inputs']==old['lock']['inputs'],'remedy and reference')
    need(x['lock']['fixture']==sha('archive_case.py'),'unchanged stimulus')
    run=x['session']['rows']
    for a,b in zip(old['runs'][0]['rows'],run,strict=True):
        need((a['job'],a['input'])==(b['job'],b['input']),'new input mismatch')
        need(b['correct']==(archive_case.request(b['job'])[1]==b['answer']),'remedy grade')
        need(all(0<=v<=cap==4294967296 for _,v,cap,_ in b['memory_events']),'memory threshold')
    need(run[4]['reused']<=256,'stale amendment')
    print('Detour replay',sum(r['correct']for r in run),sum(r['wall_ms']for r in run)/1000)

def contrasts():
    case={p['id']:p for p in data('panel')}
    rows=data('judgment')['runs']+data('native')['runs']
    keys=[*treatment.ARMS,'native']
    for k,count in zip(keys,[7,9,10,14,8]):
        arm=[r for r in rows if r['mode']==k]
        def relaxed(r):
            reply=r['handoff'].strip().replace('**','')
            return choices.outcome(case[r['id']],r['actions'],reply,r['finish'])['complete'] if r['condition']!='ask' else r['metrics']['complete']
        need(sum(relaxed(r)for r in arm)==count,'unbolded comparison')
    need([r['id']for r in rows if r['condition']=='retrieve' and not r['metrics']['route']]==['f15'],'only necessary miss')
    need(len(rows)==120 and data('native')['requests']==64 and data('judgment')['requests']==202,'trial counts')
    need(all(r['finish']=='length' or 'SHELL' in r['handoff']for r in rows if r['id']=='f18'),'missed binding correction')

def figure():
    keys=['archive','judgment','native','panel','broker','retry','summary','navigation','stress','second','detour']
    html=(D/'index.html').read_text('utf8')
    entries=re.findall('<script type="application/json" id="data">(.*?)</script>',html,re.S)
    need(len(entries)==1 and json.loads(entries[0])=={k:data(k)for k in keys},'embedded records')
    need("default-src 'none'" in html and html.count('data-to="')==4,'local explorer')
    for link in re.findall('href="([^"]+)"',html):
        need((D/link).resolve().is_relative_to(D.parents[2]) and (D/link).is_file(),'link missing')

def cancellation():
    for name in ('stress','second'):
        v=data(name)
        need(v['lock']['fixture']==sha('stress_item.py'),'color cards')
        need(v['lock']['worker']==data('broker')['lock']['binaries'][0],'planned worker')
        if name=='second':need(v['lock']['positive_control']==sha('broker_case.py'),'restore control')
        rows=v['records']
        need([r['topic']for r in rows]==['original','decline','cancel','queued_new_owner','second_decline','expired','red','blue','final'],'challenge shape')
        need([r['intent'] for r in v['events']]==[1,2,3,1,2,1,0,0,1],'binding')
        for i,(r,e)in enumerate(zip(rows,v['events'])):
            if i==2:
                need(e['outcome']=='interrupted' and r['waiting'] and r['exited'],'owner and cancellation')
                continue
            need(e['outcome']=='complete' and r['exact']==(r['answer']==r['expect'] and r['finish']=='stop'),'transport vs answer')
            if i in (6,7):
                need(r['worker_gone'] and e['role']=='unbound','no old state from image')
        need(rows[5]['expired_replaced'],'expiry')
        need(rows[3]['cached']==0 and rows[3]['exact'],'next caller')
        print(name, sum(bool(r.get('exact'))for r in rows),'correct. Restored at interruption',rows[2]['reused'])

if __name__=='__main__':
    need(sys.version_info>=(3,10)and __debug__,'use Python 3.10+ without optimization')
    treatment.dry()
    catalog.dry()
    decisions('judgment')
    decisions('native')
    contrasts()
    press('broker')
    press('retry')
    books()
    follow()
    cancellation()
    links()
    figure()
    print('Asterwick qualification checks passed. No model, internet connection or private profile required.')
