from pathlib import Path
import os,sys,time,json,datetime,hashlib,re,shutil,statistics
H=Path(__file__).resolve().parent
ROOT=H.parents[1];O=ROOT/'outputs';APP=O/'Qwen4-local'
OUT=O/'Qwen4-tool-discovery'
LAST=H.parent/'qop14'
OLD=O/'Qwen4-adaptive-verification'
LIVE=APP/'state/qwen-desktop-profile'
sys.path.extend([str(LAST),str(H.parent/'qop12')])
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with p.open('rb')as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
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
