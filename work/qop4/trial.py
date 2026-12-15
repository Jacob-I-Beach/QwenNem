"""Live isolated trial. No raw reasoning text is retained. No changes to the user model files."""
from tasks import *
import time,os,sys,random,shutil
from checks import verify,clean
sys.path.insert(0,str(HERE.parent/'qop2'))
import run as lab
import fixtures as prior
sys.path.insert(0,str(HERE))
assert Path(lab.__file__).resolve() == HERE.parent/'qop2/run.py'
assert Path(prior.__file__).resolve() == HERE.parent/'qop2/fixtures.py'
BIN=HERE.parent/'qop3/width.exe'
PAST=prior.OUT/'width-pilot'
TRACE=HERE/'runs'
FILES=[HERE/p for p in ('tasks.py','checks.py','grade.py','trial.py')]+[HERE.parent/p for p in ('qop2/run.py','qop2/fixtures.py','qop3/build_width.py','sv2/receipt.py','sv2/checker.py','sv3/guard.py','sv3/gate.py')]
def shuffle(x,seed):
    y=list(x);random.Random(seed).shuffle(y);return y
def lock():
    assert sha(BIN)==read(PAST/'build.json')['binary_sha256']
    assert sha(lab.RELEASE)==read(prior.OUT/'protocol.json')['release_sha256']
    for k,n in read(prior.OUT/'protocol.json')['inventory'].items():assert (lab.MODEL.parent/k).stat().st_size==n
    rows=shuffle(JOBS,671)
    spec=dict(date='2026-12-12',protocol=1,goal='Compare verified work by 90 seconds at ordinary eight versus standard twelve active experts and a targeted correction at eight, starting from the same edited Qwen4 GGUF.',
      source='Original RTX 4060, same pinned width executable. No controller use of reserved cases or student weights. Sixteen new task instances plus two new tickets of a known contract, reported separately. A single project per new domain decision, not 16 independent samples of everyday work.',
      backend='Greedy fixed placement, 630 slots, drafting disabled, Q8 cache at 135168, 8 threads, zero cached prompt tokens. Same service configuration and cold requests. Charge model latency and any used checker or artifact handling. Exclude loading, diagnostic tokenization, clearing slots, test grading and cohort switching. Compare via isolated API, not Desktop UI.',
      design='Draft all at eight, then first answers and fixed-draft forks in 8/12/12/8 blocks on two randomized halves with counterbalanced order. Greedy primary. All initial thinking calls and full redrafts at xhigh effort, 896 thinking and 1280 total generation tokens. Focused patch at xhigh, 384 thinking and 640 total. Fast draft is direct with 160 output tokens. Deadlines scored including all earlier steps. Report 15, 30, 60, 90 s. A second set on four named prompts uses temperature 0.45 and a different seed. Two exact repeated greedy controls per width. No substitutions.',
      arms='B8, B12 independently solve the original question. F8 is a direct eight-expert control. For policies T8, R8, R12 skip the fast draft when a check is unavailable and use the B8 result. With an applicable check, take F8 on a pass. On a failure use the same F8 text and failed test, then T8 focused correction at eight or R8/R12 full recomputation at eight/twelve. Recheck before delivery. Withhold rejected replies, except independently derived and rechecked complete tickets. These are modeled routes using measured calls, not a deployment. R12 assumes concurrent readiness and excludes transition cost. Each policy is charged for its own selected steps. Never score withholding as solving an answerable job.',
      forks='All rejected drafts plus the first two passing drafts in preselected random order, the first unavailable-check control and both tickets get all three continuations. Record spoiled passes. No hidden answer or grade is provided in feedback. Unknown and passing probes do not alter deployed-policy estimates. Match exact original messages on direct pairs, exact draft and observed witness on forks. The focused branch changes both prompt and cap.',
      scoring='Strict executable key on a whole reply with one optional code/format wrapper, whitespace and letter case normalization for the typed fields. No arbitrary extraction of correct substrings. Numeric equality for rounded decimal answers. The two code projects parse a bounded arithmetic AST and run independent extra cases. Two scoped file projects execute allowlisted commands against fresh disposable fixtures and check the full resulting bytes. Prose uses prespecified text tests and separately reported manual review. Count actual case regressions and three milestone times plus final 90 s. No teacher tuning or broad parity claims.',
      longer='On fresh tasks where either B8 or B12 missed and shows evidence of reaching the reasoning cap, select the first two in the frozen order for an additional paired 2048-thinking-token diagnostic. Never substitute those scores for the primary. A retokenized reasoning length within eight of the configured cap is a proxy only.',
      inputs=JOBS,system=SYSTEM,seed=1267,second_seed=9901,split=[rows[:9],rows[9:]],draft_order=shuffle(JOBS,715),
      rep=['audio','catalog'],sample=['raster','dial','studio','museum'],sourcelock={str(p.relative_to(ROOT)).replace(os.sep,'/'):sha(p) for p in FILES},
      build=read(PAST/'build.json'),stock=sha(lab.RELEASE),inventory=read(prior.OUT/'protocol.json')['inventory'])
    target=OUT/'protocol.json'
    if target.exists():assert read(target)==spec
    else:save(target,spec)
    return spec

