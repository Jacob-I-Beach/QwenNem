"""A Python function checker for synthetic fixtures. Only the WASI guest evaluates a proposed solution."""
from pathlib import Path
import sys,json,hashlib,re
def digest(x):return hashlib.sha256(x).hexdigest()
def enc(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()

import ast,stat,secrets
def public_check(path,func,tests,caller):
    if not isinstance(path,str)or not re.fullmatch(r'[A-Za-z]\w{0,50}\.py',path):raise ValueError('Choose one regular Python file in the test root.')
    root=caller.resolve(strict=True)
    p=root/path
    if not p.is_file() or p.is_symlink()or p.resolve()!=p or p.stat().st_size>4200 or p.stat().st_nlink!=1 or getattr(p.lstat(),'st_file_attributes',0)&1024:
        raise ValueError('No eligible saved file.')
    content=p.read_bytes()
    t=run(content.decode('utf8'),func,tests)
    t.update(path=path,source_sha256=digest(content),stable=digest(p.read_bytes())==digest(content))
    return t
def parse_source(text,fn):
    if not isinstance(fn,str)or not re.fullmatch(r'[a-z][a-z0-9_]{0,40}',fn)or len(text)>4200:raise ValueError('Use a short, standalone Python function.')
    try:mod=ast.parse(text)
    except (ValueError,SyntaxError,RecursionError):raise ValueError('Cannot parse function.')
    defs=[x for x in mod.body if isinstance(x,ast.FunctionDef)and x.name==fn]
    def marker(n):
        return (isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
                and re.fullmatch(r'_?[A-Z][A-Z_0-9]{0,48}',n.targets[0].id)
                and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name)
                and n.value.func.id=='object' and not n.value.args and not n.value.keywords)
    allowed={n.targets[0].id for n in mod.body if marker(n)}
    if len(defs)!=1 or len(mod.body)>10 or any(not isinstance(n,(ast.FunctionDef,ast.Import,ast.ImportFrom))and not marker(n) and not(isinstance(n,ast.Expr)and isinstance(n.value,ast.Constant)and isinstance(n.value.value,str))for n in mod.body):
        raise ValueError('Supply a module with standalone functions only.')
    for n in ast.walk(mod):
        if isinstance(n,ast.FunctionDef)and (n.decorator_list or n.name.startswith('_')):raise ValueError('Decorated or private definitions not supported.')
        if isinstance(n,ast.ImportFrom)and (n.level or n.module not in ('itertools','math','collections','typing','functools')):raise ValueError('Unsupported module.')
        if isinstance(n,ast.Import)and any(a.name not in ('itertools','math','collections','typing','functools')for a in n.names):raise ValueError('Unsupported module.')
        if isinstance(n,ast.alias)and(n.asname or n.name).startswith('_'):raise ValueError('Unsupported alias.')
        if isinstance(n,ast.Attribute)and n.attr.startswith('_'):raise ValueError('Unsupported attribute.')
        if isinstance(n,ast.Name)and ((n.id.startswith('_')and n.id not in allowed)or n.id in ('eval','exec','compile','open','print','getattr','setattr','globals','locals','vars','breakpoint','input','exit','quit')):
            raise ValueError('Only pure function definitions are supported.')
def run(text,func,cases):
    parse_source(text,func)
    if not isinstance(cases,list)or not 1<=len(cases)<=16 or len(enc(cases))>3000:raise ValueError('Use 1 to 16 short input cases.')
    for e in cases:
        if not isinstance(e,dict)or not isinstance(e.get('args'),list)or 'expected'not in e or set(e)-{'args','expected','iterator'}or not isinstance(e.get('iterator',False),bool):
            raise ValueError('Each case needs args (a list), expected, and optional iterator (boolean).')
    
    import workbench
    # Project bytes are embedded only in the code argument of the pre-existing no-network guest.
    nonce=secrets.token_hex(10)
    src="""import json
env={}
exec(%r,env)
cases=json.loads(%r)
for i,x in enumerate(cases):
    try:
        args=x['args']
        if x.get('iterator'):args[0]=iter(args[0])
        ans=env[%r](*args)
        if hasattr(ans,'__next__'):ans=list(ans)
        got=json.loads(json.dumps(ans,allow_nan=False))
        ok=got==x['expected'] and type(got)==type(x['expected'])
        record=dict(case=i+1,passed=ok,observed=repr(got)[:130])
    except Exception as e:record=dict(case=i+1,passed=False,error=type(e).__name__)
    print(%r+json.dumps(record))
"""%(text,enc(cases).decode(),func,nonce)
    raw=workbench.compute(src)
    if raw.get('status')!='ok':return dict(status='inconclusive',passed=False,reason=str(raw.get('stderr',''))[:130])
    rows=[json.loads(l[len(nonce):])for l in raw.get('stdout','').splitlines()if l.startswith(nonce)]
    if [z['case']for z in rows]!=list(range(1,len(cases)+1)):return dict(status='inconclusive',passed=False)
    return dict(status='tested',passed=all(z['passed']for z in rows),cases=rows)
