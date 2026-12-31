"""Recheck Asterwick 7A/B records offline. Python 3.10+."""
import collections
from pathlib import Path
import re
import runpy
import sys
import subprocess
import hashlib
import json

ROOT=Path(__file__).resolve().parent
OUT=ROOT.parents[1]
sys.path.insert(0,str(ROOT))
PREV=OUT/'studio-engine-kit/runtime-phase6'
def read(k):
    return json.loads((ROOT/(k+'.json')).read_bytes())
def code(k):
    return runpy.run_path(str(ROOT/(k+'.py')))
def check(test,label):
    if not test:raise ValueError(label)
def hashcode(k):
    return hashlib.sha256((ROOT/(k+'.py')).read_bytes()).hexdigest()

def matrix():
    a=read('engine')
    pinned=a['pins']
    prior=json.loads((PREV/'runtime.json').read_bytes())
    script=runpy.run_path(str(PREV/'interrupt.py'))
    check(pinned['scripts']['interrupt.py']==hashlib.sha256((PREV/'interrupt.py').read_bytes()).hexdigest(),'fixture version')
    reference=next(e for e in prior if e['name']=='installed12')
    work=a['results']
    check([e['name'] for e in work]==['early_on','ordinary_off','installed','ordinary_on','early_off','revision','outsider'],'order')
    check(len({j['launch']['binary'] for j in work if j['name']!='installed'})==1,'binary confound')
    for j in work:
        first=j['records'][0]
        check(len(j['records'])==5 and j['elapsed_ms']==sum(v['wall_ms'] for v in j['records']),'request count')
        check(j['launch']['binary']==pinned['installed' if j['name']=='installed' else 'binary'],'pin')
        check(j['launch']['context']==65536 and j['launch']['model']=='inkling2-mini-local','family')
        check(max(r[1]for r in j['timing_samples'])==j['peak_gpu_mib'],'sampled peak')
        check(j['exact']==sum(r['exact']for r in j['records'])==5,'exact replies')
        index=[]
        def respond(messages,step):
            r=j['records'][len(index)]
            request=script['body'](messages,'inkling2-mini-local',768,True,12)
            check(script['fingerprint'](request)==r['request'] and r['step']==step,'mismatched payload')
            check(r['finish']=='stop' and r['answer_hash']==script['fingerprint'](r['expected']),'answer')
            check(r['prompt']>=r['cached']>=0 and r['read_ms']>=0 and r['decode_ms']>=0,'receipt fields')
            index.append(step)
            return {'choices':[{'message':{'content':r['expected']},'finish_reason':'stop'}]}
        regenerated=script['exercise'](respond,j['mode'],j['rows'],j['seed'])
        check(len(index)==5 and regenerated['exact']==5,'reconstructed answers')
        trace='\n'.join(j['trace'])
        name=j['name']
        if name!='installed':
            mark=re.search(r'ASTER_RESERVE planned=(\d+) total=(\d+) first=(\d+)',trace)
            check(mark and int(mark[2])==first['prompt'] and int(mark[3])==first['prompt']//4,'boundary')
            check(int(mark[1])==(first['prompt']if j['arm'].startswith('early')else 0),'planning')
        if name not in ('revision','outsider'):
            check([r['request'] for r in j['records']]==[r['request']for r in reference['records']],'historical identity')
        hits=[r['cached'] for r in j['records'][2::2]]
        if name.endswith('_on'):
            check(hits==[r['prompt'] for r in j['records'][:3:2]],'exact restore')
            check(hits==[int(k)for k in re.findall(r'STUDIO_LANE return=(\d+)',trace)],'trace count')
        elif name=='installed':
            check(hits==[4096]*2,'native')
        else:
            check(hits==[0,0]and 'STUDIO_LANE return='not in trace,'unexpected reuse')
        if name in ('revision','outsider'):
            check(('miss=Changed'if name=='revision'else'miss=Owner')in trace,'mismatch control')
    data={j['name']:j for j in work}
    totals=[data[k]['elapsed_ms']for k in ('installed','ordinary_off','early_off','ordinary_on','early_on')]
    check(totals==[379560,399024,399974,171787,180185],'published timings')
    check(sum(r['exact'] for r in work)==35,'full series')
    control,_,_,on,early=totals
    check(control>on and (control-early)/(control-on)>=.90,'time screen')
    check(data['early_on']['peak_gpu_mib']-data['installed']['peak_gpu_mib']<=256,'peak screen')


def public():
    d=read('web')
    for split,n,eligible in [('dev',8,8),('transfer',8,5),('confirmation',12,8)]:
        group=d[split]['runs']
        base=group['installed']['cases']
        check(len(base)==n and len({r['id'] for r in base})==n,'panel')
        for label,run in group.items():
            metrics=run['metrics']
            check([r['id']for r in run['cases']]==[r['id'] for r in base],'membership')
            check(metrics['questions']==n and not metrics['answers_tested'],'no inferred answer')
            check(all(r['metrics']['safe'] and r['metrics']['scope'] for r in run['cases']),'scope')
            for name in ['top1','top3','reference3']:
                check(sum(r['metrics'][name]for r in run['cases'])==metrics[name],'topic')
            for name in ('control','retrieved'):
                for k in ('opened','live','indexed'):
                    check(sum(r['metrics'][name][k]for r in run['cases'])==metrics[name][k],'read')
            check(metrics['control']['live']==eligible,'direct control')
            check(metrics['retrieved']['live']<=metrics['retrieved']['opened']<=metrics['top3'],'coverage')
            if label in ('installed','select','locked','second','linkindex'):
                check(run['replayed'],'replay check')
        check(group['installed']['metrics']['top3']==0,'original leads')
        test=group['locked' if split=='confirmation'else 'select']['metrics']
        check(test['retrieved']['live']==(5 if split=='dev'else 0),'primary result')
    check(d['confirmation']['runs']['locked']['metrics']['top3']==2,'second trial')


def cancel():
    simulated=read('cpu')
    live=read('cancel')
    for label in ['prior','revised']:
        events=simulated[label]['observations']
        check(len(events)==13,'broker fixtures')
        for action in ('review_pre','review_partial','general_pre','general_partial'):
            row=events[action]
            check(row['ok']==row['fresh_worker']==row['exited_before_release']==(label=='revised'),'worker release')
        for k in ['queued_disconnect','ink_reuse','error','qwen_reuse','qwen_disconnect','halt','completed']:
            check(events[k]['ok'],'healthy path')
        for k in ['completed','abort_fin','abort_reset']:
            check(events[k]['served']==16 and events[k]['wrong_forward']==0,'drain')
        before=label=='prior'
        trial=live['brokerprior' if before else 'brokercandidate']
        check(trial['hash']==simulated[label]['broker'],'broker identity')
        check(trial['released']==trial['exit_at_unlock']==trial['reloaded']==(not before),'owned instance')
        check(all(trial[k]['exact']for k in ('cold','warm','next_job','last')),'healthy responses')
    for k in ['cooperativedecode','cooperativeprompt']:
        r=live[k]
        check(r['observed'] and not r['served_late'] and r['next_job']['exact'],'cooperative release')
    check(live['brokerprior']['post_abort_ms']==26955 and live['brokercandidate']['post_abort_ms']==10662,'interruption clock')

def judgment():
    base=read('judgment')
    test=code('projects')
    plan=test['plan']()
    check(test['digest'](plan)==base['protocol']['cases'] and hashcode('projects')==base['protocol']['fixture'],'frozen projects')
    check(len(base['runs'])==len(plan)==54 and base['requests']==108,'attempts')
    for (p,m),r in zip(plan,base['runs']):
        check((p['id'],m)==(r['id'],r['mode']),'order')
        check(test['digest'](test['body'](p,m))==r['calls'][0]['initial'],'input')
        check(test['review'](p,r['actions'],r['handoff'],r['finish'])==r['metrics'],'grade')
        check(r['actions']==[p['record']]and len(r['calls'])==2,'lookup')
        check(r['metrics']['support'] and r['metrics']['form'],'answer')
        check(r['metrics']['complete']==(p['condition']=='retrieve'),'route')
        check(sum(c['tokens']for c in r['calls'])<=768,'answer allowance')
    return len(plan)


def advanced():
    choices=code('choices')
    projects=code('projects')
    fixture=read('continuation')
    extra=read('continuation-results')
    roster=choices['ordered'](fixture)
    check(len(roster)==len(extra['runs'])==64,'extra conditions')
    check(hashcode('choices')==extra['locked']['sha']==extra['protocol']['fixture'],'treatment')
    check(projects['digest'](roster)==extra['protocol']['cases'],'question set')
    check(collections.Counter(p['want'] for p in fixture)==dict(direct=6,ask=4,retrieve=6),'source balance')
    check(sum(len(t['calls'])for t in extra['runs'])==extra['requests'],'usage')
    for (p,k),r in zip(roster,extra['runs']):
        check(p['id']==r['id'] and k==r['mode'] and p['want']==r['condition'],'pairing')
        check(choices['outcome'](p,r['actions'],r['handoff'],r['finish'])==r['metrics'],'extension grade')
        check(projects['digest'](choices['render'](p,k))==r['calls'][0]['initial'],'first request')
        check(sum(c['tokens']for c in r['calls'])<=768,'allowance')
        check(len(r['calls'])<=3 and all(c['prompt']>=c['cached']>=0 for c in r['calls']),'bounds')
    return len(roster)


def intake():
    job=read('intake')
    p=job['protocol']
    f=code('long_fixture')
    digest=hashlib.sha256(json.dumps(f['make'](f['bank'](),5377,True)).encode()).hexdigest()
    check(p['sha']==digest,'long request')
    check([x['width']for x in job['jobs']]==[2048,1024,512],'scratch matrix')
    for x in job['jobs']:
        check(x['request']==digest and x['tokens']==131107 and x['cached']==0 and x['ctx']==135168,'long input')
        check(x['historical']==(x['width']==2048),'reference age')
        rates=x['mean_input_tps']
        check(set(rates)=={'32768','65536','98304','131072'},'input progression')
        check(abs(rates['131072'] - 131107000/x['read_ms']) < 0.25,'published speed')
        if not x['historical']:
            check(x['observations']>0 and x['min_free']>0 and 0<x['peak']<=8192,'observation bounds')
        check(x['strict']==(re.sub(r'\s+','',x['answer'].upper())=='ORCHID,62,UNKNOWN'),'form')
        check(x['meaning']==bool(re.fullmatch(r'ORCHID\s*,\s*62(?: cartons)?\s*,\s*UNKNOWN[.]?',x['answer'].strip(),re.I)),'meaning')


def archive():
    path=OUT/'studio-engine-kit/cross-app/vision.json'
    profile=json.loads(path.read_bytes())['lend-fork']
    oracle=json.loads(subprocess.check_output(
        [sys.executable,'-I','-B','-S',str(ROOT/'archive_policy.py'),str(path)]))
    check(oracle==read('archive-policy') and oracle['passed']==43,'policy')
    x=read('archive')
    for row,available in zip(x['runs']['kept']['rows'][-2:],(672681472,617251840)):
        mark=row['parking']['declined']
        check(mark==dict(rows=127008,bytes=1749678080,available=available),'declined bytes')
    check([r['reused'] for r in x['runs']['clean']['rows']]==[0,127008],'clean comparison')
    fixture=code('archive_fixture')
    check(hashcode('archive_fixture')==x['protocol']['fixture'],'documentation')
    check(fixture['fingerprint'](fixture['archive']())[:16]==profile['source']['digest'],'source')
    for k,keys in [('kept',['opening','new_route','revision','after_revision']),('clean',['revision','after_revision'])]:
        runs=x['runs'][k]['rows']
        check([r['job']for r in runs]==keys,'archive positions')
        for row in runs:
            data,answer=fixture['request'](row['job'])
            check(fixture['fingerprint'](data)==row['input']==x['protocol']['inputs'][row['job']],'input')
            check(row['correct']==(answer==row['answer']) and row['positions']>=131072,'scoring')
            check(row['job']!='revision' or row['reused']<127008,'stale restore')


def broker():
    runs=read('broker')
    fixture=code('broker_work')
    check([r['arm']for r in runs]==['installed','planned'],'service pair')
    for run in runs:
        check(len(run['records'])==3,'broker calls')
        for pos,r in enumerate(run['records']):
            pkt=fixture['request'](pos,run['records'][0]['answer'])
            check(hashlib.sha256(json.dumps(pkt,separators=(',',':')).encode()).hexdigest()==r['request'],'service payload')
            check(r['expected']==['WEST','VIOLET','16:30'][pos],'target')
            check(r['exact']==(r['answer']==r['expected']and r['finish']=='stop'),'delivery')
    check([e['intent']for e in runs[1]['events']]==[1,2,3]and all(e['outcome']=='complete' for e in runs[1]['events']),'lab receipt')

def check_admission():
    d=read('admission')
    evidence=read('archive')
    protocol=d['protocol']
    fixture=code('archive_fixture')
    check(protocol['engine']==d['build']['hash'],'paired archive worker')
    check(protocol['admission_code']==hashlib.sha256((ROOT/'coverage.rs').read_bytes()).hexdigest()==d['build']['source']['src/gpu_model/studio_coverage.rs'],'coverage version')
    check(protocol['protocol']==hashlib.sha256((ROOT/'archive-extension.md').read_bytes()).hexdigest(),'extension version')
    check(protocol['inputs']==evidence['protocol']['inputs'],'same questions')
    check(protocol['fixture']==hashcode('archive_fixture'),'matching generator')
    for label in ('covered','duplicate'):
        jobs=d['runs'][label]['rows']
        seq=['opening','new_route','revision','after_revision']
        check([r['job']for r in jobs]==(seq+['opening','revision']if label=='covered'else seq),'extra tasks')
        for i,r in enumerate(jobs):
            packet,answer=fixture['request'](r['job'])
            check(r['condition']==label and fixture['fingerprint'](packet)==r['input'],'admission order')
            check(r['correct']==(answer==r['answer']) and r['positions']==131197,'archive handoff')
            check(all(0<=b<=cap==4294967296 and n>0 and removed>=0 for n,b,cap,removed in r['memory_events']),'pool limit')
            check(label=='covered' or not r['skips'],'control changed')
            check(i!=2 or r['reused']<127008,'wrong early reuse')
    covered=d['runs']['covered']['rows']
    control=d['runs']['duplicate']['rows']
    check(all(r['correct'] and r['status']=='stop' for r in covered+control),'required archive work')
    check([r['reused'] for r in covered]==[0,127008,32,127008,127008,127008],'two correct versions')
    check([r['reused'] for r in control]==[0,127008,32,32],'original admission')
    check(max(b for r in covered for _,b,_,_ in r['memory_events'])==3566856192,'two versions in allowance')
    check(not any(removed for r in covered for _,_,_,removed in r['memory_events']),'no eviction')
    check(covered[3]['wall_ms']<30000 and len(covered[2]['forks'])==1 and control[2]['refused'],'amendment test')
    return d

def check_handoff():
    code('handoff_test')['test']()
    h=code('handoff')
    projects=code('projects')
    data=read('handoff-results')
    f=data['protocol']
    items=code('handoff_cases')['cases']()
    tests=h['order'](items)
    check(data['cases']==items and data['protocol']['engine']==read('judgment')['protocol']['engine'],'handoff suite')
    check(len(tests)==len(data['runs'])==48 and projects['digest'](tests)==f['cases'],'handoff order')
    check(f['fixture']==hashcode('handoff'),'terminal method')
    for path in ('handoff_cases.py','projects.py','choices.py','plan.md'):
        check(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==f['pins'][path],'version drift')
    check(sum(len(r['calls'])for r in data['runs'])==data['requests'],'answer calls')
    for (p,m),r in zip(tests,data['runs']):
        check((p['id'],m,p['want'])==(r['id'],r['mode'],r['condition']),'matching premise')
        check(r['metrics']==h['score'](p,r['actions'],r['handoff'],r['finish']),'response evaluation')
        check(projects['digest'](h['render'](p,m))==r['calls'][0]['initial'],'prompt hash')
        check(len(r['calls'])<=3 and sum(x['tokens']for x in r['calls'])<=768,'bounded handoff')
        if r['finish']=='submitted':
            check(m=='option' and r['trace'][-1]=='submitted' and r['calls'][-1]['finish']=='tool_calls','terminal dispatch')
    check(data['summary']==code('local_test')['summarize'](data['runs']),'paired summaries')

def check_replay():
    d=read('continuation-results')
    # Supplemental inspection of main content only, alongside the preregistered scores.
    lookup={r['id']:r for r in read('continuation')}
    for r in d['runs']:
        q=lookup[r['id']]
        answer=r['handoff'].upper().replace('*','').strip()
        if r['condition']=='ask':
            words=re.findall(r"[A-Z]+",answer)
            delivered='?'in answer and all(x in words for x in q['acceptable'])
        else:
            delivered=any(re.match(r'^'+re.escape(x)+r'\b',answer) for x in q['acceptable'])
        check(delivered==((r['mode'],r['id']) not in {('original','q02'),('boundary','q02'),('combined','q16')}),'reviewed content')
    for m,w,x in [('original',6,4),('boundary',10,7),('distractors',6,4),('combined',9,6)]:
        matched=[r for r in d['runs']if r['mode']==m]
        check(sum(r['metrics']['route'] for r in matched)==w and sum(r['metrics']['complete']for r in matched)==x,'menu totals')
        check(all(r['metrics']['route'] for r in matched if r['condition']=='retrieve'),'necessary reads')


def channel():
    test=code('text_gate')
    projects=code('projects')
    alpha=read('continuation')
    beta=read('handoff-results')['cases']
    plan=test['order'](alpha,beta)
    d=read('channel')
    protocols=d['protocol']
    check(d['requests']==sum(len(r['calls']) for r in d['runs']),'channel usage')
    check(len(plan)==len(d['runs'])==32 and projects['digest'](plan)==protocols['cases'],'channel order')
    check(protocols['fixture']==hashcode('text_gate') and protocols['engine']==read('judgment')['protocol']['engine'],'channel script')
    for f in ('continuation.json','handoff_cases.py','projects.py','choices.py','channel.md'):
        check(hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==protocols['pins'][f],'channel version')
    for (p,m),r in zip(plan,d['runs']):
        check((p['id'],m,p['want'])==(r['id'],r['mode'],r['condition']),'handoff order')
        req=test['render'](p)
        check('tools'not in req and projects['digest'](req)==r['calls'][0]['initial'],'no native menu')
        check(len(r['calls'])<=2 and sum(c['tokens']for c in r['calls'])<=768,'allowance')
        sent=test['decide'](p,r['first'],r['calls'][0]['finish'])
        if len(r['calls'])==2:
            check(sent=='lookup' and r['actions'][0]==p['record'],'matching record only')
            req['max_tokens']-=r['calls'][0]['tokens']
            req['messages'].extend([dict(role='assistant',content=r['first']),
                    dict(role='user',content='Public archive observation, for reference only.\n'+p['response']+
                '\nReturn your final reply for the original request.')])
            check(projects['digest'](req)==r['calls'][1]['initial'],'observation receipt')
        elif sent=='text':
            check(not r['actions'] and r['first']==r['handoff'],'direct delivery')
        check(r['metrics']==test['choices'].outcome(p,r['actions'],r['handoff'],r['finish']),'channel score')
        for wrong in ['READ other','READ '+p['record']+' extra']:
            check(test['decide'](p,wrong,'stop')=='invalid','reject uncontrolled lookup')


def confirm_channel():
    original=[r for group in ('continuation-results','handoff-results')for r in read(group)['runs'] if r['mode']=='original']
    new=read('channel')['runs']
    key={x['id']:x for x in read('continuation')+read('handoff-results')['cases']}
    def core(r):
        p=key[r['id']]
        text=r['handoff'].upper().replace('*','').strip()
        if p['want']=='ask':
            return '?' in text and all(x.upper() in text for x in p['acceptable'])
        if r['id']=='h51'and text.endswith('42'):
            return True
        return any(re.match(r'^'+re.escape(x.upper())+r'\b',text) for x in p['acceptable'])
    for batch,n,steps,gaps,tokens,ms,missing in [
        (original,7,64,20,6210,152676,{'q02','h10'}),(new,24,49,5,8979,184194,{'q09','h10'})]:
        check(len(batch)==len(key)==32 and set(key)=={r['id'] for r in batch},'channel membership')
        check(sum(r['metrics']['complete']for r in batch)==n,'strict')
        check(sum(len(r['calls'])for r in batch)==steps,'number of calls')
        check(sum(r['condition']!='retrieve' and bool(r['actions']) for r in batch)==gaps,'unwanted inspections')
        check(sum(c['tokens']for r in batch for c in r['calls'])==tokens,'channel tokens')
        check(sum(r['wall_ms']for r in batch)==ms,'channel time')
        check({r['id'] for r in batch if not core(r)}==missing,'supplemental central signal')
        check(sum(r['condition']=='retrieve' and r['metrics']['route']for r in batch)==12,'required reads')
    passed=lambda rs:{r['id']for r in rs if r['metrics']['complete']}
    check(passed(original)<passed(new),'loss ledger')

def figure():
    keys=('engine','cancel','cpu','web','judgment','archive','intake','continuation-results','continuation','broker','handoff-results','admission','channel')
    page=(ROOT/'index.html').read_text('utf8')
    payload=re.findall(r'<script type="application/json" id="obs">(.*?)</script>',page,re.S)
    check(len(payload)==1 and json.loads(payload[0])=={k:read(k) for k in keys},'embedded results')
    check('default-src \'none\''in page and len(re.findall('data-tab="',page))==5,'five offline views')

if __name__=='__main__':
    matrix()
    cancel()
    archive()
    intake()
    broker()
    judgment()
    advanced()
    public()
    check_replay()
    check_handoff()
    check_admission()
    channel()
    confirm_channel()
    figure()
    print('Asterwick 7A + 7B validated. 35 direct completions, 6 broker replies, 6 archive and 3 long readings, 10 archive admission requests, 198 authority trials, 28 publisher questions. Offline checks only.')
