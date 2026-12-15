"""Single-GPU controlled session runner. No ordinary chats, photos, external sources or paid traffic."""
import os,time,shutil,socket,secrets,subprocess,psutil,requests,sys
from contextlib import contextmanager
from datetime import datetime,timezone
from fixtures import *
from inspect_probe import parse,compare,selfcheck
PUBLIC='http://127.0.0.1:8097'
def log(*x):print(datetime.now().isoformat(timespec='seconds'),*x,flush=True)
def utc():return datetime.now(timezone.utc).isoformat()
def api(url,path,body=None,token=None,timeout=12):
    with requests.Session() as session:
        session.trust_env=False
        if token:session.headers['Authorization']='Bearer '+token
        r=session.get(url+path,timeout=timeout) if body is None else session.post(url+path,data=compact(body).encode(),headers={'Content-Type':'application/json'},timeout=timeout)
        if not r.ok:raise RuntimeError((path,r.status_code,r.text[:220]))
        return r.json()
def daily():
    s=api(PUBLIC,'/api/stats')
    return {k:s.get(k) for k in ('busy','unloaded','ctx','loading','device','requests','backend','model')}
def available():
    if (HERE/'pause').exists():raise RuntimeError('Pause requested')
    if any((p.info['name'] or '').lower()=='rocketleague.exe' for p in psutil.process_iter(['name'])):raise RuntimeError('Game present')
    if shutil.disk_usage('C:/').free<750*1024**2:raise RuntimeError('Drive reserve low')
def check_offline():
    available();d=daily()
    if d['busy'] or d['loading'] or not d['unloaded']:raise RuntimeError('Daily service active during study, yielding GPU')
def set_target(call,target):
    st=call('/v1/vram',{});assert not st['mapped']
    full=st['expert_slots_full'];history=[st]
    assert full>=350
    reserve=max(256,st['expert_cache_mib']+st['vram_free_mib']-1038)
    tried=set()
    for _ in range(15):
        if reserve<200:raise RuntimeError('Low free VRAM')
        if reserve in tried:raise RuntimeError(('Inexact target capacity',target,[(t['reserve_mib'],t['expert_slots']) for t in history]))
        tried.add(reserve)
        st=call('/v1/vram',{'reserve_mib':reserve},timeout=90);history.append(st)
        if target is None or st['expert_slots']==target:break
        step=(st['expert_slots']-target)*st['expert_cache_full_mib']/st['expert_slots_full']
        reserve+=round(step) if abs(step)>=1 else (1 if step>0 else -1)
    if target is not None:assert st['expert_slots']==target
    return st,history
@contextmanager
def server(folder,variant,mtp):
    check_offline()
    loc=folder/'observations';loc.mkdir(parents=True,exist_ok=False)
    slots=folder/'slots';slots.mkdir()
    (loc/'active.txt').write_text('off',encoding='ascii')
    exe=RELEASE if variant=='release' else PROBE
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    token=secrets.token_hex(32)
    address=f'http://127.0.0.1:{port}'
    def call(path,body=None,timeout=12):return api(address,path,body,token,timeout)
    save(folder/'mcp.json',{'mcpServers':{}})
    cmd=[str(exe),'serve','--gpu','--backend','cuda','--model',str(MODEL),'--models-dir',str(MODEL.parent),
        '--addr',f'127.0.0.1:{port}','--ctx','135168','--cache-ram','0','--kv','q8','--threads','8','--chunk','2048','--mtp',str(mtp),
        '--vram-margin','512','--think','false','--alias','qwen4-local','--mcp',str(folder/'mcp.json'),
        '--usage-log',str(folder/'usage.json'),'--slot-save-path',str(slots),'--fixed-experts']
    env={k:v for k,v in os.environ.items() if not k.startswith(('STRATA_', 'LOCAL_ROUTER_'))}
    env.update(STRATA_API_KEY=token,STRATA_NO_UPDATE_CHECK='1',STRATA_NVRTC=str(APP/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(HERE/'cache'))
    env['PATH']=str(APP/'runtime')+os.pathsep+env.get('PATH','')
    if variant!='release':env['LOCAL_ROUTER_OBSERVE']=str(loc)
    if variant=='shadow':env['LOCAL_ROUTER_SHADOW']='1'
    with (folder/'stderr.log').open('wb') as err,(folder/'stdout.log').open('wb') as out:
        log('Loading',variant,'draft',mtp)
        proc=subprocess.Popen(cmd,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
        save(HERE/'owned.json',dict(pid=proc.pid,folder=folder.name,variant=variant,mtp=mtp,port=port))
        try:
            deadline=time.monotonic()+260
            while time.monotonic()<deadline:
                if proc.poll() is not None:raise RuntimeError((proc.returncode,(folder/'stderr.log').read_text(encoding='utf8',errors='replace')[-1250:]))
                try:
                    if call('/health',timeout=2).get('status')=='ok':
                        ms=call('/v1/models')['data'][0]
                        if ms['meta']['n_ctx']==135168:break
                except (requests.RequestException,KeyError,IndexError,RuntimeError):pass
                time.sleep(.6)
            else:raise TimeoutError('Lab loading')
            assert call('/api/stats')['device']=='NVIDIA GeForce RTX 4060'
            yield call,loc
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=18)
                except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)
            log('Released',folder.name)
