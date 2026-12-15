from pathlib import Path
import os,sys,json,hashlib,datetime,time,re
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
O=ROOT/'outputs'
OUT=O/'Qwen4-self-correction'
APP=O/'Qwen4-local'
TRIAL=O/'Qwen4-action-study'
for v in ('qop8','qop9','qop10'):sys.path.insert(0,str(H.parent/v))
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return digest(p.read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
def enc(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def read(p):return json.loads(p.read_bytes())
def save(p,v):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix(p.suffix+'.new11')
    tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    tmp.replace(p)
def frozen(p,v):
    if p.is_file():
        prior=read(p);prior.pop('created');assert enc(prior)==enc(v),p
    else:save(p,dict(v,created=now()))
    return sha(p)
def hashes(files):return {f:digest(b.encode()) for f,b in files.items()}
