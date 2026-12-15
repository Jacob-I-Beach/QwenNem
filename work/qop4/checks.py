"""Limited public checks. No answer keys, hidden tests or use of user files. No evaluation of arbitrary Python."""
from tasks import *
import ast,itertools,operator,re,math,io,csv,sys,configparser,os
sys.path.insert(0,str(HERE.parent/'sv3'))
import guard,gate,checker
def clean(text):
    t=text.strip()
    mark=chr(96)
    if t.startswith(mark*3) and t.endswith(mark*3) and t.count(mark*3)==2:
        t=re.sub('^(?:python|text|txt|py|plaintext)\\s*\\n','',t[3:-3].strip(),flags=re.I).strip()
    if t.startswith(mark) and t.endswith(mark) and t.count(mark)==2:t=t[1:-1].strip()
    if t.startswith('**') and t.endswith('**') and t.count('**')==2:t=t[2:-2].strip()
    return t
def fields(text):
    text=clean(text)
    if '\n' in text or '\r' in text:raise ValueError('multi-line answer')
    return [v.strip() for v in text.split('|')]
def integral(s):
    if not re.fullmatch(r'-?(?:[0-9]{1,12}|[0-9]{1,3}(?:,[0-9]{3}){1,3})',s):raise ValueError('integer')
    return int(s.replace(',',''))
def rows(t):
    return list(csv.DictReader(io.StringIO(next(iter(t['files'].values())))))
def expr(text):
    tree=ast.parse(clean(text),mode='eval').body
    ops={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Mod:operator.mod,ast.FloorDiv:operator.floordiv,
        ast.Lt:operator.lt,ast.Gt:operator.gt,ast.LtE:operator.le,ast.GtE:operator.ge,ast.Eq:operator.eq,ast.NotEq:operator.ne}
    names={'max':max,'min':min,'abs':abs}
    if sum(1 for _ in ast.walk(tree))>120:raise ValueError('expression size')
    def parse(a):
        if isinstance(a,ast.Constant) and type(a.value)==int and abs(a.value)<1000000:return lambda env:a.value
        if isinstance(a,ast.Name) and a.id in ('x','y','n'):return lambda env:env[a.id]
        if isinstance(a,ast.BinOp) and type(a.op) in ops:
            x,y=parse(a.left),parse(a.right)
            return lambda env:ops[type(a.op)](x(env),y(env))
        if isinstance(a,ast.UnaryOp) and type(a.op) in (ast.UAdd,ast.USub):
            x=parse(a.operand)
            return lambda env:(-1 if isinstance(a.op,ast.USub) else 1)*x(env)
        if isinstance(a,ast.Compare) and all(type(o) in ops for o in a.ops):
            seq=[parse(z)for z in [a.left]+a.comparators]
            return lambda env:all(ops[type(o)](seq[i](env),seq[i+1](env)) for i,o in enumerate(a.ops))
        if isinstance(a,ast.IfExp):
            test,yes,no=map(parse,[a.test,a.body,a.orelse])
            return lambda env:yes(env) if test(env) else no(env)
        if isinstance(a,ast.Call) and isinstance(a.func,ast.Name) and a.func.id in names and not a.keywords:
            vals=[parse(v)for v in a.args]
            return lambda env:names[a.func.id](*(v(env)for v in vals))
        raise ValueError('outside expression grammar')
    return parse(tree)
def check_expr(k,text):
    f=expr(text)
    if k=='port':
        for n in [0,7,8,24,34,35,87]:
            bill=13*len(range(7,n,9))
            x=f({'n':n})
            if type(x)!=int or x!=bill-5*(bill>=52):return 'Shipping tariff test failed for n='+str(n)+'.'
    else:
        for x,y in [(0,0),(50,49),(3598,4),(0,1800),(2000,200),(45,3100)]:
            v=f({'x':x,'y':y})
            if type(v)!=int or not -1800<v<=1800 or (x+v-y)%3600:return f'Dial check failed for x={x}, y={y}.'
def proposed_files(t,text):
    path,a,b=fields(text)
    if t['check']=='config':
        if path not in ('field.ini','staging.ini') or a not in ('plaza','hall') or not 1<=integral(b)<=400:raise ValueError('scope')
        original=t['files'][path]
        changed,n=re.subn(r'(\['+a+r'\]\nzoom=)[0-9]+',lambda m:m[1]+str(integral(b)),original)
        if n!=1:raise ValueError('target')
    else:
        if path not in ('totals.txt','totals.old.txt'): raise ValueError('scope')
        changed=f'cents={integral(a)}\ncount={integral(b)}\n'
    return path,changed
