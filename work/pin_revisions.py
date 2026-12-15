"""Record public model metadata only. Do not fetch any model weights."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from urllib.parse import quote
import urllib.request


OLMO='allenai/OLMo-2-0325-32B'
refs=[(OLMO,r) for r in ['stage1-step0-tokens0B','stage1-step1000-tokens9B','stage1-step359000-tokens3012B','stage1-step721901-tokens6056B','main']]
refs += [('allenai/OLMo-2-0325-32B-Instruct','main'),('Qwen/Qwen2.5-32B-Instruct','main'),('huihui-ai/Qwen2.5-32B-Instruct-abliterated','main'),('Qwen/Qwen3-30B-A3B-Base','main')]


def metadata(pair):
    model,rev=pair
    url='https://huggingface.co/api/models/'+model+'/revision/'+quote(rev,safe='')
    with urllib.request.urlopen(url,timeout=15) as res:
        data=json.load(res)
    sha=data['sha']
    shards=[s['rfilename'] for s in data['siblings'] if s['rfilename'].endswith('.safetensors')]
    assert len(sha)==40 and shards
    return {'model':model,'revision':rev,'commit':sha,'safetensors_files':len(shards),'url':'https://huggingface.co/'+model+'/tree/'+sha}


with ThreadPoolExecutor(max_workers=4) as pool:
    records=list(pool.map(metadata,refs))
Path(__file__).with_name('checkpoint-revisions.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print(f'Pinned {len(records)} public revisions and verified that each lists safetensors weights.')
