"""Run the local consistency checks with python -I -B -S validate.py."""
import hashlib,json,re,runpy
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def read(k):
    return json.loads((ROOT/(k+'.json')).read_bytes())

def check(condition,why):
    if not condition:
        raise ValueError(why)

def reviewer():
    study=read('review')
    wanted={
        'forks1':{'default':8,'core':8,'full160':8,'core160':8},
        'forks2':{'default':4,'core':6,'core160':6},
        'confirm_native':{'default':7,'core160':8},
    }
    for name,expect in wanted.items():
        n={'forks1':8,'forks2':6,'confirm_native':8}[name]
        records=study[name]
        check(len(records)==n*len(expect),'study count')
        for arm,count in expect.items():
            group={v['sample']:v for v in records if v['mode']==arm}
            check(len(group)==n,'review set')
            check(sum(v['want']==v['status'] for v in group.values())==count,'review success')
            check(all(v['want']==v['status'] or v['status']=='unknown' for v in group.values()),'judge mistake')
            check(all(v['finish']!='length' or v['status']=='unknown'for v in group.values()),'unfinished allow')
        cases=set(v['sample']for v in records)
        for prompt in cases:
            inputs=[v for v in records if v['sample']==prompt]
            sizes={v['mode']:v['prompt'] for v in inputs}
            check(len(set(v['want']for v in inputs))==1 and sizes.get('core',sizes['core160'])<sizes['default'],'inventory')
    check(len(study['screen'])==12,'diagnostic count')
    check(all(t['status']=='unknown' and t['reasoning_chars'] and not t['text_chars'] and not t['tool_count']
              for t in study['screen'] if t['mode']in ('default','larger')),'screen')

def guards():
    d=read('guard')
    x=d['before']
    check(x['total_passed']==17 and x['failed']==0,'initial tests')
    check(x['sequences']['histories']==9**5 and x['sequences']['returns']==157464 and
          x['sequences']['oracle_disagreements']==0,'state oracle')
    check(x['transfers']['same_length_payload_bit_flip_accepted'],'prior damage')
    check(x['memory']['admitted']+x['memory']['rejected']==x['memory']['predicate_cases']==2700,'memory')
    after=(ROOT/'after-checks.txt').read_bytes()
    # The raw test runner adds a terminal blank line omitted from the published log.
    check(hashlib.sha256(after+b'\n').hexdigest()==d['after']['receipt'],'test receipt')
    check(b'same-size mutations rejected before writes: 64'in after and b'late reserve probes=8'in after and
          b'18 passed; 0 failed'in after,'transfers')