def effect(t,text,d):
    # The operation can only target enumerated fixture files, never a model-provided path outside them.
    planned=None
    try:planned=proposed_files(t,text)
    except (ValueError,KeyError,TypeError):pass
    d.mkdir(parents=True,exist_ok=False)
    def hashes():
        return {p.name:sha(p)for p in d.iterdir() if p.is_file()}
    for name,v in t['files'].items():(d/name).write_bytes(v.encode())
    before=hashes()
    if planned:
        name,changed=planned
        p=d/name
        assert name in t['files'] and p.parent.resolve()==d.resolve() and not p.is_symlink()
        tmp=d/'fixture.tmp';tmp.write_bytes(changed.encode());tmp.replace(p)
    after=hashes()
    return dict(before=before,after=after,applied=bool(planned),changed=sorted(p for p in after if after[p]!=before[p]))
def failure(t,text):
    k=t['check']
    if k in ('dial','port'):return check_expr(k,text)
    if k=='ticket':
        src=gate.table(t['files']['ticket.csv'])
        if not re.fullmatch(r'Max [0-9]+ *\| *(?:yes|no)',clean(text),re.I):return 'Supply only the requested count and yes/no verdict.'
        rec=checker.check([src],clean(text))
        if rec['status']!='consistent':return rec.get('violations',['Invalid count.'])[0]
        if gate.validate(src,clean(text))['status']!='supported':return 'The count lacks a complete proof.'
        return
    if k=='config':
        p,body=proposed_files(t,text)
        path,sec=t['files']['deploy.txt'].splitlines()[0].split('=')[1].split('#')
        if p!=path:return 'The selected file is not published.'
        ini=configparser.ConfigParser();ini.read_string(body)
        if ini[sec]['zoom']!='125':return 'The published zoom still differs from the requested value.'
        return
    if k=='sheet':
        p,body=proposed_files(t,text)
        if p!='totals.txt':return 'This would alter the backup or a source file.'
        group={}
        for r in rows(t):
            if r['event'] not in group or int(group[r['event']]['rev'])<int(r['rev']):group[r['event']]=r
        sales=[int(a['cents'])for a in group.values()if a['state']=='complete']
        if 'count='+str(len(sales))+'\n' not in body:return 'The count fails reconciliation after revision selection and duplicate removal.'
        if 'cents='+str(sum(sales))+'\n' not in body:return 'The signed amounts fail reconciliation after revision selection.'
        return
    f=fields(text)
    if k=='studio':
        ids,total=f
        directory={r['id']:[int(r[z])for z in ('start','end','fee')] for r in rows(t)}
        ids=[i.strip()for i in ids.split(',')]
        if len(set(ids))!=len(ids) or len(ids)>3:return 'A set is repeated or the booking count is too high.'
        if any(directory[i][1]+12>directory[j][0]for i,j in zip(ids,ids[1:])):return 'Two selected bookings lack a full changeover.'
        if sum(directory[i][2] for i in ids)!=integral(total):return 'Fees do not sum to the displayed total.'
        # Feasible is weaker than optimal. No exhaustive search in this public test.
    elif k=='raster':
        w,h,l,u=map(integral,f)
        if min(w,h)<=0 or min(l,u)<0 or 2*l+w!=4032 or 2*u+h!=3024:return 'The crop is outside the frame or is not centered.'
        if w%32 or h%32 or w*9!=16*h:return 'At least one dimension fails the required grid or aspect ratio.'
        if w+512<=4032 and h+288<=3024:return 'A larger valid rectangle fits.'
    elif k=='audio':
        n,b=map(integral,f)
        step=48000*2*(24//8)
        if not (0<=b<step):return 'The remainder is negative or still contains a whole second.'
        if n*step+b+512!=48*(2**20):return 'Audio, header and free bytes fail to balance to the device size.'
    elif k=='survey':
        n=integral(f[0]);a,b=map(integral,f[1].split('/'))
        if len(f)!=2:raise ValueError()
        if 258+205-n+91!=480:return 'The total does not reconcile after subtracting the overlap.'
        if b<=0 or math.gcd(a,b)!=1 or a*(480-91)!=n*b:return 'The fraction is not reduced or uses the wrong population.'
    elif k=='timelog':
        one,two=map(integral,f)
        if min(one,two)<0 or one+2*two!=sum(b-a for a,b in [(2,11),(15,21),(23,36),(5,8),(10,19),(20,29)]):return 'One-light minutes plus twice the overlap do not equal the sum of all interval lengths.'
    else:raise AssertionError(k)

def verify(t,ans,finish):
    if not t['check']:return {'status':'unknown','witness':'No automatic check covers this request.'}
    try:err=failure(t,ans) if finish=='stop' else 'The previous reply ended at its output limit.'
    except (ArithmeticError,ValueError,SyntaxError,RecursionError,KeyError,TypeError,IndexError,configparser.Error):err='The reply could not be checked using the requested format or operation.'
    if err:return {'status':'reject','witness':err}
    return {'status':'pass','witness':'No issue was detected by the available tests. They may be incomplete.'}
def rescue(t,ans):
    # Reuse the actual previously tested deterministic guard only for supported, fully specified rows.
    if t['check']!='ticket':return None
    return guard.reconcile(gate.table(t['files']['ticket.csv']),clean(ans))
