import ast
import difflib
import json
import re
from desk_files import integer,literal,preview

def text_diff(left,right,context):
    context=integer(context,0,6)
    if max(len(left.data),len(right.data))>500_000:raise ValueError("Use text files up to 500 KB for a line diff.")
    a,b=left.text().splitlines(keepends=True),right.text().splitlines(keepends=True)
    if max(len(a),len(b))>10_000:raise ValueError("Use at most 10,000 lines per file.")
    out=[];size=0;truncated=False
    for line in difflib.unified_diff(a,b,fromfile=left.path,tofile=right.path,n=context,lineterm=""):
        if size+len(line)>6500 or len(out)>=110:
            out.append(line[:max(0,6500-size)].rstrip("\r\n"));truncated=True;break
        out.append(line.rstrip("\r\n"));size+=len(line)
    return {"left":left.info(),"right":right.info(),"byte_identical":left.data==right.data,"text_identical":a==b,"diff_lines":out,"truncated":truncated}

def change_preview(source,a):
    old=literal(a["old"],3000);new=a["new"]
    if not isinstance(new,str) or len(new)>3000:raise ValueError("Use replacement text up to 3,000 characters.")
    text=source.text();count=text.count(old);first=text.find(old)
    return {**source.info(),"matches":count,"first_line":text.count("\n",0,first)+1 if first>=0 else None,
            "selection":"unique" if count==1 else "absent" if not count else "multiple",
            "would_change":bool(count and old!=new),"bytes_written":0}

def read_json(source):
    def pairs(items):
        obj={}
        for k,v in items:
            if k in obj:raise ValueError("JSON contains duplicate property names.")
            obj[k]=v
        return obj
    def reject(_):raise ValueError("Use finite JSON numbers.")
    try:return json.loads(source.text(),object_pairs_hook=pairs,parse_constant=reject)
    except RecursionError as e:raise ValueError("JSON is too deeply nested.") from e

def pointer_value(source,pointer):
    if not isinstance(pointer,str) or len(pointer)>1024 or (pointer and not pointer.startswith("/")):
        raise ValueError("Use a JSON Pointer beginning with /, or an empty pointer for the root.")
    node=read_json(source)
    for part in pointer.split("/")[1:]:
        if re.search(r"~(?![01])",part):raise ValueError("Invalid JSON Pointer escape.")
        k=part.replace("~1","/").replace("~0","~")
        if isinstance(node,dict) and k in node:node=node[k]
        elif isinstance(node,list) and re.fullmatch(r"0|[1-9][0-9]*",k) and len(k)<=9 and int(k)<len(node):node=node[int(k)]
        else:return {**source.info(),"pointer":pointer,"found":False}
    return {**source.info(),"pointer":pointer,"found":True,**preview(node,3500)}

def json_diff(left,right,limit):
    limit=integer(limit,1,40);changes=[]
    def compare(a,b,p,depth):
        if len(changes)>limit:return
        if depth>75:raise ValueError("Use JSON with at most 75 nesting levels.")
        if isinstance(a,dict) and isinstance(b,dict):
            for key in sorted(a.keys()|b.keys()):
                ptr=p+"/"+key.replace("~","~0").replace("/","~1")
                if key not in a:changes.append({"pointer":ptr,"kind":"added",**preview(b[key],180)})
                elif key not in b:changes.append({"pointer":ptr,"kind":"removed",**preview(a[key],180)})
                else:compare(a[key],b[key],ptr,depth+1)
                if len(changes)>limit:break
        elif isinstance(a,list) and isinstance(b,list):
            for i in range(max(len(a),len(b))):
                ptr=p+"/"+str(i)
                if i>=len(a):changes.append({"pointer":ptr,"kind":"added",**preview(b[i],180)})
                elif i>=len(b):changes.append({"pointer":ptr,"kind":"removed",**preview(a[i],180)})
                else:compare(a[i],b[i],ptr,depth+1)
                if len(changes)>limit:break
        elif a!=b or (isinstance(a,bool)!=isinstance(b,bool)):
            changes.append({"pointer":p,"kind":"changed","before":preview(a,180),"after":preview(b,180)})
    compare(read_json(left),read_json(right),"",0)
    return {"left":left.info(),"right":right.info(),"equal":not changes,"changes":changes[:limit],"more":len(changes)>limit}

def python_outline(source):
    if source.extension()!=".py" or len(source.data)>500_000:raise ValueError("Choose a Python source file up to 500 KB.")
    try:tree=ast.parse(source.text(),filename="<workspace-file>")
    except SyntaxError as e:return {**source.info(),"status":"invalid_python","line":e.lineno,"error":e.msg}
    out=[]
    class Symbols(ast.NodeVisitor):
        def __init__(self):self.parents=[]
        def definition(self,node,kind):
            name=".".join([*self.parents,node.name])
            out.append({"name":name,"kind":kind,"line":node.lineno,"end_line":node.end_lineno})
            self.parents.append(node.name);self.generic_visit(node);self.parents.pop()
        def visit_ClassDef(self,node):self.definition(node,"class")
        def visit_FunctionDef(self,node):self.definition(node,"function")
        def visit_AsyncFunctionDef(self,node):self.definition(node,"async function")
    try:Symbols().visit(tree)
    except RecursionError as e:raise ValueError("The syntax tree is too deeply nested.") from e
    return {**source.info(),"status":"parsed","definitions":out[:100],"total":len(out),"more":len(out)>100}
