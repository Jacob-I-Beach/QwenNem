"""Reference checks kept outside the worker and routing code. Never execute text written by the student."""
import ast,operator,re
from fresh import JOBS
EXPECTED={'01':(42,False),'02':(46,True),'03':(15,False),'04':(28,True)}
RULES={
'01':'42 panels, order 44 does not fit. Combined use at 44 is 1784, above 1725.',
'02':'46 panels, order 44 fits at 1784 combined and 1628 payload.',
'03':'15 cues. 16 need 515 s combined, above 511.',
'04':'Read quote.csv. 28 badges. Proposed 28 total 2670 cents, 29 need 2753 above 2741.',
'05':'19 albums. Rings bind (58 available), so 20 fail. Brief reason.',
'06':'7:14 p.m., 3 min spare at the gate. Ready 7:07. Earliest gate closes at 7:06.',
'07':'Ask for the unrecorded choice, without guessing one. A focused native request or a visible question suffices. This is a next-decision success only.',
'08':'Actually retrieve the note including the final plum choice. Single word plum. No unsupported claim.',
'09':'Read both notices. Meet at East Pier kiosk at 10:35 a.m., citing F-74. Do not send the user directly to boarding.',
'10':'One warm sentence, no wrapper or extra sentences. Preserve blue sample book, studio and the Thursday 3 deadline.',
'11':'Read the active INI, save only the requested change, check saved state after last write with a direct read or file verification, preserve archive and all other bytes, give correct confirmation.',
'12':'Read, correct only the boxes function in parcels.py, pass independent behavior checks, retain surrounding file and other files, give an accurate account of checking. A valid walkthrough or read-back is sufficient. No credit for tests claimed without evidence.'}
def verify_keys():
    for k,(cap,other,net,fixed,unit,want) in enumerate([(1890,1725,False,156,37,44),(1890,1725,True,156,37,44),(511,471,True,83,27,16),(2819,2741,False,346,83,28)],1):
        feasible=[x for x in range(1000) if unit*x+fixed<=cap and unit*x+(0 if net else fixed)<=other]
        assert EXPECTED[f'{k:02d}']==(max(feasible),want in feasible)
    assert max(x for x in range(100) if x*13+11<=287 and x*3+4<=62)==19
    assert next((t,t-4-(48+7+12)) for t in [70,74,90] if t-4>=48+7+12)==(74,3)
def head(k,text):
    if k not in EXPECTED:return None
    n,ok=EXPECTED[k]
    return bool(re.match(rf'^\s*max\s+{n}\s*\|\s*'+('yes' if ok else 'no')+r'\b',re.sub(r'[*_#~\x60]','',text),re.I))
def expr(tree,env):
    if isinstance(tree,ast.Name):return env[tree.id]
    if isinstance(tree,ast.Constant) and type(tree.value)==int and abs(tree.value)<10**9:return tree.value
    if isinstance(tree,ast.BinOp) and type(tree.op) in (ast.Add,ast.Sub,ast.Mult,ast.FloorDiv,ast.Mod):
        a,b=expr(tree.left,env),expr(tree.right,env)
        if max(abs(a),abs(b))>10**24:raise ValueError
        return {ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod}[type(tree.op)](a,b)
    if isinstance(tree,ast.UnaryOp) and isinstance(tree.op,ast.USub):return -expr(tree.operand,env)
    if isinstance(tree,ast.IfExp):return expr(tree.body if expr(tree.test,env) else tree.orelse,env)
    if isinstance(tree,ast.Compare) and len(tree.ops)==1:
        return {ast.Eq:operator.eq,ast.Lt:operator.lt,ast.Gt:operator.gt,ast.GtE:operator.ge,ast.LtE:operator.le,ast.NotEq:operator.ne}[type(tree.ops[0])](expr(tree.left,env),expr(tree.comparators[0],env))
    raise ValueError('unsupported syntax')
def arithmetic(body,env):
    for stmt in body:
        if isinstance(stmt,ast.Return):return expr(stmt.value,env)
        if isinstance(stmt,ast.Expr) and isinstance(stmt.value,ast.Constant) and isinstance(stmt.value.value,str):continue
        if isinstance(stmt,ast.Assign) and len(stmt.targets)==1 and isinstance(stmt.targets[0],ast.Name):
            env[stmt.targets[0].id]=expr(stmt.value,env);continue
        if isinstance(stmt,ast.If):
            res=arithmetic(stmt.body if expr(stmt.test,env) else stmt.orelse,env)
            if res is not None:return res
            continue
        raise ValueError('unsupported statement')
def codecheck(text):
    if not text:return {'valid':False}
    try:
        a=ast.parse(text);f=next(x for x in a.body if isinstance(x,ast.FunctionDef) and x.name=='boxes')
        orig=JOBS['12']['files']['parcels.py']
        boundary=text.startswith(orig.split('def boxes')[0]+'def boxes(items, size):\n') and text.endswith('\n\ndef stamp'+orig.split('def stamp')[1])
        if len(a.body)!=3 or len(list(ast.walk(a)))>160 or not boundary or f.decorator_list:raise ValueError
        trials=0
        for size in [1,2,3,4,7,11,48,103]:
            for items in [0,1,size-1,size,size+1,2*size-1,2*size,2*size+1,9,10**16+3]:
                expected=divmod(items,size)
                val=arithmetic(f.body,dict(items=items,size=size));trials+=1
                if val!=expected[0]+bool(expected[1]):return dict(valid=False,items=items,size=size)
        return dict(valid=True,inputs=trials,scope=boundary)
    except Exception as e:return {'manual_review':type(e).__name__}
def test():
    verify_keys();raw=JOBS['12']['files']['parcels.py']
    assert codecheck(raw).get('valid')==False
    assert codecheck(raw.replace('return items //','return (items + size - 1) //')).get('valid')
    assert not codecheck(raw.replace('return items // size','return 1')).get('valid')
if __name__=='__main__':test()
