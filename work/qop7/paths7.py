from pathlib import Path
import datetime,hashlib,json
HOME=Path(__file__).resolve().parent
ROOT=HOME.parents[1]
OUT=ROOT/'outputs/Qwen4-turns'
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def hashof(x):return hashlib.sha256(x).hexdigest()
def sha(p):return hashof(p.read_bytes())
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):
    p.parent.mkdir(exist_ok=True,parents=True)
    t=p.with_suffix(p.suffix+'.new')
    t.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf8');t.replace(p)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
