from pathlib import Path
import hashlib,json,sys,time,os,collections,math
ROOT=Path(__file__).resolve().parent
APP=ROOT/'host/Windows'
original=Path(json.loads((ROOT/'where.json').read_bytes())['rig'])
O=original.parent
W=O.parent/'work'
meta=json.loads((O/'Qwen4-divergence-study/tensor-atlas.json').read_bytes())
PIN=json.loads((O/'Qwen4-weight-transfer/lineage.json').read_bytes())
upper=json.loads((O/'Qwen4-student-r4/upstream.json').read_bytes())
def file_hash(path):
    h=hashlib.sha256()
    with path.open('rb')as f:
        while b:=f.read(8<<20):h.update(b)
    return h.hexdigest()
def bf(k):
    return W/('qop28' if k.startswith(('model.language_model.layers.36.','model.language_model.layers.37.'))else 'qop27')/'weights'/(k+'.bf16')
if __name__=='__main__':
    results={}
    for k,item in PIN['shards'].items():
        path=original/'models'/k
        assert path.stat().st_size==item['bytes']
        results[k]=file_hash(path)
        assert results[k]==item['sha256']
        print(k,'verified',flush=True)
    for k,item in upper['tensors'].items():
        assert bf(k).stat().st_size==item['length'] and file_hash(bf(k))==item['sha256'],k
    engine=APP/'trial-engine/rustingstrata.exe'
    output=dict(shards=results,source=PIN['base_repo'],revision=PIN['revision'],release=file_hash(engine),
       stock=upper['source'],stock_revision=upper['revision'],stock_files=len(upper['tensors']),stock_bytes=sum(x['length'] for x in upper['tensors'].values()),
       changed=collections.Counter(r['storage_family']for r in meta['rows'] if r['differs_from_stock']),
       tools={f'r{i}':file_hash(W/f'qop{24+i}'/f'r{i}.exe') for i in [2,4]})
    print(output)
    (ROOT/'identity.json').write_text(json.dumps(output,indent=2),'utf8')
