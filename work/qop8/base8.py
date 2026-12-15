from pathlib import Path
import json,hashlib,datetime
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
OUT=ROOT/'outputs/Qwen4-evidence-recovery'
TRIAL=ROOT/'outputs/Qwen4-action-study'
APP=ROOT/'outputs/Qwen4-local'
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,value):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix(p.suffix+'.new8')
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    tmp.replace(p)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
