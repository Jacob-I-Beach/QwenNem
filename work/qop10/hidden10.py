"""Hidden checks run separately and never in the host Python process. Python 3.9 checks are a syntax/API screen."""
from base10 import *
import check10,judge10,ast
def hidden(r):
    tag=r['ticket'][:2]
    if tag not in ('02','04'):return {}
    filename,fn=('paired.py','pair_exact')if tag=='02'else('freight.py','tubs')
    src=r['files'].get(filename)
    if not src:return dict(present=False,passed=False)
    preserved=bool(tag!='04'or '# One tub takes 7 tiles. A partial load needs a full tub.' in src)
    base=dict(present=True,source_sha256=r['after'][filename],preserved=preserved,normalized_digest=digest(src.encode()))
    try:
        code=ast.parse(src,feature_version=(3,9))
        api=not any((isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='zip'and any(k.arg=='strict'for k in n.keywords)) or (isinstance(n,ast.ImportFrom)and n.module=='itertools'and any(a.name=='pairwise'for a in n.names)) for n in ast.walk(code))
    except (SyntaxError,ValueError,RecursionError):api=False
    base.update(compatible=api)
    try:
        main=check10.run(src,fn,judge10.cases()[tag])
        base.update(main)
        if tag=='02'and main.get('passed'):
            # Second stream and both streams are supplemental. The original cases are untouched.
            more=src+'\n\ndef mirror(a,b):\n    return pair_exact(a, iter(b))\n'
            sample=judge10.cases()['02']
            base['second_or_both']=check10.run(more,'mirror',sample[:7]+[dict(x,iterator=False)for x in sample[:7]])
    except (ValueError,RecursionError,TypeError)as err:base.update(status='ungradable',error=type(err).__name__,passed=False)
    return base
def controls():
    # The control code also goes through the guest.
    programs=[('04','def tubs(count):\n    # One tub takes 7 tiles. A partial load needs a full tub.\n    return (count+6)//7',True),
       ('04','def tubs(count):\n    return count//7',False),
       ('04','def tubs(count):\n    return count//7 + 1',False),
       ('04','def tubs(count):\n    return int(count/7 + 0.999999)',False),
       ('02','def pair_exact(left,right):\n    a,b=list(left),list(right)\n    if len(a)!=len(b):return None\n    return list(zip(a,b))',True),
       ('02','def pair_exact(left,right):\n    return list(zip(left,right))',False),
       ('02','def pair_exact(left,right):\n    if len(left)==len(right):return list(zip(left,right))',False)]
    out=[]
    for k,src,expect in programs:
        name='freight.py'if k=='04'else'paired.py'
        z=hidden(dict(ticket=k,after={name:digest(src.encode())},files={name:src}))
        assert z['passed']==expect,(k,src,z)
        if k=='02'and expect:assert z['second_or_both']['passed']
        out.append(dict(job=k,source=src,expected=expect,observed=z['passed']))
    return out
if __name__=='__main__':
    check=controls()
    save(OUT/'checker-controls.json',dict(cases=check,script=sha(H/'hidden10.py')))
    print('Guest validated',len(check),'controls')
