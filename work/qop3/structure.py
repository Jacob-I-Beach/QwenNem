"""Post-hoc reader. Does not change original grades. Run blind to variant identity."""
from scoring import *
def unique(pairs):
    x=dict(pairs)
    if len(x)!=len(pairs):raise ValueError('Duplicate member')
    return x
def normalize(answer):
    text=answer.strip()
    if text.startswith(chr(96)*3) and text.endswith(chr(96)*3) and text.count(chr(96)*3)==2:
        text=text[3:-3].strip()
        if text.lower().startswith('json'):text=text[4:].lstrip()
    try:value=json.loads(text,object_pairs_hook=unique)
    except (ValueError,TypeError):return None
    for _ in range(4):
        if type(value)==list and len(value)==1 and isinstance(value[0],(list,dict)):value=value[0];continue
        if type(value)==dict:
            if len(value)==1 and isinstance(list(value.values())[0],(list,dict)):value=list(value.values())[0];continue
            value=list(value.values());break
        break
    return value
def label(k,ans,finish):
    return finish=='stop' and same(normalize(ans),EXPECTED[k])
def selftests():
    for k,v in EXPECTED.items():
        obj={f'field{j}':w for j,w in enumerate(v)}
        for form in [v,[v],obj,[obj],{'result':v}]:
            assert label(k,json.dumps(form),'stop')
            assert not label(k,json.dumps(form),'length')
        assert not label(k,json.dumps(v+['extra']),'stop')
    assert not label('choice-b','{"a":"USE","b":"TIFF","b":"TIFF"}','stop')
    assert not label('choice-b','["TIFF","USE"]','stop')
    assert not label('concert-b','[23, 1, 590]','stop')
if __name__=='__main__':
    selftests()
    p=DEST/'structure-diagnostic.json'
    data={'scope':'Post-hoc. Defined after observing the first 8-expert baseline. Parse the entire answer if it ends normally. Allow an outer code fence, singleton array or object wrappers and an object in emitted value order. Reject extra fields, duplicate keys, type changes, incomplete outputs or reordered values. A blind manual review is required for labels and task semantics. Original metrics stay unchanged.',
          'sha256':sha(Path(__file__)),'cases':len(EXPECTED)}
    if p.exists():assert read(p)==data
    else:save(p,data)
