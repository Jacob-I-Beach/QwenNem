"""Exploratory native output grammar test. Explicit field types only, never the test answer."""
from tasks import *
import os,sys,random,time
import trial
import grade
from checks import verify,clean
from route import single
lab=trial.lab
FILES=OUT/'format'
SCHEDULE={
 'audio':'int sep int','raster':'int sep int sep int sep int','studio':'ids sep int','survey':'int sep int "/" nat',
 'config':'path sep word sep int','sheet':'path sep int sep int','catalog':'flag sep int sep ident',
 'sediment':'int sep int sep dec','museum':'int sep ids','credits':'word sep word sep dec','timelog':'int sep int',
 'wrap':'"Max " int sep bool','parcel':'"Max " int sep bool'}
RULES=r'''
sep ::= " "? "|" " "?
nat ::= [0-9]{1,12}
int ::= "-"? nat
word ::= [a-zA-Z]{1,32}
ident ::= [a-zA-Z0-9]{1,20}
path ::= [a-zA-Z0-9._-]{1,45}
flag ::= "YES" | "NO"
bool ::= "yes" | "no"
dec ::= int "." [0-9]
ids ::= ident ("," " "? ident)*
'''
def form(key):return 'root ::= '+SCHEDULE[key]+RULES
def lock():
    base=trial.lock()
    assert set(SCHEDULE)=={k for k,t in JOBS.items() if t['mode'] in ('line','file','count')}
    queue=trial.shuffle([(key,mode,'guide')for key in SCHEDULE for mode in ('draft','first')]+[(key,mode,'plain')for key in ('config','survey','studio')for mode in ('draft','first')],1867)
    d=dict(stage='Exploratory after inspecting fast drafts and early eight-expert attempts. Freeze before any guided trial.',
      prediction='A syntactic constraint can recover usable formats in both effort settings. I expect reasoning plus a grammar to retain the best substantive score. Forcing any answer may increase confident mistakes. Measure all lost and gained projects and the overlap in generated reasoning.',
      design='Run the frozen first and direct draft requests from the same backend at eight experts, with one extra request field, a grammar in the engine. Explicit thinking remains enabled in first. Include three unmodified controls at both effort settings. Grammar decisions depend on the requested field types. Rules contain no model answers or private files. Use only the eleven fresh cases with explicit delimited fields. Keep two familiar tickets separate. Exclude prose and Python expressions.',
      interpretation='The grammar can change engine sampling and computation, even when it accepts the same tokens. Compare reasoning hashes and paired outcomes. Primary study scores are unchanged. Rule selection is supplied by the experimenter. Discovery of the correct schema in real use remains untested. No post-hoc benefit counts as a held-out improvement.',
      protocol=sha(OUT/'protocol.json'),rules={k:form(k)for k in SCHEDULE},queue=[list(x)for x in queue],sha256=sha(HERE/'contracts.py'))
    path=FILES/'protocol.json'
    if path.exists():assert read(path)==d
    else:save(path,d)
    return queue
def run():
    queue=lock()
    initial=lab.daily()
    assert not initial['busy'] and not initial['loading'] and not initial['unloaded'] and not lab.api(lab.PUBLIC,'/health').get('waiting')
    assert initial['model']=='qwen4-local' and initial['ctx']==135168
    lab.available()
    folder=trial.TRACE/'format'
    folder.mkdir(parents=True)
    lab.PROBE=trial.BIN
    os.environ['LOCAL_RESEARCH_WIDTH']='8'
    os.environ.pop('LOCAL_RESEARCH_NATIVE_NORM',None)
    try:
        assert lab.api(lab.PUBLIC,'/api/unload',{},timeout=180)['success']
        with lab.server(folder,'mailbox',0) as (call,loc):
            st,hist=lab.set_target(call,630);save(folder/'slots.json',hist)
            trial.anchor(call,loc,folder,8)
            for j,(key,mode,arm) in enumerate(queue,1):
                lab.check_offline()
                if (HERE/'pause').exists():raise RuntimeError('Pause requested')
                def guided(path,body=None,timeout=12):
                    if path=='/v1/chat/completions' and arm=='guide':
                        # The same request dict is exported after the call.
                        body['grammar']=form(key)
                    return call(path,body,timeout)
                rec=trial.run_one(guided,folder,j,mode,8,key,None)
                assert (arm=='guide')==('grammar' in rec['request'])
    finally:
        restored=lab.warm();save(folder/'restored.json',dict(before=initial,after=restored,utc=lab.utc()))
        lab.log('Format trial finished. Daily service',restored)
