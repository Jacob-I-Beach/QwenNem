"""Public evidence checks from the frozen workflow experiment."""
import ast
import json
import operator
import unicodedata

def norm(text):
    return " ".join(unicodedata.normalize("NFKC",str(text)).casefold().replace("’","'").replace("–","-").split())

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
