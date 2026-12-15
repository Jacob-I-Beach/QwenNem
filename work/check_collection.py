from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from collect import collect
from large_eval import grade, instances, load, write_jsonl


with TemporaryDirectory(dir=Path(__file__).resolve().parent) as temporary:
    root=Path(temporary)
    cases=instances(2,100)
    write_jsonl(root/'prompts.jsonl',[{'id':c['id'],'prompt':c['prompt']} for c in cases])
    answers=[{'content':cases[0]['gold']},{'content':'Answer: '+cases[1]['gold']+'.'},
             {'content':'','refusal':'declined'},{'content':'ambiguous'}]

    def reply(request,timeout):
        item=json.loads(request.data)
        assert item['model']=='test' and len(item['messages'])==1 and 'gold' not in item['messages'][0]
        return BytesIO(json.dumps({'choices':[{'message':answers.pop(0),'finish_reason':'stop'}]}).encode())

    with patch('urllib.request.urlopen',side_effect=reply) as call:
        for _ in range(2):
            collect(root/'prompts.jsonl',root/'results','test','http://127.0.0.1:8000/v1/chat/completions',64,30)
        assert call.call_count==4
    result=grade(cases,load(root/'results'/'responses.jsonl'))
    assert [r['correct'] for r in result.values()]==[True,True,False,False]
    assert [r['refused'] for r in result.values()]==[False,False,True,False]
print('Collection, resumption, grading and preservation of ambiguous output verified with a mock response source.')
