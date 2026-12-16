"""The CUDA subprocess exits before the ordinary server reclaims the device."""
from base28 import *
import runtime28 as r
def invoke(name,script,args=()):
    r.check()
    with r.st.reserve(name)as root:
        env={k:v for k,v in os.environ.items()if not k.startswith(('DEEPSEEK','HF_TOKEN','DASHSCOPE','OPENAI_API_KEY'))}
        env.update(PYTORCH_ALLOC_CONF='max_split_size_mb:128',OMP_NUM_THREADS='3')
        proc=subprocess.Popen(['py','-3.11','-B','-X','utf8','-u',str(H/script),*args],env=env,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            while proc.poll()is None:
                try:proc.wait(timeout=3)
                except subprocess.TimeoutExpired:r.st.idle()
        finally:
            if proc.poll()is None:proc.terminate();proc.wait(15)
        if proc.returncode:raise RuntimeError('training child stopped',proc.returncode)
if __name__=='__main__':invoke(sys.argv[1],sys.argv[2],sys.argv[3:])
