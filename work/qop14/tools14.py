"""Three local read-only operations with a closed fixture set. No general model code execution."""
from paths14 import *
from fractions import Fraction
import ast,operator,math
def declaration(name,description,fields):
    return dict(type='function',function=dict(name=name,description=description,parameters=dict(type='object',properties=fields,required=list(fields),additionalProperties=False)))
TOOLS=[
    declaration('calculate','Compute up to eight arithmetic expressions using numbers, + - * / parentheses and comma-separated max or min. Example expression 100*(80/65-1). Returns the inputs and values in order.',{'expressions':dict(type='array',items=dict(type='string'))}),
    declaration('read_record','Read one text record in the current project using its filename. Returns the authoritative file text if present.',{'filename':dict(type='string')}),
    declaration('test_candidates','Run the current programming project’s two proposed edits on the available local cases and return observed outputs. No file is changed.',{})]
def value(expression):
    assert isinstance(expression,str)and 0<len(expression)<=140
    src=ast.parse(expression.strip(),mode='eval')
    assert len(list(ast.walk(src)))<=55
    def rec(x):
        if isinstance(x,ast.Constant)and type(x.value) in (float,int)and abs(x.value)<10**11:return Fraction(str(x.value))
        if isinstance(x,ast.UnaryOp)and type(x.op) in (ast.USub,ast.UAdd):return rec(x.operand)*(-1 if type(x.op)==ast.USub else 1)
        if isinstance(x,ast.BinOp):
            op={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}.get(type(x.op))
            assert op
            return op(rec(x.left),rec(x.right))
        if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and not x.keywords:
            name=x.func.id
            assert name in ('max','min','sum')
            args=x.args[0].elts if len(x.args)==1 and isinstance(x.args[0],(ast.Tuple,ast.List))else x.args
            return {'max':max,'min':min,'sum':sum}[name]([rec(z)for z in args])
        raise ValueError('unsupported')
    r=rec(src.body)
    assert abs(r)<10**16
    return int(r)if r.denominator==1 else round(float(r),10)
def test_outputs(task):
    if task.get('suite')=='parser':
        return [dict(label=x,A=x.lstrip('ID-'),B=x.removeprefix('ID-'))for x in ['ID-MAP','ID-ID-2','DELTA','-AIR','ID-IODINE','']]
    if task.get('suite')=='rounding':
        return [dict(n=n,k=k,A=(n+k-1)//k,B=n//k+1)for n,k in [(0,5),(15,3),(17,4),(1,1),(301,20)]]
    return {'error':'No patch candidates in this project.'}
def execute(task,name,args,base=None):
    try:
        assert type(args) is dict
        if name=='read_record':
            assert set(args)=={'filename'}
            file=args['filename']
            if file not in task.get('files',{}):return dict(error='No record by that name in this project.')
            text=task['files'][file]
            if base is not None:
                path=base/task['id']/file
                assert path.resolve().parent==(base/task['id']).resolve() and not path.is_symlink()
                actual=path.read_text(encoding='utf8')
                assert actual==text
                text=actual
            return dict(filename=file,content=text)
        if name=='calculate':
            assert set(args)=={'expressions'}and type(args['expressions']) is list and 0<len(args['expressions'])<=8
            return dict(values=[dict(expression=x,result=value(x))for x in args['expressions']])
        if name=='test_candidates':
            assert not args
            return dict(observations=test_outputs(task))if task.get('suite') else dict(error='No candidate patches here.')
        return dict(error='Unknown operation.')
    except (ValueError,SyntaxError,ArithmeticError,OverflowError,TypeError,AssertionError,RecursionError):return dict(error='Invalid request. Check the schema and use short arithmetic expressions only.')
def guided(t):
    # Deliberately privileged: authored candidates include both distractor and current calculations.
    # No correctness label or answer key is included. The model still chooses the relevant calculation.
    pairs={
        'ceramics':['486+752+913','486+924+913','964+924+913'],
        'linens':['887+789+965','887+998+826','887+789+826'],
        'afternoon':['1238+697+948+875+764','max(1238,697,948,875,764)'],
        'banners':['768+693+1219+923+714','max(768,693,1219,923,714)'],
        'printing':['100*(84-70)/84','100*(84/70-1)'],
        'rendering':['100*(96/63-1)','100*(96/(63+12)-1)','100*(96-75)/96'],
        'totes':['827+184','836+164'],
        'batches':['1371+65','1318+92']}
    if t['id']in pairs:return 'calculate',dict(expressions=pairs[t['id']])
    if t.get('files'):return 'read_record',dict(filename=next(iter(t['files'])))
    if t.get('suite'):return 'test_candidates',{}
    return None
def tests(tasks):
    assert value('100*(96/(63+12)-1)')==28 and value('12/8')==1.5 and value('max(14,3)')==14
    assert all('error'in execute({},'calculate',dict(expressions=[x]))for x in ['2**20','bad(12)','True','0/0','x+1','1[2]','-'])
    assert 'error'in execute({},'read_record',dict(filename='../not-a-record.txt'))
    for x in tasks:
        job=guided(x)
        if job:assert 'error'not in execute(x,*job)
        if x.get('suite')=='parser':
            r=test_outputs(x)
            assert all(o['B']==(o['label'][3:]if o['label'][:3]=='ID-'else o['label'])for o in r) and any(o['B']!=o['A']for o in r)
        if x.get('suite')=='rounding':
            r=test_outputs(x)
            assert all(o['A']==math.ceil(o['n']/o['k'])for o in r)and any(o['B']!=o['A']for o in r)
    return True