def tok(call,text):
    return call('/tokenize',{'content':text,'add_special':False},timeout=12)['tokens']

def anchor(call,loc,folder,k):
    call('/v1/chat/completions',dict(prior.payload('table'),max_tokens=9),timeout=110)
    call('/slots/0?action=erase',{},timeout=25)
    (loc/'active.txt').write_text('anchor',encoding='ascii')
    reply=call('/v1/chat/completions',prior.payload('table'),timeout=90)
    (loc/'active.txt').write_text('off',encoding='ascii')
    anchor=next(a for a in read(PAST/'anchors.json') if a['arm']==('base' if k==8 else 'k12'))
    src=loc/'anchor'
    h=read(src/'header.json');trace=anchor['trace']
    assert h['k']==k and not h['mtp'] and not h['native_reference']
    results={'placement':digest(compact(h['placement']).encode())==trace['residence_sha'],'answer':reply['choices'][0]['message']['content']==anchor['answer'],
        'initial':sha(src/'prefill.f32')==trace['pre'],'routes':sha(src/'routes.bin')==trace['routes'],'logits':sha(src/'logits.bin')==trace['logits'],
        'tokens':read(src/'commit.json')['sequence_fp']==trace['seq']}
    save(folder/'parity.json',dict(width=k,matched=results,timings=reply['timings'],placement=h['placement']))
    assert all(results.values()),results

