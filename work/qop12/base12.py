from pathlib import Path
import os,sys,datetime,json,time,re,hashlib
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
O=ROOT/'outputs'
OUT=O/'Qwen4-clarification-4060'
TRIAL=O/'Qwen4-action-study'
APP=O/'Qwen4-local'
for p in ['qop8','qop9','qop10','qop11']:sys.path.insert(0,str(ROOT/'work'/p))
def sha(p):return digest(p.read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
def hashes(files):return {k:digest(s.encode())for k,s in files.items()}
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def read(p):return json.loads(p.read_bytes())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(p,v):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix(p.suffix+'.new12')
    tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    tmp.replace(p)
def freeze(p,v):
    if p.exists():
        j=read(p);j.pop('created');assert enc(j)==enc(v),p
    else:save(p,dict(v,created=now()))
    return sha(p)
