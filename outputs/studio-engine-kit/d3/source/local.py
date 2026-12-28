"""Local-only D3 helper. No personal histories or release reserves."""
import sys,os,time,json,hashlib,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
D1=ROOT.parent/'2026-12-27-d1'
D2=ROOT.parent/'2026-12-27-d2'
RIG=Path(json.loads((D1/'where.json').read_bytes())['rig'])
PKG=D1.parents[1]/'Windows'
EXPORTS=ROOT/'views'
KIT=ROOT/'release'
RUN=ROOT/'runs'
for p in [EXPORTS,KIT,RUN]:p.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_bytes())
def write(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    temp=p.with_suffix(p.suffix+'.part')
    temp.write_bytes((json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode('utf8'))
    temp.replace(p)
def rows(p):return [json.loads(t)for t in p.read_bytes().splitlines()if t.strip()]
def log(*v):print(time.strftime('%X'),*v,flush=True)
def sha(f):
    h=hashlib.sha256()
    with f.open('rb')as stream:
        while b:=stream.read(8<<20):h.update(b)
    return h.hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True).encode()).hexdigest()
def halt():
    if (ROOT/'halt').exists():raise InterruptedError()
def require(f,expected):
    value=sha(f)
    assert value==expected,f.name
    return value
id1=read(D1/'identity.json')
ASSESS=RIG.parent/'Qwen4-divergence-study/tensor-atlas.json'
model_files=sorted(id1['shards'].keys())
zero=D1/'exports/noop'
def basics():
    require(D1/'reader.exe',read(D1/'build.json')['binary'])
    require(PKG/'trial-engine/rustingstrata.exe',id1['release'])
    require(zero/'side.q8',read(D1/'sidecars.json')['sha']['noop'])
def full():
    basics()
    result={}
    for name in model_files:
        result[name]=require(RIG/'models'/name,id1['shards'][name])
        log('verified',name)
    manifest=read(zero/'binding.json')['tensors']
    assert len(manifest)==30
    index={r['name']:r for r in read(ASSESS)['rows']}
    ranges=[]
    with (RIG/'models'/model_files[0]).open('rb')as f,(zero/'side.q8').open('rb')as side:
        for k,rec in manifest.items():
            t=index[k]
            assert t['shard']==1 and t['ggml_type']==rec['ty']==8 and rec['span']==t['byte_span_including_padding'] and rec['dims']==t['shape_gguf']
            start=t['byte_offset_in_shard'];end=start+rec['span']
            assert all(end<=a or start>=b for a,b in ranges)
            ranges.append((start,end))
            f.seek(start);side.seek(rec['offset'])
            assert f.read(rec['span'])==side.read(rec['span'])
    return dict(shards=result,engine=id1['release'],verified_views=len(manifest),protected_bytes=sum(b-a for a,b in ranges),noop=sha(zero/'side.q8'))
if __name__=='__main__':write(ROOT/(sys.argv[1]+'.json'),full())
