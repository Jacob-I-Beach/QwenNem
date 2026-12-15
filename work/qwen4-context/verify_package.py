import hashlib
from contextlib import closing
import io
import json
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

import context_lab as lab


root=Path(__file__).resolve().parent
enc=lab.tokenizer(root/'tiktoken.model')
targets=[root/'delivery'/s for s in ('archive-128k','archive-256k')]
cross=[]
for folder in targets:
    summary=json.loads((folder/'summary.json').read_text())
    cases=json.loads((folder/'cases.json').read_text())
    cross.append([(q['question'],q['gold']) for q in cases])
    with closing(sqlite3.connect((folder/'archive.sqlite').resolve().as_uri()+'?mode=ro',uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
        docs={lab.doc_id(k):t for k,t in db.execute('SELECT n,text FROM docs ORDER BY n')}
        archive=''.join(docs.values())
        assert hashlib.sha256(archive.encode()).hexdigest()==summary['archive_sha256']
        assert len(enc.encode_ordinary(archive))==summary['archive_text_tokens']
        for q in cases:
            assert lab.retrieve(db,q['question'])==q['selection']
            direct=[docs[k] for k in q['sources']]
            if q['family']=='total':
                assert int(q['gold'])==sum(int(re.search(r'is (\d+) units',t)[1]) for t in direct)
            else:
                assert q['gold'] in direct[-1]
                for curr,next_id in zip(direct,q['sources'][1:]):
                    assert '[['+next_id+']]' in curr
            assert set(q['sources'])<=set(q['selection']['adaptive'])
            assert lab.grade(q,json.dumps({'answer':q['gold'],'sources':q['sources']}))=={'parsed':True,'answer_exact':True,'source_set_exact':True}
        assert not lab.grade(cases[0],'unparseable output')['parsed']
assert cross[0]==cross[1]

q,_=lab.run(targets[0],'linked','revision-1')
message=json.dumps({'answer':q['gold'],'sources':q['sources']})
fixtures=[{'choices':[{'delta':{'reasoning_content':'...'}}]}, {'choices':[{'delta':{'content':message},'finish_reason':'stop'}]},
          {'choices':[],'usage':{'prompt_tokens':290,'completion_tokens':54}}]
wire=b''.join(b'data: '+json.dumps(v).encode()+b'\n\n' for v in fixtures)+b'data: [DONE]\n\n'
with patch('urllib.request.urlopen',return_value=io.BytesIO(wire)):
    reply=lab.ask('http://127.0.0.1:8080/v1/chat/completions','test-model','test',10)
assert reply['text']==message and reply['first_output_seconds']<=reply['first_content_seconds'] and reply['usage']['prompt_tokens']==290

zip_path=root.parent.parent/'outputs'/'qwen4-context-lab.zip'
with ZipFile(zip_path,'w',compression=ZIP_DEFLATED,compresslevel=7) as z:
    for name in ('README.txt','context_lab.py'):
        z.write(root/name,name)
    for folder in targets:
        for name in ('summary.json','cases.json','archive.sqlite'):
            z.write(folder/name,folder.name+'/'+name)
with ZipFile(zip_path) as z, TemporaryDirectory(dir=root) as tmp:
    assert z.testzip() is None and len(z.namelist())==8
    z.extractall(tmp)
    _,text=lab.run(Path(tmp)/'archive-256k','adaptive','total-1')
    assert text.strip()==(root/'adaptive-check.txt').read_text().strip()
print(f'Verified both archive hashes and counts, 64 cases, independent gold values and source chains, the mock streaming response, and all eight archive entries. {zip_path.stat().st_size:,} bytes.')
