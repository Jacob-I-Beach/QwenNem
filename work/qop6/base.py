"""Native experiment shared helpers. No user or study-specific information passed to the improvement."""
from pathlib import Path
import json,hashlib,datetime
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'outputs/Qwen4-action-study'
def enc(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,o):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix('.new')
    tmp.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    tmp.replace(p)
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
