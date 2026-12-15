from pathlib import Path
import os,sys,json,hashlib,datetime,time,re
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
O=ROOT/'outputs'
OUT=O/'Qwen4-initiative'
APP=O/'Qwen4-local'
TRIAL=O/'Qwen4-action-study'
sys.path.insert(0,str(ROOT/'work/qop9'))
sys.path.insert(1,str(ROOT/'work/qop8'))
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return digest(p.read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
def enc(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def read(p):return json.loads(p.read_bytes())
def save(p,v):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix(p.suffix+'.new10')
    tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    tmp.replace(p)
def frozen(p,v):
    if p.is_file():
        last=read(p);last.pop('created');assert last==v,p
    else:save(p,dict(v,created=now()))
    return sha(p)
