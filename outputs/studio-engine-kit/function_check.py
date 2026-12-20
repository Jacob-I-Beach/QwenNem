"""Evaluate copies of reviewed expressions only, never run model-generated source."""
from itertools import groupby,product
import ast
import re

def bad_edges(xs):
    return sum(a != b for a, b in zip([None] + xs, xs + [None]))
def good_offset(xs):
    return sum(a != b for a, b in zip(xs, xs[1:])) + bool(xs)
def good_head(xs):
    return bool(xs) + sum(a != b for a, b in zip(xs, xs[1:]))
def good_one(xs):
    return 1 + sum(a != b for a, b in zip(xs, xs[1:])) if xs else 0
def good_ternary(xs):
    return sum(a != b for a,b in zip(xs,xs[1:])) + (1 if xs else 0)

def good_end(xs):
    return sum(a != b for a,b in zip(xs,xs[1:])) + 1 if xs else 0
def good_count(xs):
    return len(xs) - sum(a == b for a,b in zip(xs,xs[1:])) if xs else 0
def good_sentinel(xs):
    return sum(a != b for a,b in zip([None]+xs,xs)) if xs else 0
def bad_first(xs):
    return sum(x!=y for x,y in zip([xs[0]],xs[1:])) + 1 if xs else 0
def body(s):
    s=s.strip()
    fence=chr(96)*3
    match=re.search(fence+r'(?:py(?:thon)?)?\s*(.*?)'+fence,s,re.S)
    tree=ast.parse(match.group(1)if match else s)
    assert len(tree.body)==1
    func=tree.body[0]
    assert isinstance(func,ast.FunctionDef) and func.name=='spans'
    assert [a.arg for a in func.args.args]==['xs']
    return ast.dump(ast.Module(body=func.body,type_ignores=[]))

def check(s):
    import inspect
    try:code=body(s)
    except (SyntaxError,AssertionError,TypeError):return None
    for f in [bad_edges,good_offset,good_head,good_one,good_ternary,good_end,good_count,good_sentinel,bad_first]:
        if body(inspect.getsource(f).replace('def '+f.__name__,'def spans'))!=code:continue
        failed=[];n=0
        for k in range(7):
            for p in product([0,1,3],repeat=k):
                n+=1
                gold=sum(1 for _ in groupby(p))
                actual=f(list(p))
                if actual!=gold:failed.append((p,actual,gold))
        return dict(pass_n=n-len(failed),tests=n,one_zero=f([0]),mixed=f([0,0,3,0,0,3,3]))
    return None
def versions(s):
    fence=chr(96)*3
    chunks=re.findall(fence+r'(?:py(?:thon)?)?\s*(.*?)'+fence,s,re.S)
    return [check(c)for c in (chunks or [s])]
if __name__=='__main__':
    from pathlib import Path
    import json
    for row in json.loads(Path(__file__).with_name('measurements.json').read_bytes())['rows']:
        c=row.get('receipts',{}).get('coding')
        if c and 'reply' in c:print(row['name'],versions(c['reply']))