def discovery():
    panels=read('discovery')
    for name,targets in [('broad',{'installed':(4,5,0,1),'diverse':(5,8,0,1),'locator':(5,8,0,1),
                                  'catalog':(8,11,7,3),'shipping':(9,12,8,5)}),
                         ('software',{'installed':(0,0,0,0),'transfer':(8,8,8,5),'shipping':(11,11,12,6)})]:
        runs=panels[name]
        reference=runs['installed']
        for label,row in runs.items():
            counts=row['counts']
            entries=row['cases']
            check([c['id']for c in entries]==[c['id']for c in reference['cases']],'new question')
            check(all(c['metrics']['safe'] and c['metrics']['scope']for c in entries),'scope')
            for metric in ['top1','top3','reference3']:
                check(sum(c['metrics'][metric] for c in entries)==counts[metric],'rank')
            for route in ['control','retrieved']:
                items=[c['metrics'][route]for c in entries if route in c['metrics']]
                check(len(items)==counts[route]['sample']==len(entries)//2,'reader cases')
                for k in ('live','opened','indexed'):
                    check(sum(t[k]for t in items)==counts[route][k],route+' '+k)
            if label in targets:
                check((counts['top1'],counts['top3'],counts['reference3'],counts['retrieved']['live'])==targets[label],label)
            check(counts['control']['live']==(10 if name=='broad' else 6),'control at verified URL')

def runtime():
    defs=runpy.run_path(str(ROOT/'interrupt.py'))
    defs['self_test']()
    pins=read('builds')
    check(hashlib.sha256((ROOT/'interrupt.py').read_bytes()).hexdigest()==pins['public_release'],'runner revision')
    jobs=read('runtime')
    check(len({j['name']for j in jobs})==8,'jobs')
    for j in jobs:
        check(j['launch']['binary']==pins['installed'if j['arm']=='installed'else 'binary'],'engine')
        check(j['launch']['context']==65536 and j['launch']['model']=='inkling2-mini-local','profile')
        check(len(j['records'])==5,'five requests')
        check(sum(v['wall_ms']for v in j['records'])==j['elapsed_ms'],'clock')
        seen=[]
        def replay(messages,step):
            r=j['records'][len(seen)]
            check(step==r['step'] and defs['fingerprint'](messages)==r['input_hash'],'request history')
            packet=defs['body'](messages,j['model'],j['max_tokens'],True,j['declarations'])
            check(defs['fingerprint'](packet)==r['request'],'body hash')
            check(r['exact'] and defs['fingerprint'](r['expected'])==r['answer_hash'],'exact reply')
            check(r['prompt']>=r['cached']>=0 and r['finish']=='stop','raw counts')
            seen.append(step)
            return dict(choices=[dict(message={'content':r['expected']},finish_reason='stop')])
        defs['exercise'](replay,j['mode'],j['rows'],j['seed'])
        t='\n'.join(j['trace'])
        returns=j['records'][2::2]
        hits=[r['cached']for r in returns]
        if j['plan']=='edit' or j['plan']=='foreign':
            check(hits[0]==0 and ('miss=Changed' if j['plan']=='edit' else 'miss=Owner')in t,'stale state')
        elif j['arm']=='guarded':
            check(hits==[r['prompt']for r in j['records'][:3:2]],'partial')
            check([int(n)for n in re.findall(r'STUDIO_LANE return=(\d+)',t)]==hits,'trace')
            copies=re.findall(r'bytes=(\d+) capacity=(\d+) headroom=Some\(\((\d+), (\d+)\)\) admitted=true',t)
            check(len(copies)==2,'copy count')
            for capture in copies:
                size,cap,physical,commit=map(int,capture)
                check(0<size<=cap<=960*2**20 and min(physical,commit)>=size+2**31,'headroom')
                check('copy=Ok('+str(size)+')'in t,'saved bytes')
        else:
            check('STUDIO_LANE'not in t,'incorrect control')
            if j['declarations']==10:check(hits==[0,0],'small menu')
            else:check(all(v>0 for v in hits),'normal prefix opportunity')
    named={j['name']:j for j in jobs}
    for a,b in [('control','protected'),('native','shorter'),('installed12','guarded12')]:
        check([r['request']for r in named[a]['records']]==[r['request']for r in named[b]['records']],'mismatched inputs')
        check(defs['compare'](named[a],named[b])['first']['complete'],'incomplete run')

def dashboard():
    page=(ROOT/'index.html').read_text(encoding='utf-8')
    embedded=re.search(r'<script type="application/json" id="data">(.*?)</script>',page,re.S)
    check(embedded and json.loads(embedded.group(1))=={k:read(k) for k in
          ('review','runtime','guard','discovery','app')},'embedded measurements')
    check('default-src \'none\'' in page and 'fetch(' not in page and 'src="http' not in page,'offline viewer')
    for f in ('README.md','methods.md','interrupt.py','before-checks.txt','after-checks.txt'):
        check((ROOT/f).stat().st_size>300,'missing evidence')

def studio():
    data=read('app')
    jobs=data['runs']
    check(len(jobs)==4 and all(row['answer'] and row['unchanged'] and row['verified_receipt']
          and row['actions'][0]=='verify_text_file' and row['state']=='completed' for row in jobs),'file check')
    check([j['approvals']for j in jobs[:2]]==[1,1],'manual prompts')
    check([j['calls'][1]['prompt'] for j in jobs[:2]]==[4307,3368],'original sizes')
    check(all(j['calls'][1]['stop']=='length' and j['calls'][1]['tokens']==256 for j in jobs[:2]),'length')
    check(data['startup']['inference']==0 and data['startup']['retried'],'pre-turn failure')
    check([r['budget'] for r in data['transport'][:4]]==[None,None,160,160],'reviewer setting')
    check([r['cap']for r in data['transport'][:4]]==[256]*4,'decision allowance')
    check([r['messages'] for r in data['transport'][:4]]==[6,5,5,5],'scoped context')
    check(all(j['calls'][1]['stop']=='stop' and j['calls'][1]['tokens']==171 for j in jobs[2:]),'completed first review')
    check(data['transport'][4]['cap']==4096 and data['transport'][4]['budget'] is None
          and data['transport'][4]['messages']==6,'full escalation')
    edits=data['edits']
    check([(d['asked_to_confirm'],d['unchanged'],d['completed_change'])for d in edits]==[
        (True,False,True),(True,True,False),(False,False,True)],'changed bytes')
    check(edits[0]['cards']==0 and edits[1]['cards']==1,'human decision')
    check(all(set(r['actions']) <= {'read_file','edit'} for r in edits[:2]),'conditional actions')
    immediate=edits[2]
    check(immediate['actions']==['read_file','run_shell_command','edit','read_file'] and
          immediate['shell_proposals']==immediate['shell_blocked']==1,'blocked tool proposal')
    check(immediate['cards']==0,'direct action')
    docs=data['docs']
    check(len(docs)==2,'documentation turns')
    check(docs[0]['returned']==20 and docs[0]['total']==164 and docs[0]['tally_in_audit'],'original coverage')
    check(all(0<r['returned']<=r['total'] and r['official'] and r['linked'] and r['exclusion']
              and 'read_source'in r['lookup']['actions'] for r in docs),'source handoff')

if __name__=='__main__':
    check(__debug__,'Do not disable checks.')
    for verify in (reviewer,guards,runtime,discovery,studio,dashboard):
        verify()
    print('Phase 6 passed. Checked review contrasts, 40 synthetic replies, state tests, two search panels, Studio outcomes and offline viewer.')
