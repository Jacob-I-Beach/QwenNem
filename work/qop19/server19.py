"""Stock release GPU experiment. Only authenticated, disposable benchmark processes receive profiler settings."""
from paths19 import *
import requests,psutil,subprocess,socket,contextlib,secrets,shutil,gzip,threading
import telemetry12 as tm
sys.path.insert(0,str(APP))
import benchmark_128k as doc
ROOT_BENCH=H/'runs'
PUBLIC='http://127.0.0.1:8097'
EXE=APP/'runtime/rustingstrata.exe'
MODEL=next((APP/'models').glob('*00001-of-00002.gguf'))
PROJECTOR=APP/'models/mmproj-BF16.gguf'
CACHE=H.parent/'qop2/cache'
TARGET=512
OPTIONS={}
def api(url,endpoint,payload=None,timeout=10,auth=None):
    with requests.Session() as http:
        http.trust_env=False
        if auth:http.headers['Authorization']='Bearer '+auth
        req=http.get(url+endpoint,timeout=timeout) if payload is None else http.post(url+endpoint,json=payload,timeout=timeout)
        if not req.ok:raise RuntimeError(endpoint,req.status_code,req.text[:150])
        return req.json()
def status():
    data=api(PUBLIC,'/api/stats')
    return {k:data[k]for k in ('device','ctx','model','busy','loading','unloaded','requests')}
def available():
    if (H/'pause').exists():raise RuntimeError('Pause requested')
    if shutil.disk_usage(H).free<850*2**20:raise RuntimeError('Disk reserve low')
    if any((p.info['name']or'').lower()=='rocketleague.exe'for p in psutil.process_iter(['name'])):raise RuntimeError('Game active')
def idle():
    available();x=status()
    if not x['unloaded']or x['loading']or x['busy']:raise RuntimeError('Yielding device to ordinary use')
def restore():
    orig=status()
    if orig['unloaded']and not orig['busy']and not orig['loading']:
        api(PUBLIC,'/v1/chat/completions',dict(model='qwen4-local',messages=[dict(role='user',content='Reply with READY only.')],temperature=0,seed=24,reasoning_effort='none',max_tokens=8,chat_template_kwargs={'enable_thinking':False}),timeout=300)
    return status()
@contextlib.contextmanager
def reserve(name):
    available()
    initial=status()
    assert not any(initial[k]for k in ('busy','unloaded','loading')) and initial['model']=='qwen4-local' and initial['ctx']==135168 and initial['device']=='NVIDIA GeForce RTX 4060'
    assert not api(PUBLIC,'/health').get('waiting')
    state=ROOT_BENCH/name;state.mkdir(exist_ok=True,parents=True)
    save(state/'before.json',dict(state=initial,at=now()))
    try:
        print('Temporarily releasing the idle ordinary model, leaving Desktop open',now(),flush=True)
        assert api(PUBLIC,'/api/unload',{},timeout=200)['success']
        idle()
        yield state
    finally:
        after=restore()
        save(state/'restored.json',dict(state=after,at=now()))
        print('Restored',after,now(),flush=True)
def adjust(call,target):
    x=call('/v1/vram',{})
    assert not x['mapped']
    out=[x]
    if not target:return x,out
    assert x['expert_slots_full']>=target
    used=set()
    for _ in range(12):
        if x['expert_slots']==target:break
        mib=x['expert_cache_full_mib']/x['expert_slots_full']
        reserve=round(x['devices'][0]['reserve_mib']+x['devices'][0]['vram_free_mib']-x['devices'][0]['reserve_mib']+(x['expert_slots']-target)*mib)
        if x.get('reserve_mib'):reserve=round(x['reserve_mib']+(x['expert_slots']-target)*mib)
        if reserve in used:reserve+=1 if x['expert_slots']>target else -1
        if reserve in used or reserve<240:break
        used.add(reserve)
        x=call('/v1/vram',{'reserve_mib':reserve},timeout=75);out.append(x)
    return x,out
def action(folder,index,op,timeout=12):
    if not (folder/'profile-status.txt').is_file():raise RuntimeError('No activity callback status')
    tmp=folder/'activity.tmp';tmp.write_text(f'{index} {op}\n',encoding='ascii');tmp.replace(folder/'activity.control')
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        try:
            z=list(map(int,(folder/'activity.done').read_text(encoding='ascii').split()))
            if len(z)==7 and z[:2]==[index,op]:
                if z[2]:raise RuntimeError('Trace error '+str(z[2]))
                return dict(timestamp=z[3],records=z[4],dropped=z[5],bad=z[6])
        except (ValueError,OSError):pass
        time.sleep(.015)
    raise TimeoutError('Trace acknowledgement unavailable')
