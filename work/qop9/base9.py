from pathlib import Path
import sys,json,datetime,hashlib,os,time,re
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
OUT=ROOT/'outputs/Qwen4-selective-answer'
PREV=ROOT/'outputs/Qwen4-evidence-recovery'
APP=ROOT/'outputs/Qwen4-local'
TRIAL=ROOT/'outputs/Qwen4-action-study'
sys.path.insert(0,str(H.parent/'qop8'))
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def enc(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix(p.suffix+'.new9')
    tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8');tmp.replace(p)
def freeze(p,v):
    if p.exists():
        r=read(p);r.pop('created');assert v==r,p
    else:save(p,dict(v,created=now()))
    return sha(p)