def run_one(call,folder,idx,mode,k,key,source):
    lab.check_offline()
    if (HERE/'pause').exists():raise RuntimeError('Pause requested')
    stage=mode if mode not in ('repeat','sample')else 'first'
    draft,feedback=(source['answer'],source['check']['witness']) if source else (None,None)
    q=request(key,stage,draft,feedback,9901 if mode=='sample' else 1267,.45 if mode=='sample' else 0.)
    ids=tok(call,render(q))
    call('/slots/0?action=erase',{},timeout=30)
    start=time.perf_counter()
    reply=call('/v1/chat/completions',q,timeout=155)
    delay=time.perf_counter()-start
    y=reply['timings'];item=reply['choices'][0];msg=item['message'];ans=msg.get('content')or''
    reason=msg.get('reasoning_content')or''
    tn=len(tok(call,reason))if reason else 0
    mx=q['thinking_budget']
    assert (not reason if not mx else tn>0),(key,mode,tn)
    assert y['cache_n']==0 and y['prompt_n']==len(ids) and reply['usage']['prompt_tokens']==len(ids),(len(ids),y)
    start=time.perf_counter()
    check=verify(JOBS[key],ans,item['finish_reason'])
    check_s=time.perf_counter()-start
    row=dict(block=folder.name,index=idx,mode=mode,k=k,key=key,request=q,ids=ids,request_sha256=digest(compact(q).encode()),tokens_sha256=digest(compact(ids).encode()),
       source_hash=digest(compact([draft,feedback]).encode()) if source else None,
       answer=ans,finish=item['finish_reason'],timings=y,reasoning_tokens_reencoded=tn,reasoning_digest=digest(reason.encode()),near_cap=bool(mx and tn>=mx-8),
       wall_s=round(delay,6),check=check,check_s=round(check_s,7))
    save(folder/(f'item-{idx:02d}.json'),row)
    lab.log(folder.name,idx,mode,k,key,check['status'],round(delay,2),'s',tn,'reasoning tokens',row['finish'],shutil.disk_usage('C:/').free//2**20,'MiB free')
    return row

def block(base,name,k,queue,drafts):
    lab.PROBE=BIN
    os.environ['LOCAL_RESEARCH_WIDTH']=str(k)
    os.environ.pop('LOCAL_RESEARCH_NATIVE_NORM',None)
    folder=base/name;folder.mkdir()
    out=[]
    with lab.server(folder,'mailbox',0) as (call,loc):
        st,moves=lab.set_target(call,630);save(folder/'slots.json',moves)
        anchor(call,loc,folder,k)
        lab.log('Anchor OK',name,k,'queue',len(queue))
        for j,(mode,key) in enumerate(queue,1):
            source=drafts[key] if mode in ('fix','redo') else None
            out.append(run_one(call,folder,j,mode,k,key,source))
    usage=[json.loads(l)for l in (folder/'usage.json').read_text(encoding='utf8').splitlines()if l.strip()]
    assert len(usage)==2+len(out)
    for u,r in zip(usage[2:],out):
        t=r['timings']
        assert not u['cached_tokens'] and u['prompt_tokens']==t['prompt_n'] and u['completion_tokens']==t['predicted_n']
        assert abs(u['decode_ms']-t['predicted_ms'])<.005 and u['finish']==r['finish']
    save(folder/'complete.json',{'calls':len(out),'verified':True,'queue':queue,'k':k})
    return out
def select(spec,drafts):
    groups={status:[key for key in spec['split'][0]+spec['split'][1] if drafts[key]['check']['status']==status]for status in ('reject','pass','unknown')}
    forks=sorted(set(groups['reject']+groups['pass'][:2]+groups['unknown'][:1]+['wrap','parcel']))
    return dict(groups=groups,forks=forks)
def plan(spec,subset):
    q=[]
    for h,k in [(0,8),(0,12),(1,12),(1,8)]:
        ids=spec['split'][h]
        items=[('first',key) for key in ids]
        for key in ids:
            if key in subset['forks']:
                items.append(('redo',key))
                if k==8:items.append(('fix',key))
        if h==1:items.extend(('sample',key) for key in spec['sample'])
        # Across blocks, repeat once in the half opposite the original.
        items.extend(('repeat',key) for key in spec['rep'] if key not in ids)
        q.append((f'h{h}-k{k}',k,shuffle(items,781+h*19+k)))
    return q
def start(tag,what,extra=None):
    assert tag.isalnum()
    base=TRACE/tag;spec=lock()
    initial=lab.daily()
    assert not initial['busy'] and not initial['loading'] and not initial['unloaded'] and not lab.api(lab.PUBLIC,'/health').get('waiting')
    assert initial['model']=='qwen4-local' and initial['ctx']==135168
    lab.available()
    base.mkdir(exist_ok=(what!='core'),parents=True)
    receipt=base/(what+'-restored.json')
    assert not receipt.exists()
    save(base/(what+'-initial.json'),initial)
    try:
        assert lab.api(lab.PUBLIC,'/api/unload',{},timeout=180)['success']
        if what=='core':
            drafts={r['key']:r for r in block(base,'draft',8,[('draft',a) for a in spec['draft_order']],{})}
            target=select(spec,drafts);lab.log('Observed witness groups',target)
            save(base/'forks.json',target)
            for name,k,queue in plan(spec,target):
                block(base,name,k,queue,drafts)
        elif what=='long':
            assert extra and len(extra)<=2
            for k in [12,8]:block(base,'long-k'+str(k),k,[('long',key)for key in extra],{})
        else:raise ValueError(what)
    finally:
        now=lab.warm()
        save(receipt,dict(before=initial,after=now,utc=lab.utc()))
        lab.log('Trial finished. Restored daily service',now)
if __name__=='__main__':
    if sys.argv[1]=='lock':
        import grade
        grade.validate()
        x=lock();print('Primary frozen',sha(OUT/'protocol.json'),x['split'],x['draft_order'])
    else:start(sys.argv[1],sys.argv[2],sys.argv[3:])