@contextlib.contextmanager
def instance(folder,*,chunk=2048,trace=False,mode='auto',sync=False,fixed=True,capacity=TARGET,mtp=1):
    idle();folder.mkdir(exist_ok=False,parents=True)
    slots=folder/'slots';slots.mkdir();save(folder/'mcp.json',{'mcpServers':{}})
    with socket.socket()as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    key=secrets.token_hex(32);url='http://127.0.0.1:'+str(port)
    cli=[str(EXE),'serve','--backend','cuda','--gpu','--model',str(MODEL),'--models-dir',str(MODEL.parent),'--addr','127.0.0.1:'+str(port),
         '--max-body','64','--ctx','135168','--cache-ram','4096','--kv','q8','--threads','8','--chunk',str(chunk),'--mtp',str(mtp),'--vram-margin','512',
         '--think','false','--alias','qwen4-local','--mcp',str(folder/'mcp.json'),'--slot-save-path',str(slots),'--usage-log',str(folder/'usage.json')]
    if fixed:cli+=['--fixed-experts']
    env={k:v for k,v in os.environ.items()if not k.startswith(('STRATA_','LOCAL_ROUTER_','CUDA_INJECTION'))}
    env.update(STRATA_EXPERT_MB='1600',STRATA_API_KEY=key,STRATA_NO_UPDATE_CHECK='1',STRATA_NVRTC=str(APP/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(CACHE))
    env.update(OPTIONS)
    env['PATH']=os.pathsep.join([str(APP/'runtime'),env['PATH']])
    if trace:
        env['PATH']=str(H/'sdk/cuda_cupti/lib')+os.pathsep+env['PATH']
        env['CUDA_INJECTION64_PATH']=str(H/'gpu_trace.dll')
    if sync:env['STRATA_PF_PROF']='1'
    if mode=='floating':env['STRATA_MMQ']='disabled-for-study'
    assert mode in ('auto','floating')
    started=time.monotonic()
    def call(path,body=None,timeout=10):return api(url,path,body,timeout,key)
    with (folder/'stdout.log').open('wb')as out,(folder/'stderr.log').open('wb')as err:
        proc=subprocess.Popen(cli,env=env,cwd=folder,stdout=out,stderr=err,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            print('Loading',folder.name,chunk,'trace',trace,mode,'sync',sync,now(),flush=True)
            while time.monotonic()-started<280:
                if proc.poll()is not None:raise RuntimeError('Benchmark process ended',proc.returncode,(folder/'stderr.log').read_text(encoding='utf8',errors='replace')[-530:])
                try:
                    if call('/health',timeout=1).get('status')=='ok':
                        if call('/v1/models')['data'][0]['meta']['n_ctx']==135168:break
                except (requests.RequestException,RuntimeError,KeyError):pass
                time.sleep(.55)
            else:raise TimeoutError('Lab server failed to start')
            idle()
            mt=call('/api/stats')
            assert mt['device']=='NVIDIA GeForce RTX 4060'and mt['ctx']==135168
            x,hist=adjust(call,capacity if fixed else None)
            config=dict(engine=sha(EXE),chunk=chunk,trace=trace,mode=mode,synchronized=sync,mtp=mtp,threads=8,ctx=135168,kv='q8',cache_ram=4096,
                     fixed=fixed,slots=x['expert_slots'],mib=x['expert_cache_mib'],target=capacity if fixed else None,adjustments=hist,start_s=round(time.monotonic()-started,3))
            launched=psutil.Process(proc.pid).cmdline()
            daily=read(PRIOR/'verification-host.json')['settings']['flags']
            assert all(launched[launched.index(k)+1]==v for k,v in daily.items()),'daily configuration mismatch'
            config['flags_checked']=daily
            save(folder/'config.json',config)
            print('Ready',folder.name,config['slots'],'slots',x['vram_free_mib'],'MiB free',config['start_s'],'s',flush=True)
            if trace and not (folder/'profile-status.txt').exists():raise RuntimeError('Profiling callback unavailable')
            sensor=tm.Sensor()
            try:yield dict(call=call,url=url,key=key,trace=trace,folder=folder,pid=proc.pid,sensor=sensor,config=config)
            finally:sensor.close()
        finally:
            if proc.poll()is None:
                proc.terminate()
                try:proc.wait(timeout=20)
                except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=8)
            print('Closed isolated process',folder.name,now(),flush=True)