def evaluate():
    queue=lock()
    folder=trial.TRACE/'format'
    original={(r['key'],r['mode']):r for r in read(OUT/'requests.json')if r['k']==8 and r['mode'] in ('first','draft')}
    rows=[read(p)for p in sorted(folder.glob('item-*.json'))]
    usage=[json.loads(v)for v in (folder/'usage.json').read_text(encoding='utf8').splitlines()if v]
    assert len(rows)==len(queue)==len(usage)-2
    assert all(read(folder/'parity.json')['matched'].values())
    assert read(folder/'slots.json')[-1]['expert_slots']==630
    scores=[]
    for (key,mode,arm),r,u in zip(queue,rows,usage[2:],strict=True):
        ctrl=original[key,mode]
        assert r['key']==key and r['mode']==mode and r['ids']==ctrl['ids']
        assert r['request']==dict(ctrl['request'],**({'grammar':form(key)}if arm=='guide'else {}))
        assert r['request_sha256']==digest(compact(r['request']).encode())
        assert u['finish']==r['finish'] and u['completion_tokens']==r['timings']['predicted_n'] and u['prompt_tokens']==len(r['ids']) and not u['cached_tokens']
        evidence=[]
        for i,x in enumerate([ctrl,r]):
            from tempfile import TemporaryDirectory
            with TemporaryDirectory() as scratch:
                artifact=single(x,Path(scratch)/'effect')
            passed=grade.score(JOBS[key],x['answer'],x['finish'],artifact['artifact']) and artifact['timely']
            evidence.append(dict(answer=x['answer'],passed=passed,cost_s=x['wall_s'],tokens=x['timings']['predicted_n'],check=x['check']['status'],end=x['finish'],effect=artifact['artifact']))
        scores.append(dict(key=key,mode=mode,arm=arm,cohort=JOBS[key]['cohort'],same_reasoning=r['reasoning_digest']==ctrl['reasoning_digest'] if mode=='first' else None,
          unchanged=r['answer']==ctrl['answer'],before=evidence[0],after=evidence[1]))
    report={}
    for category in ('fresh','known'):
        report[category]={}
        for stage in ('draft','first'):
            subset=[e for e in scores if e['arm']=='guide' and e['cohort']==category and e['mode']==stage]
            changes={x:{'solved':sum(y[x]['passed']for y in subset),'sum_s':round(sum(y[x]['cost_s']for y in subset),3),'tokens':sum(y[x]['tokens']for y in subset),'wrong_pass':[y['key']for y in subset if not y[x]['passed']and y[x]['check']=='pass']}for x in ('before','after')}
            report[category][stage]=dict(n=len(subset),rescued=[y['key']for y in subset if y['after']['passed'] and not y['before']['passed']],
                lost=[y['key']for y in subset if not y['after']['passed']and y['before']['passed']],reasoning_repeats=sum(bool(y['same_reasoning']) for y in subset) if stage=='first' else None,**changes)
    report.update(plain_controls=[dict(key=x['key'],stage=x['mode'],same_answer=x['unchanged'],same_reasoning=x['same_reasoning'])for x in scores if x['arm']=='plain'])
    print(json.dumps(report,indent=2))
    save(FILES/'requests.json',rows)
    save(FILES/'outcomes.json',scores)
    save(FILES/'results.json',report)
    save(FILES/'receipts.json',dict(usage=usage,anchor=read(folder/'parity.json'),restored=read(folder/'restored.json')))
if __name__=='__main__':
    if sys.argv[1]=='lock':print('Frozen before any new requests',len(lock()),sha(FILES/'protocol.json'))
    if sys.argv[1]=='run':run()
    if sys.argv[1]=='evaluate':evaluate()
