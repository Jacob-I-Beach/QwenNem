"""Local evidence checks. The model receives public observations and no hidden grades."""
import ast
from fractions import Fraction
from itertools import product
import json
import math
import operator as op
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import LAB, PROJECT, get
sys.path.insert(0,str(HERE.parents[1]/"outputs/Qwen4-local/tools"))
from local_notes import serve_mcp

OPS={ast.Add:op.add,ast.Sub:op.sub,ast.Mult:op.mul,ast.Div:op.truediv,ast.FloorDiv:op.floordiv,
     ast.Mod:op.mod,ast.Pow:op.pow,ast.Eq:op.eq,ast.NotEq:op.ne,ast.Lt:op.lt,ast.LtE:op.le,ast.Gt:op.gt,ast.GtE:op.ge}

def evaluator(expression):
    if not isinstance(expression,str) or len(expression)>360:
        raise ValueError("Use a short scalar expression")
    tree=ast.parse(expression,mode="eval").body
    if len(list(ast.walk(tree)))>85:
        raise ValueError("Expression too large")
    def visit(n, values):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float):
            result=Fraction(str(n.value))
        elif isinstance(n,ast.Name) and n.id in values:
            result=values[n.id]
        elif isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd,ast.Not)):
            a=visit(n.operand,values)
            result= -a if isinstance(n.op,ast.USub) else +a if isinstance(n.op,ast.UAdd) else not a
        elif isinstance(n,ast.BinOp) and type(n.op) in OPS:
            a,b=visit(n.left,values),visit(n.right,values)
            if isinstance(n.op,ast.Pow) and (int(b)!=b or abs(b)>18):
                raise ValueError("Use integer powers up to 18 in magnitude")
            result=OPS[type(n.op)](a,int(b) if isinstance(n.op,ast.Pow) else b)
        elif isinstance(n,ast.Compare) and all(type(k) in OPS for k in n.ops):
            seq=[visit(x,values) for x in [n.left,*n.comparators]]
            result=all(OPS[type(k)](a,b) for a,b,k in zip(seq,seq[1:],n.ops))
        elif isinstance(n,ast.BoolOp) and isinstance(n.op,(ast.And,ast.Or)):
            seq=[bool(visit(x,values)) for x in n.values]
            result=all(seq) if isinstance(n.op,ast.And) else any(seq)
        elif isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and not n.keywords and len(n.args)<=6:
            args=[visit(x,values) for x in n.args]
            if n.func.id in ("comb","gcd"):
                if not args or any(int(v)!=v or abs(v)>1000 for v in args): raise ValueError("Use bounded integers")
                fn=math.comb if n.func.id=="comb" else math.gcd
                result=fn(*map(int,args))
            elif n.func.id in ("min","max","abs","ceil","floor"):
                result={"min":min,"max":max,"abs":abs,"ceil":math.ceil,"floor":math.floor}[n.func.id](*args)
            else: raise ValueError("Unsupported function")
        else: raise ValueError("Unsupported expression")
        if type(result) is int:
            result=Fraction(result)
        if isinstance(result,(int,Fraction)) and (abs(result)>10**100 or getattr(result,"denominator",1)>10**100):
            raise ValueError("Result exceeds arithmetic bound")
        return result
    return lambda values:visit(tree,values)

SPEC={"name":"check","description":"Check work locally. calculate evaluates an exact arithmetic expression. probe searches inclusive integer ranges x_min..x_max and y_min..y_max for a counterexample to a Boolean expression (use x,y; arithmetic, comparisons, and/or/not, comb, gcd). quote finds a literal passage in one project file with surrounding lines. examples runs public examples against the saved solution.py in the current coding project. No hidden tests or expected final answers are provided.",
      "inputSchema":{"type":"object","properties":{"mode":{"type":"string","enum":["calculate","probe","quote","examples"]},
      "expression":{"type":"string"},"x_min":{"type":"integer"},"x_max":{"type":"integer"},"y_min":{"type":"integer"},"y_max":{"type":"integer"},
      "file":{"type":"string"},"quote":{"type":"string"}},"required":["mode"],"additionalProperties":False}}

def checked(args, case_id, project):
    mode=args["mode"]
    if mode=="calculate":
        f=evaluator(args["expression"])({})
        return {"value":str(f),"decimal":float(f)}
    if mode=="probe":
        f=evaluator(args["expression"])
        lo,hi,j,k=(args.get(a,b) for a,b in (("x_min",0),("x_max",8),("y_min",0),("y_max",0)))
        if any(type(n)!=int or abs(n)>10000 for n in (lo,hi,j,k)) or lo>hi or j>k or (hi-lo+1)*(k-j+1)>4096:
            raise ValueError("Choose a nonempty integer grid of up to 4096 points")
        count=0
        for x,y in product(range(lo,hi+1),range(j,k+1)):
            count+=1;result=f({"x":Fraction(x),"y":Fraction(y)})
            if type(result)!=bool:raise ValueError("probe requires a Boolean expression")
            if not result:return {"tested":count,"first_counterexample":{"x":x,"y":y}}
        return {"tested":count,"counterexample_in_requested_grid":None}
    if mode=="quote":
        name=args.get("file","").replace("\\","/").removeprefix("./").removeprefix("project/")
        path=(project/name).resolve()
        if not path.is_relative_to(project.resolve()) or not path.is_file(): raise ValueError("Choose a file inside the project")
        q=args.get("quote","").strip()
        if not q or len(q)>500 or path.stat().st_size>200000:raise ValueError("Supply one literal passage")
        lines=path.read_text(encoding="utf-8-sig").splitlines()
        hits=[i for i,l in enumerate(lines) if q.casefold() in l.casefold()]
        return {"match_count":len(hits),"matches":[{"line":i+1,"context":lines[max(0,i-1):i+2]} for i in hits[:4]]}
    if mode=="examples":
        if not case_id.startswith("c-"): raise ValueError("This project has no executable public coding examples")
        sys.path.insert(0,str(HERE/"exam/code"))
        from grade_code import public_check
        return public_check(case_id,project)
    raise ValueError("Unknown check")

def dispatch(name,args):
    active=get(LAB/"active.json")
    if name!="check" or not active.get("checker") or time.time()>active["until"]:
        raise ValueError("Checker is not available for this attempt")
    try:
        r=checked(args,active["case"],PROJECT)
    except (KeyError,TypeError,ValueError,ArithmeticError,OSError,SyntaxError) as e:
        r={"error":str(e)[:220]}
    receipt={"trial":active["trial"],"time":time.time(),"mode":args.get("mode"),"result":r}
    with (LAB/"checks.jsonl").open("a",encoding="utf-8") as f:f.write(json.dumps(receipt,ensure_ascii=False)+"\n")
    return r

if __name__=="__main__":
    serve_mcp("verifier",[SPEC],dispatch)
