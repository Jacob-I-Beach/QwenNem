"""Local arithmetic, read-only SQL over supplied CSVs, and scoped project files."""
import ast
import csv
from decimal import Decimal, InvalidOperation
import io
import json
import math
import operator
from pathlib import Path,PurePosixPath
import re
import sqlite3
from route_policy import sql_name

STR={"type":"string"}
def tool(name,description,parameters):
    return {"type":"function","function":{"name":name,"description":description,"parameters":{"type":"object","properties":{key:STR for key in parameters},"required":list(parameters),"additionalProperties":False}}}
TOOLS=[
    tool("read_file","Read a project file by its relative path.",["path"]),
    tool("find_lines","Find a literal phrase across project sources, returning matching lines.",["phrase"]),
    tool("calculate","Evaluate ordinary arithmetic. Supports +, -, *, /, //, %, **, min, max, abs, round, ceil and floor.",["expression"]),
    tool("query_tables","Run one read-only SQLite SELECT over the CSV tables described in the manifest.",["sql"]),
    tool("save_file","Save complete UTF-8 contents to the named relative project file.",["path","content"]),
    tool("ask_user","Ask a focused question when a necessary user choice cannot be found in the sources.",["question"])
]
BIN={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod,ast.Pow:operator.pow}
CALC={"min":min,"max":max,"abs":abs,"round":round,"ceil":math.ceil,"floor":math.floor}

def calculate(expr):
    if not isinstance(expr,str) or len(expr)>450:raise ValueError("Use one short arithmetic expression")
    tree=ast.parse(expr,mode="eval")
    if len(list(ast.walk(tree)))>100:raise ValueError("Expression too large")
    def visit(node):
        if isinstance(node,ast.Constant) and type(node.value) in (int,float):
            y=node.value
        elif isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
            x=visit(node.operand);y=x if isinstance(node.op,ast.UAdd) else -x
        elif isinstance(node,ast.BinOp) and type(node.op) in BIN:
            a,b=visit(node.left),visit(node.right)
            if isinstance(node.op,ast.Pow) and abs(b)>16:raise ValueError("Exponent outside bounds")
            y=BIN[type(node.op)](a,b)
        elif isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in CALC and not node.keywords and len(node.args)<=12:
            args=[visit(v) for v in node.args]
            if node.func.id=="round" and len(args)==2 and abs(args[1])>12:raise ValueError("Precision outside bounds")
            y=CALC[node.func.id](*args)
        else:raise ValueError("Unsupported arithmetic expression")
        if type(y) not in (int,float) or not math.isfinite(y) or abs(y)>1e18:raise ValueError("Result outside numeric range")
        return y
    return visit(tree.body)

def sql_ident(value):
    return '"'+value.replace('"','""')+'"'

def query_tables(sql,files):
    if not isinstance(sql,str) or len(sql)>1600 or not re.match(r"^\s*(SELECT|WITH)\b",sql,re.I):
        raise ValueError("Use one SELECT query")
    con=sqlite3.connect(":memory:")
    try:
        for file,body in files.items():
            if not file.lower().endswith(".csv"):continue
            rows=list(csv.reader(io.StringIO(body)))
            if not rows:continue
            names,*data=rows
            if not names or len(set(c.casefold() for c in names))!=len(names) or any(len(row)!=len(names) for row in data):raise ValueError("Invalid CSV table")
            table=sql_ident(sql_name(file));types=[]
            for i,name in enumerate(names):
                nonempty=[row[i] for row in data if row[i]!=""]
                numeric=bool(nonempty) and all(re.fullmatch(r"-?(?:0|[1-9]\d*)(?:\.\d+)?",v) for v in nonempty)
                types.append(sql_ident(name)+(" NUMERIC" if numeric else " TEXT"))
            con.execute("CREATE TABLE "+table+" ("+",".join(types)+")")
            con.executemany("INSERT INTO "+table+" VALUES ("+",".join("?" for _ in names)+")",[[v if v!="" else None for v in row] for row in data])
        con.execute("PRAGMA query_only=ON")
        permitted={"abs","avg","ceil","ceiling","coalesce","count","date","datetime","floor","ifnull","instr","julianday","length","like","lower","ltrim","max","min","nullif","replace","round","rtrim","strftime","substr","substring","sum","total","trim","upper","row_number","rank","dense_rank","lead","lag","printf"}
        def authorize(action,a,b,db,caller):
            if action in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ):return sqlite3.SQLITE_OK
            if action==sqlite3.SQLITE_FUNCTION and (b or "").lower() in permitted:return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY
        con.set_authorizer(authorize)
        ticks=[0]
        def step():
            ticks[0]+=1;return int(ticks[0]>200)
        con.set_progress_handler(step,1000)
        con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,100000)
        cur=con.execute(sql);result=cur.fetchmany(31)
        return {"columns":[c[0] for c in cur.description],"rows":result[:30],"truncated":len(result)>30}
    finally:con.close()

def safe_path(root,name):
    if not isinstance(name,str) or len(name)>150:raise ValueError("Invalid relative filename")
    parts=PurePosixPath(name.replace("\\","/")).parts
    if not parts or any(not re.fullmatch(r"[A-Za-z0-9_ -][A-Za-z0-9_. -]*",p) or p.endswith((" ",".")) or p.split(".")[0].upper() in {"NUL","CON","PRN","AUX",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))} for p in parts):raise ValueError("Invalid relative filename")
    path=root.joinpath(*parts)
    if not path.resolve().is_relative_to(root.resolve()):raise ValueError("Invalid relative filename")
    return path

def dispatch(name,args,current,root,ask):
    if not isinstance(args,dict):raise ValueError("Tool arguments must form an object")
    if name=="read_file":
        path=args["path"];safe_path(root,path)
        if path not in current:raise ValueError("Unknown project file")
        text=current[path];return {"file":path,"text":text[:16000],"truncated":len(text)>16000}
    if name=="find_lines":
        p=args["phrase"]
        if not isinstance(p,str) or not p.strip():raise ValueError("A literal search phrase is required")
        hits=[{"file":n,"line":i,"text":l[:500]} for n,s in current.items() for i,l in enumerate(s.splitlines(),1) if p.casefold() in l.casefold()]
        return {"matches":hits[:20],"count":len(hits)}
    if name=="calculate":return {"value":calculate(args["expression"])}
    if name=="query_tables":return query_tables(args["sql"],current)
    if name=="save_file":
        path=args["path"];body=args["content"]
        if not isinstance(body,str) or len(body.encode())>20000:raise ValueError("Expected bounded UTF-8 contents")
        if path not in current and len(current)>=40:raise ValueError("Project file limit")
        dst=safe_path(root,path);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(body.encode());current[path]=body
        return {"saved":path,"bytes":len(body.encode())}
    if name=="ask_user":return {"user_reply":ask(args["question"])}
    raise ValueError("Unknown tool")
