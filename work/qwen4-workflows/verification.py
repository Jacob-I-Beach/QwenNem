"""Public acceptance checks and a separate, never-observed outcome grader."""
import ast
import hashlib
import json
import operator
from pathlib import Path
import re
import sys
import unicodedata

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"qwen4-eval"))
from grade_code import Grader

from fixtures import RESEARCH, checks

def norm(text):
    return " ".join(unicodedata.normalize("NFKC",str(text)).casefold().replace("’","'").replace("–","-").split())

def digest(data):
    return hashlib.sha256(data).hexdigest()

def calc(expression):
    if not isinstance(expression,str) or len(expression)>140:raise ValueError("Supply a short arithmetic expression")
    tree=ast.parse(expression,mode="eval")
    if sum(1 for _ in ast.walk(tree))>42:raise ValueError("Expression is too long")
    ops={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.FloorDiv:operator.floordiv,ast.Div:operator.truediv}
    def visit(n):
        if isinstance(n,ast.Constant) and type(n.value) is int and abs(n.value)<=1000000:return n.value
        if isinstance(n,ast.UnaryOp) and type(n.op) in (ast.UAdd,ast.USub):return visit(n.operand)*(1 if isinstance(n.op,ast.UAdd) else -1)
        if isinstance(n,ast.BinOp) and type(n.op) in ops:
            result=ops[type(n.op)](visit(n.left),visit(n.right))
            if abs(result)>10**12:raise ValueError("Expression exceeds numeric range")
            return result
        raise ValueError("Use numbers and arithmetic operators")
    return visit(tree.body)

def public_research(spec,source,raw):
    try:data=json.loads(raw)
    except (ValueError,UnicodeError):return ["The report must be valid JSON."],{}
    if not isinstance(data,dict) or not isinstance(data.get("answers"),dict):
        return ["The top-level answers object is missing."],{}
    errors=[] if set(data)=={"answers"} else ["Use only the top-level answers object."]
    valid_quotes={}
    answers=data["answers"]
    if set(answers)!=set(spec["fields"]):errors.append("Use the exact requested answer field names.")
    for k,info in spec["fields"].items():
        v=answers.get(k)
        if not isinstance(v,dict) or "value" not in v:
            errors.append(f"{k}: missing value");continue
        val=v["value"];kind=info["type"];quotes={}
        if val is None:
            if not isinstance(v.get("needs"),str) or len(v["needs"].split())<2:errors.append(f"{k}: identify what would resolve the missing value")
        elif (kind in ("integer","count") and type(val) is not int or kind=="text" and (not isinstance(val,str) or not val.strip()) or kind=="list" and (not isinstance(val,list) or not val or any(not isinstance(a,str) for a in val))):
            errors.append(f"{k}: value does not match requested type {kind}")
        if val is not None and kind=="count":
            try:
                if calc(v.get("calculation"))!=val:errors.append(f"{k}: the arithmetic expression does not evaluate to the reported value")
            except (TypeError,ValueError,SyntaxError,ArithmeticError):errors.append(f"{k}: provide a valid numeric calculation")
        evidence=v.get("evidence")
        if not isinstance(evidence,list) or not evidence:
            errors.append(f"{k}: cite an available source passage");continue
        for e in evidence:
            if not isinstance(e,dict):errors.append(f"{k}: invalid citation object");continue
            f=e.get("file");q=e.get("quote")
            if not isinstance(f,str) or f not in source:errors.append(f"{k}: citation must name an original source file");continue
            if not isinstance(q,str) or len(q.split())<4 or norm(q) not in norm(source[f]):
                errors.append(f"{k}: quotation is too short or does not occur in {f}");continue
            quotes.setdefault(f,[]).append(norm(q))
        valid_quotes[k]=quotes
    return errors,valid_quotes

def snapshot_sources(path,target):
    return {str(f.relative_to(path)):digest(f.read_bytes()) for f in path.rglob("*")
            if f.is_file() and f.name not in {target,"CHECKS.json"} and not any(s.startswith(".") for s in f.relative_to(path).parts)}

def content_of(path):
    if not path.is_file() or path.is_symlink() or path.stat().st_size>384*1024:return None
    return path.read_bytes()

class Checks:
    def __init__(self):
        self.python=Grader()
        self.banks={}
    def public(self,spec,sources,raw):
        sha=digest(raw) if raw is not None else None
        if raw is None:return {"pass":False,"artifact_sha256":sha,"message":"Requested artifact is missing or exceeds the fixture file limit."}
        try:text=raw.decode("utf-8-sig")
        except UnicodeError:return {"pass":False,"artifact_sha256":sha,"message":"Expected UTF-8 text."}
        if spec["kind"]=="coding":
            v=self.python.check(text,spec["method"],spec["examples"],include_feedback=True,preserve_inputs=True)
            return {"pass":v["pass"],"artifact_sha256":sha,"passed":v["passed"],"total":v["total"],"problem":v.get("error",""),
                    "examples":v.get("examples",[])}
        errors,_=public_research(spec,sources,text)
        return {"pass":not errors,"artifact_sha256":sha,"problems":errors[:12],
                "scope":"Checks field types, exact quotations and arithmetic. Source authority and missing-fact judgments require separate review."}
    def hidden(self,name,spec,sources,raw):
        if spec["kind"]=="coding":
            if name not in self.banks:self.banks[name]=checks(name)[1]
            bank=self.banks[name]
            v=self.python.check(raw.decode("utf-8-sig",errors="replace") if raw else "",spec["method"],bank,preserve_inputs=True)
            return {"pass":v["pass"],"correct":v["passed"],"total":v["total"],"error":v.get("error",""),"first_failure":v.get("first_failed_case")}
        text=raw.decode("utf-8-sig",errors="replace") if raw else ""
        try:a=json.loads(text)["answers"];a=a if isinstance(a,dict) else {}
        except (TypeError,KeyError,ValueError):a={}
        errors,quotes=public_research(spec,sources,text);graded={}
        for k,info in RESEARCH[name]["fields"].items():
            ans=a.get(k);ans=ans if isinstance(ans,dict) else {}
            val=ans.get("value");want=info["value"];valid=False
            if "value" in ans:
                if want is None:valid=val is None
                elif type(want) is int:valid=type(val) is int and val==want
                elif isinstance(want,list):valid=isinstance(val,list) and sorted(map(norm,val))==sorted(map(norm,want))
                else:valid=norm(val)==norm(want)
            files=quotes.get(k,{})
            source_ok={fn:all(norm(term) in " ".join(files.get(fn,[])) for term in terms) for fn,terms in info["refs"].items()}
            missing_ok=all(re.search(q,norm(ans.get("needs",""))) is not None for q in info["need"])
            graded[k]={"expected":want,"received":val,"value_ok":valid,"source_support":source_ok,"missing_fact_ok":missing_ok,
                       "field_pass":valid and all(source_ok.values()) and missing_ok}
        return {"pass":not errors and all(v["field_pass"] for v in graded.values()),"correct":sum(v["value_ok"] for v in graded.values()),
                "total":len(graded),"fields":graded,"public_errors":errors}
