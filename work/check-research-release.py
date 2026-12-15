from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from unittest.mock import patch
import hashlib
import importlib.util
import io
import json
import subprocess
import sys

work=Path(__file__).resolve().parent
kit=work.parent/'outputs'/'evidence-and-compute-kit.zip'
with TemporaryDirectory(dir=work) as tmp:
    root=Path(tmp)
    with ZipFile(kit) as z:
        z.extractall(root)
        for name,h in json.loads(z.read('manifest-sha256.json')).items(): assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
    subprocess.run([sys.executable,str(root/'verify_study.py')],cwd=root,check=True)
    spec=importlib.util.spec_from_file_location('probe',root/'target_ask.py'); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    target=work/'context-study'/'prepared-target'; manifest=json.loads((target/'manifest.json').read_text(encoding='utf8')); selected=next(r for r in manifest if r['mode']=='nested_medium')
    def fake(request,timeout):
        payload=json.loads(request.data); assert payload['stream'] and payload['id_slot']==0
        is_target=payload['max_tokens']!=1
        if is_target:
            assert payload['cache_prompt'] and hashlib.sha256(payload['messages'][0]['content'].encode()).hexdigest()==selected['sha256']
        items=[{'choices':[{'delta':{'reasoning_content':'...'}}]},{'choices':[{'delta':{'content':'example'},'finish_reason':'stop'}]},
               {'choices':[],'usage':{'prompt_tokens':selected['user_text_tokens']+15,'completion_tokens':1,'prompt_tokens_details':{'cached_tokens':500 if is_target else 0}}}]
        return io.BytesIO(b''.join(b'data: '+json.dumps(r).encode()+b'\n\n' for r in items)+b'data: [DONE]\n\n')
    receipt=root/'receipt.json'
    with patch.object(mod,'urlopen',side_effect=fake) as calls, patch.object(sys,'argv',['target_ask.py',str(target),'nested_medium','--model','test','--prime','small','--out',str(receipt)]):mod.main(); assert calls.call_count==2
    out=json.loads(receipt.read_text()); assert out['actual_length_check']=='consistent with prepared length' and out['receipt']['first_content_s']>=out['receipt']['first_output_s']
print('Extracted kit and local Qwen4 streaming/priming entrypoint passed independent delivery checks.')
