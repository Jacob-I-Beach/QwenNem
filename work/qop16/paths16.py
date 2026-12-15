from pathlib import Path
import os,sys,time,json,datetime,hashlib,re,shutil,statistics
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
O=ROOT/'outputs';OUT=O/'Qwen4-shared-transfer';APP=O/'Qwen4-local'
PRE=H.parent/'qop12';SRC=H/'engine';ARCH=H.parent/'qop2/base.zip'
WT=H.parent/'qwen4-weight-transfer'
sys.path.append(str(PRE))
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def enc(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def read(p):return json.loads(p.read_bytes())
def save(p,v):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix(p.suffix+'.creating')
    tmp.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode());tmp.replace(p)
def freeze(p,v):
    if p.exists():
        t=read(p);t.pop('created');assert t==json.loads(enc(v)),p
    else:save(p,dict(v,created=now()))
    return sha(p)
BLOCKS=[8,16,24,32,35,37,38,39]
