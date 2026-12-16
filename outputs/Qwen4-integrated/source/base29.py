"""Paths for the native integration trial. All exercise inputs are authored fiction."""
from pathlib import Path
import os,sys,re,time,json,collections,hashlib,datetime,itertools,shutil,tempfile,statistics,subprocess,copy,contextlib
H=Path(__file__).resolve().parent;P=H.parent;ROOT=P.parent;O=ROOT/'outputs';OUT=O/'Qwen4-integrated'
PRE=P/'qop28';R4=O/'Qwen4-student-r4'
for d in [PRE,P/'qop15',P/'qop21',P/'qop22']:sys.path.insert(0,str(d))
RUN=H/'runs';F=H/'sessions';APP=O/'Qwen4-local'
def read(p):return json.loads(p.read_bytes())
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    q=p.with_name(p.name+'.new')
    q.write_bytes((json.dumps(x,ensure_ascii=False,indent=1)+'\n').encode());q.replace(p)
def pin(p,x):
    if p.exists():assert read(p)==x,p
    else:save(p,x)
    return sha(p)
def mapping(arm):return ('r4'if arm in 'BC'else'base',arm in 'CD')
