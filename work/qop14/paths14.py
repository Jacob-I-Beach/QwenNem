from pathlib import Path
import os,sys,time,json,datetime,hashlib,re,shutil,statistics
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
O=ROOT/'outputs'
OUT=O/'Qwen4-adaptive-verification'
APP=O/'Qwen4-local'
OLD=H.parent/'qop13'
PRE=H.parent/'qop12'
SRC=H/'engine'
ARCH=H.parent/'qop2/base.zip'
P=O/'Qwen4-phase-memory'
sys.path[:0]=[str(OLD),str(PRE)]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def enc(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def read(p):return json.loads(p.read_bytes())
def save(p,v):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix(p.suffix+'.writing')
    tmp.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode());tmp.replace(p)
def freeze(p,v):
    if p.exists():
        t=read(p);t.pop('created');assert t==json.loads(enc(v)),p
    else:save(p,dict(v,created=now()))
    return sha(p)
