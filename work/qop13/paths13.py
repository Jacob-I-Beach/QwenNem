from pathlib import Path
import time,os,sys,json,hashlib,datetime,shutil,re
H=Path(__file__).resolve().parent
ROOT=H.parents[1]; O=ROOT/'outputs'; OUT=O/'Qwen4-phase-memory'; APP=O/'Qwen4-local'
SRC=H/'engine'; PRE=H.parent/'qop12'; ARCH=H.parent/'qop2/base.zip'
sys.path.insert(0,str(PRE))
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def read(p):return json.loads(p.read_bytes())
def save(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix(p.suffix+'.up13')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8');tmp.replace(p)
def freeze(p,v):
    if p.exists():
        a=read(p);a.pop('created');assert enc(a)==enc(v),p
    else:save(p,dict(v,created=now()))
    return sha(p)
