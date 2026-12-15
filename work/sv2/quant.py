"""Read GGUF directory data only and compare composition at the deployed source revision."""
from pathlib import Path
import sys,json,hashlib,requests,collections,math
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'work/qwen4-backend'))
from weight_audit import Header
lineage=json.loads((ROOT/'outputs/Qwen4-weight-transfer/lineage.json').read_text(encoding='utf8'))
revision=lineage['revision'];repo=lineage['base_repo']
meta=requests.get(f'https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true',timeout=12).json()
assert meta['sha']==revision
labels={0:'F32',1:'F16',8:'Q8_0',12:'Q4_K',13:'Q5_K',14:'Q6_K',23:'IQ4_XS',30:'BF16',10:'Q2_K',11:'Q3_K',21:'IQ3_S',22:'IQ2_S'}
res={'source':repo,'revision':revision,'scope':'First-shard directory, no new model installed. Counts include all entries bearing _exps in their name. Fractions by element count, not compute or traffic.','variants':{}}
for variant in ['UD-IQ4_XS','UD-Q6_K_XL']:
    files=sorted([x for x in meta['siblings'] if x['rfilename'].startswith(variant+'/')],key=lambda x:x['rfilename'])
    assert len(files)==2
    f=files[0];name=f['rfilename']
    if variant=='UD-IQ4_XS':
        with (ROOT/'outputs/Qwen4-local/models'/Path(name).name).open('rb') as src:buf=src.read(12*1024**2)
        end=Header(buf).start
    else:
        url=f'https://huggingface.co/{repo}/resolve/{revision}/{name}'
        with requests.get(url,headers={'Range':f'bytes=0-{end-1}','Accept-Encoding':'identity'},stream=True,timeout=20) as result:
            assert result.status_code==206 and result.headers.get('Content-Range')==f"bytes 0-{end-1}/{f['size']}",result.status_code
            buf=result.content
    h=Header(buf)
    assert len(h.tensors)==911
    w={'file_bytes':[j['size'] for j in files],'header_bytes':h.start,'first_shard_header_sha256':hashlib.sha256(buf[:h.start]).hexdigest(),'tensors':{},'expert_tensors':{}}
    for key in ('tensors','expert_tensors'):
        counts=collections.Counter();el=collections.Counter()
        for k,(_,ty,dims) in h.tensors.items():
            if key=='expert_tensors' and '_exps' not in k:continue
            counts[labels[ty]]+=1;el[labels[ty]]+=math.prod(dims)
        w[key]=dict(count=counts,elements=el)
    res['variants'][variant]=w
    print(variant,w['file_bytes'],w['tensors']['count'],w['expert_tensors'])
out=ROOT/'outputs/Qwen4-backend-study/precision-directory.json'
out.write_text(json.dumps(res,indent=2)+'\n',encoding='utf8')