def one(call,loc,key,variant,mode,rep,st,mtp):
    check_offline()
    call('/slots/0?action=erase',{},timeout=20)
    capture=mode in ('mailbox','shadow')
    tag=f'{mode}-{key}-{rep}'
    (loc/'active.txt').write_text(tag if capture else 'off',encoding='ascii')
    b=payload(key);started=time.monotonic()
    reply=call('/v1/chat/completions',b,timeout=120)
    duration=time.monotonic()-started
    (loc/'active.txt').write_text('off',encoding='ascii')
    m=reply['choices'][0];ans=m['message'].get('content')or''
    u=reply['usage'];t=reply['timings']
    assert not t.get('cache_n') and u['completion_tokens']>0
    x=dict(key=key,mode=mode,variant=variant,rep=rep,mtp=mtp,input_hash=digest(compact(b).encode()),slots=st['expert_slots'],
         answer=ans,answer_sha256=digest(ans.encode()),finish=m['finish_reason'],prompt_n=u['prompt_tokens'],generated=u['completion_tokens'],
         cache_n=t.get('cache_n',0),wall_s=round(duration,4),decode_s=t['predicted_ms']/1000,prefill_s=t['prompt_ms']/1000)
    if capture:
        report,stats=parse(loc/tag,u['completion_tokens'])
        assert report['observation']==(mode=='shadow') and report['placements']==st['expert_slots']
        x.update(report)
    save(loc.parent/(tag+'.json'),x)
    log(tag,x['generated'],'tokens',x['wall_s'],'s',x.get('committed_target_positions',''),x.get('weight_max_error',''))
    return x
def trial(runroot,mtp,selected):
    rows=[];target=None;arrivals=[]
    for var in ('release','mailbox','shadow'):
        folder=runroot/(var+'-'+str(mtp));folder.mkdir(parents=True)
        with server(folder,var,mtp) as (call,loc):
            state,hist=set_target(call,target);target=state['expert_slots']
            log(var,'matched slots',target)
            save(folder/'vram.json',hist)
            # All three engines get the same one unscored warm-up before an independent cold request.
            call('/v1/chat/completions',dict(payload('table'),max_tokens=9),timeout=120)
            modes=['off','mailbox'] if var=='mailbox' else [var]
            for mode in modes:
                for rep,keys in enumerate((selected,list(reversed(selected))),1):
                    for key in keys:
                        x=one(call,loc,key,var,mode,rep,state,mtp)
                        rows.append(x)
                        save(runroot/('rows-'+str(mtp)+'.json'),rows)
            arrivals.append(dict(variant=var,slots=target,full=state['expert_slots_full'],memory=state['expert_cache_mib']))
    controls={}
    for name in selected:
        block=[r for r in rows if r['key']==name]
        recorded=[r for r in block if r['mode'] in ('mailbox','shadow')]
        assert len(block)==8 and len(recorded)==4
        ss=[r for r in recorded if r['mode']=='shadow']
        controls[name]=dict(visible=compare(block,False),internal=compare(recorded,True),same_scores=ss[0]['score_dump_sha256']==ss[1]['score_dump_sha256'])
    valid=all(not c['visible'] and not c['internal'] and c['same_scores'] for c in controls.values())
    save(runroot/('parity-'+str(mtp)+'.json'),dict(stages=arrivals,valid=valid,controls=controls))
    log('PARITY',mtp,valid)
    return valid
def warm():
    s=daily()
    if s['unloaded'] and not s['busy']:
        r=api(PUBLIC,'/v1/chat/completions',dict(payload('table'),messages=[{'role':'user','content':'Respond with READY only.'}],max_tokens=8),timeout=260)
        log('Restoration check:',(r['choices'][0]['message'].get('content')or'')[:40])
    return daily()
def run(label):
    import re
    assert re.fullmatch('[a-z0-9-]{1,32}',label)
    selfcheck();lock();available()
    root=HERE/'runs'/label;root.mkdir(exist_ok=False,parents=True)
    before=daily()
    assert not before['busy'] and not before['loading'] and not before['unloaded'] and before['model']=='qwen4-local' and before['ctx']==135168
    assert not api(PUBLIC,'/health').get('waiting')
    save(root/'initial.json',before)
    try:
        log('Releasing idle daily model, keeping application open')
        assert api(PUBLIC,'/api/unload',{},timeout=180)['success']
        for mtp in (0,1):
            if not trial(root,mtp,ORDER):
                log('Hold secondary condition for divergence audit')
                break
    finally:
        restored=warm()
        save(root/'restored.json',dict(before=before,after=restored,at=utc()))
        log('NO MORE STUDY INFERENCE',restored)
if __name__=='__main__':run(sys.argv[1])
