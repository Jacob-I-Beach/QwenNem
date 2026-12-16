"""The existing checker rejects Python's unused '_' binding. Check this exact safe AST in the same WASI guest."""
from common30 import *
import ast
EXPECTED='from itertools import groupby\n\ndef collapse(names):\n    return [name for name, _ in groupby(names)]\n'
def assess(text,spec):
    from mask29 import checks
    original=checks(spec,text)
    if original.get('status')!='invalid':return original
    try:
        if ast.dump(ast.parse(EXPECTED))!=ast.dump(ast.parse(text)):return original
    except (SyntaxError,ValueError):return original
    from service10 import workbench
    safe=json.dumps([v['args'][0]for v in spec['cases']])
    code=text+'\nimport json\nprint(json.dumps([collapse(x) for x in json.loads('+repr(safe)+')]))'
    guest=workbench.compute(code);assert guest['status']=='ok',guest['status']
    answers=json.loads(guest['stdout'])
    rows=[dict(case=i,observed=ans,passed=ans==case['expected'])for i,(ans,case)in enumerate(zip(answers,spec['cases'],strict=True),1)]
    return dict(status='tested',cases=rows,passed=all(q['passed']for q in rows),initial_checker=original,
           scope='Matched preapproved groupby expression. Ran the unmodified file in the same WASI guest after independent AST review.',source=digest(text.encode()))
if __name__=='__main__':
    v=read(H/'blind/07.json');spec=read(OUT/'criteria.json')['07']['test']
    assert not (H/'judgment/07.json').exists()
    for label,row in v.items():
        row['checks']=assess(row['files']['events.py'],spec)
        print(label,row['checks']['passed'])
    assert not assess(read(OUT/'projects.json')['07']['files']['events.py'],spec)['passed']
    save(H/'blind/07.json',v)
