"""Study-specific clone of the qop19 isolated runner. Check all flags, with draft depth varied explicitly."""
from base28 import *
import runtime28 as r
from server19 import idle,api,MODEL,APP,PRIOR,adjust,TARGET,tm,psutil,secrets,socket,requests
@contextlib.contextmanager
def experiment(folder,*,chunk=2048,trace=False,mode='auto',sync=False,fixed=True,capacity=TARGET,mtp=1):
    idle();folder.mkdir(exist_ok=False,parents=True)
    slots=folder/'slots';slots.mkdir();save(folder/'mcp.json',{'mcpServers':{}})
    with socket.socket()as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    key=secrets.token_hex(32);url='http://127.0.0.1:'+str(port)
    cli=[str(r.st.EXE),'serve','--backend','cuda','--gpu','--model',str(MODEL),'--models-dir',str(MODEL.parent),'--addr','127.0.0.1:'+str(port),
         '--max-body','64','--ctx','135168','--cache-ram','4096','--kv','q8','--threads','8','--chunk',str(chunk),'--mtp',str(mtp),'--vram-margin','512',
         '--think','false','--alias','qwen4-local','--mcp',str(folder/'mcp.json'),'--slot-save-path',str(slots),'--usage-log',str(folder/'usage.json')]
    if fixed:cli+=['--fixed-experts']
    env={k:v for k,v in os.environ.items()if not k.startswith(('STRATA_','LOCAL_ROUTER_','CUDA_INJECTION'))}
    env={k:v for k,v in env.items()if not k.startswith(('DEEPSEEK','OPENAI_API_KEY','HF_TOKEN'))}
    env.update(STRATA_EXPERT_MB='1600',STRATA_API_KEY=key,STRATA_NO_UPDATE_CHECK='1',STRATA_NVRTC=str(APP/'runtime/nvrtc64_130_0.dll'),XDG_CACHE_HOME=str(r.st.CACHE))
    env.update(r.st.OPTIONS)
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
            config=dict(engine=sha(r.st.EXE),chunk=chunk,trace=trace,mode=mode,synchronized=sync,mtp=mtp,threads=8,ctx=135168,kv='q8',cache_ram=4096,
                     fixed=fixed,slots=x['expert_slots'],mib=x['expert_cache_mib'],target=capacity if fixed else None,adjustments=hist,start_s=round(time.monotonic()-started,3))
            launched=psutil.Process(proc.pid).cmdline()
            baseline=read(PRIOR/'verification-host.json')['settings']['flags']
            assert baseline['--mtp']=='1'and mtp in (0,1)
            daily={**baseline,'--mtp':str(mtp)}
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
