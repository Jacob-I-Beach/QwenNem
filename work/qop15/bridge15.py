"""Tool compatibility candidates. Independent of model family. No direct shell or evaluated Python source."""
import ast,operator,math,re
from fractions import Fraction
import ground15
def folder_args(args):
    # Only change a relative folder's final directory marker. Keep absolute, empty,
    # parent, doubled and drive-qualified forms out of the accepted set.
    if type(args)!=dict:return args
    value=args.get('folder')
    if not isinstance(value,str)or len(value)>230:return args
    q=value.replace('\\','/')
    if q.startswith('/')or '//'in q or ':'in q or not q.endswith('/'):return args
    if q=='./':return dict(args,folder='.')
    trimmed=q[:-1]
    if not trimmed or any(not part or part.startswith('.')or part.endswith((' ','.'))for part in trimmed.split('/')):return args
    return dict(args,folder=trimmed)
def classify(args):
    if type(args)!=dict or set(args)!={'expressions'}:return ()
    texts=args['expressions']
    if not isinstance(texts,list)or not 1<=len(texts)<=8 or any(type(x)!=str or len(x)>140 for x in texts):return ()
    return tuple(o for o in ['//','%'] if any(o in s for s in texts))
def compute(text):
    if not isinstance(text,str)or not 0<len(text)<=140:raise ValueError
    tree=ast.parse(text.strip(),mode='eval')
    if len(list(ast.walk(tree)))>55:raise ValueError
    def rec(x):
        if isinstance(x,ast.Constant)and type(x.value) in (float,int)and abs(x.value)<10**11:return Fraction(str(x.value))
        if isinstance(x,ast.UnaryOp)and type(x.op)in (ast.USub,ast.UAdd):return rec(x.operand)*(-1 if type(x.op)==ast.USub else 1)
        if isinstance(x,ast.BinOp):
            op={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Mod:operator.mod,ast.FloorDiv:operator.floordiv}.get(type(x.op))
            if op is None:raise ValueError
            a,b=rec(x.left),rec(x.right)
            if isinstance(x.op,(ast.Mod,ast.FloorDiv)) and (a.denominator!=1 or b.denominator!=1):raise ValueError
            return Fraction(op(a,b))
        if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and not x.keywords and x.func.id in ('max','min','sum'):
            args=x.args[0].elts if len(x.args)==1 and isinstance(x.args[0],(ast.Tuple,ast.List))else x.args
            if not args:raise ValueError
            return {'max':max,'min':min,'sum':sum}[x.func.id]([rec(z)for z in args])
        raise ValueError
    result=rec(tree.body)
    if abs(result)>=10**16:raise ValueError
    return int(result)if result.denominator==1 else round(float(result),10)
def adapt(mode,base,tool,args,result):
    if 'error'not in result:return result
    if mode=='path' and tool=='list_records':
        changed=folder_args(args)
        return ground15.resolve(base,tool,changed)if changed!=args else result
    if tool!='calculate':return result
    ops=classify(args)
    if not ops:return result
    if mode=='reason':
        return dict(error='This calculator cannot parse these operators.',unsupported=ops,
            recovery='Changing whitespace will not help. Try an equivalent expression using + - * / and apply integer rounding if needed, or use an available candidate test for a programming task.')
    if mode in ('support','declared'):
        try:return dict(values=[dict(expression=x,result=compute(x))for x in args['expressions']])
        except ZeroDivisionError:return dict(error='Division by zero is undefined. Correct the denominator or report the limitation.')
        except (ValueError,TypeError,ArithmeticError,SyntaxError):return dict(error='Use bounded arithmetic with integers for // and %.')
    return result
def checks():
    tested=0
    for a in range(-29,30):
        for b in range(-9,10):
            if b:
                assert compute(f'{a}//{b}')==a//b and compute(f'{a}%{b}')==a%b
                tested+=2
    for s in ['True%1','2**1000','q.attr','x(1)','1%0','0.8//1','(-3.3)%1','3//0']:
        try:compute(s)
        except (ArithmeticError,ValueError):continue
        raise ValueError('Overwide contract')
    assert folder_args({'folder':'chairs/'})['folder']=='chairs'
    for value in ['/','','..','../','//','a//','./x/','C:/','/a/','../x/']:
        assert folder_args(dict(folder=value))['folder']==value
    return tested
