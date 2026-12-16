"""Loopback-only CPU teacher runs on the synthetic training tasks. No student test items."""
from upstream27 import TEACHERS
from audition27 import *
import socket,secrets,requests
def run(teacher):
    root=H/'teachers';market=read(OUT/'teachers.json');exe=next((H/'llamacpu').rglob('llama-server.exe'))
    name,commit,size,checksum=TEACHERS[teacher];file=root/(name+'-Q5_K_M.gguf')
    assert sha(exe)==market['server']and sha(file)==checksum
    with socket.socket()as probe:probe.bind(('127.0.0.1',0));port=probe.getsockname()[1]
    with tempfile.TemporaryDirectory(prefix='cpu27-')as tmp,requests.Session()as http:
        http.trust_env=False
        key=secrets.token_hex(24);loc=Path(tmp)/'loop.key';loc.write_text(key,encoding='ascii')
        http.headers['Authorization']='Bearer '+key
        url='http://127.0.0.1:'+str(port)
        cmd=[str(exe),'--model',str(file),'--alias',teacher,'--host','127.0.0.1','--port',str(port),'--api-key-file',str(loc),'--ctx-size','4096','--jinja','--reasoning','off','--threads','5','--threads-batch','6','--parallel','1','--n-gpu-layers','0','--no-warmup','--log-disable']
        env={k:v for k,v in os.environ.items()if not k.startswith(('LLAMA_','HF_','OPENAI','DEEPSEEK'))}
        with (H/(teacher+'.log')).open('wb')as log:
            proc=subprocess.Popen(cmd,cwd=exe.parent,stdin=subprocess.DEVNULL,stdout=log,stderr=log,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                for _ in range(180):
                    if proc.poll()is not None:raise RuntimeError('Local model stopped')
                    try:
                        if http.get(url+'/health',timeout=2).ok:break
                    except requests.RequestException:pass
                    time.sleep(.5)
                else:raise TimeoutError
                def send(k,q):
                    q={n:v for n,v in q.items()if n in ['model','messages','tools']}
                    q.update(temperature=0,seed=2739,max_tokens=144)
                    a=http.post(url+'/v1/chat/completions',json=q,timeout=45,allow_redirects=False)
                    if a.status_code!=200:raise RuntimeError('Local response '+str(a.status_code)+' '+a.text[:240])
                    return a.json()
                n=0
                for k,c in records().items():
                    p=H/'audition'/teacher/(k+'.json')
                    if not p.exists():save(p,play(c,teacher,send))
                    n+=read(p)['accepted']
                    if (int(k[1:3])%4==3 and k[-1]=='1')or k=='t000':print(teacher,k,n,'accepted',now(),flush=True)
            finally:
                if proc.poll()is None:
                    proc.terminate();proc.wait(20)
if __name__=='__main__':
    for tag in ['ministral','qwen']:run(tag)
