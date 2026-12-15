from pathlib import Path
import os,sys,time,json,re,datetime,hashlib,shutil,statistics
H=Path(__file__).resolve().parent
ROOT=H.parents[1];O=ROOT/'outputs';OUT=O/'Qwen4-phase-two'
PRE=H.parent/'qop12';LAST=H.parent/'qop20';PRIOR=O/'Qwen4-program'
APP=O/'Qwen4-local';SRC=H/'engine';ARCH=H.parent/'qop2/base.zip'
sys.path.extend([str(LAST),str(H.parent/'qop19'),str(H.parent/"qop18"),str(PRE)])
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def enc(d):return json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def read(p):return json.loads(p.read_bytes())
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.writing')
    tmp.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
    for i in range(50):
        try:tmp.replace(p);return
        except PermissionError:
            if i==49:raise
            time.sleep(.08)
def freeze(p,v):
    if p.exists():
        t=read(p);t.pop('created');assert t==json.loads(enc(v)),p
    else:save(p,dict(v,created=now()))
    return sha(p)

DOCS=read(ROOT/"work/qop1/program.json")
SUITE=OUT/"suite-v1";TEACH=OUT/"teaching-v1";RESULTS=OUT/"baseline";W=H/"active"
