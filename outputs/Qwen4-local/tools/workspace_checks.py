"""Run registered local checks. Use --project for a single receipt or stdio for MCP."""
import argparse
import hashlib
import http.client
import json
from pathlib import Path
import re
import sys

TOOLS_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(TOOLS_DIR))
from local_notes import schema,serve_mcp

APP=TOOLS_DIR.parent
ENGINE=APP/"runtime/checks"
sys.path.insert(0,str(ENGINE))
from evidence_checks import public_research

TOOL_SPECS=[
    schema("list_checks","List the registered local projects, target files and checks available in this workspace.",{},[]),
    schema("check_artifact","Check a registered project's current file. Python examples execute in a WASI guest. Research reports are checked for schema, quotation and arithmetic. Returns exact file hashes and observed failures. Use before reporting a change complete.",{"project":{"type":"string"}},["project"]),
    schema("review_claim","Request a separate, advisory local Qwen review of one field of a registered cited report. The reviewer sees the question, the proposed field and every registered source, including uncited sources. Returns its verdict and an independently checked quotation. Use for a conflict about version, entity, effective date or missing evidence.",
           {"project":{"type":"string"},"field":{"type":"string"},"question":{"type":"string"}},["project","field","question"]),
]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def ordinary_file(root,name,max_bytes):
    if not isinstance(name,(str,Path)):
        raise ValueError("Expected a file name")
    rel=Path(name)
    if rel.is_absolute() or rel.drive or not rel.parts or ".." in rel.parts or ":" in str(rel):
        raise ValueError("The target must be relative to the registered project")
    p=root/rel
    if not p.resolve().is_relative_to(root.resolve()):raise ValueError("Target leaves the project")
    current=p
    while current!=root:
        if current.is_symlink() or getattr(current.lstat(),"st_file_attributes",0)&0x400:raise ValueError("Expected an ordinary project path")
        current=current.parent
    if not p.is_file() or p.stat().st_nlink!=1 or p.stat().st_size>max_bytes:raise ValueError("Expected an ordinary file within the size limit")
    return p.read_bytes()

def second_read(question,candidate,documents):
    if not isinstance(question,str) or not question.strip() or len(question)>1600:
        raise ValueError("Provide a concise question for the source review")
    question_and_record=(question+"\n\nDocuments\n"+"\n".join(f"{name}\n{text}\n" for name,text in documents.items())
                         +"\nCandidate report\n"+json.dumps(candidate,ensure_ascii=False))
    system=("Review the candidate answer for correctness using the supplied question and documents. Return a JSON object with verdict (accept or return), "
            "source (a file name), quote (a verbatim passage of at least four words) and reason (one sentence). Accept only when the candidate value is supported, "
            "including null when the requested fact is genuinely undetermined.")
    payload={"model":"qwen4-local","messages":[{"role":"system","content":system},{"role":"user","content":question_and_record}],
             "temperature":0,"seed":20261208,"max_tokens":1000,"reasoning_effort":"high",
             "chat_template_kwargs":{"enable_thinking":True},"thinking_budget":450,"stream":False}
    connection=http.client.HTTPConnection("127.0.0.1",8097,timeout=75)
    try:
        connection.request("POST","/v1/chat/completions",body=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        response=connection.getresponse()
        data=response.read()
        if response.status!=200:raise ValueError(f"Local Qwen returned HTTP {response.status}: {data[:200]!r}")
        packet=json.loads(data)
    finally:
        connection.close()
    text=packet["choices"][0]["message"].get("content") or ""
    parsed={}
    for m in re.finditer(r"\{",text):
        try:
            item=json.JSONDecoder().raw_decode(text[m.start():])[0]
            if isinstance(item,dict) and item.get("verdict") in ("accept","return"):parsed=item
        except ValueError:continue
    file=parsed.get("source");quote=parsed.get("quote")
    from evidence_checks import norm
    real=isinstance(file,str) and file in documents and isinstance(quote,str) and len(quote.split())>=4 and norm(quote) in norm(documents[file])
    return {"model_verdict":parsed.get("verdict","unparsed"),"source":file,"quote":quote,"quote_occurs":real,
            "reason":parsed.get("reason"),"input_tokens":packet.get("usage",{}).get("prompt_tokens"),
            "scope":"Advisory judgment from the same local checkpoint in a separate request. Text matching confirms quotation occurrence."}

class WorkspaceChecks:
    def __init__(self,app=APP):
        self.catalog=app/"checks";self.workspace=app/"workspace";self.python=None
    def call(self,tool,args):
        for directory in (self.catalog,self.workspace):
            if not directory.is_dir() or directory.is_symlink() or getattr(directory.lstat(),"st_file_attributes",0)&0x400:
                raise ValueError("Expected ordinary local registry and workspace directories")
        if tool=="list_checks":
            items=[]
            for p in sorted(self.catalog.glob("*.json")):
                try:
                    spec=json.loads(ordinary_file(self.catalog,p.name,1024**2))
                    items.append({"project":p.stem,"kind":spec["kind"],"target":spec["target"]})
                except (OSError,ValueError,TypeError,KeyError) as err:
                    items.append({"project":p.stem,"error":str(err)})
            return {"projects":items}
        if tool not in ("check_artifact","review_claim"):raise ValueError("Unknown check tool")
        project=args["project"]
        if not isinstance(project,str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}",project):raise ValueError("Use a registered project name")
        manifest=ordinary_file(self.catalog,project+".json",1024**2)
        spec=json.loads(manifest)
        if not isinstance(spec,dict):
            raise ValueError("A registered manifest must be a JSON object")
        root=self.workspace/project
        if root.is_symlink() or getattr(root.lstat(),"st_file_attributes",0)&0x400 or not root.is_dir():raise ValueError("Expected an ordinary project directory")
        raw=ordinary_file(root,spec["target"],384*1024)
        receipt={"project":project,"target":spec["target"],"artifact_sha256":sha(raw),"contract_sha256":sha(manifest)}
        if spec["kind"]=="python":
            if tool=="review_claim":raise ValueError("Choose a registered cited-report project")
            entrypoint=spec["entrypoint"]
            if not isinstance(entrypoint,str):
                raise ValueError("Expected a function or method name")
            method=entrypoint.split(".")
            if not 1<=len(method)<=2 or any(not re.fullmatch(r"[A-Za-z_]\w*",v) or v.startswith("__") for v in method):
                raise ValueError("Use a function name or Class.method")
            cases=spec["examples"]
            if not isinstance(cases,list) or not 1<=len(cases)<=100 or any(not isinstance(c,dict) or not isinstance(c.get("args"),list) or "want" not in c for c in cases):
                raise ValueError("Supply 1–100 examples with args arrays and expected values")
            if self.python is None:
                from grade_code import Grader
                self.python=Grader()
            src=raw.decode("utf-8-sig")
            # Run candidate code only inside the guest. Separate compilation supports future imports.
            code=f"exec(compile({src!r}, '<registered candidate>', 'exec'), globals())\n"
            if len(method)==1:code+=f"_checked_callable = {method[0]}\nclass Solution:\n    run = staticmethod(_checked_callable)\n"
            else:code+=f"_CheckedClass = {method[0]}\nclass Solution:\n    def run(self,*args): return _CheckedClass().{method[1]}(*args)\n"
            result=self.python.check(code,"run",cases,include_feedback=True,preserve_inputs=spec.get("preserve_inputs",False))
            receipt.update(kind="python",result=result,scope="Registered examples and any requested input-preservation checks.")
        elif spec["kind"]=="citations":
            names=spec["sources"]
            if not isinstance(names,list) or not 1<=len(names)<=50 or any(not isinstance(n,str) or Path(n).name!=n for n in names):raise ValueError("Register 1–50 source basenames")
            fields=spec.get("fields")
            if not isinstance(fields,dict) or not fields or any(not isinstance(v,dict) or v.get("type") not in {"integer","count","list","text"} for v in fields.values()):
                raise ValueError("Define answer fields using integer, count, list or text types")
            docs={}
            for n in names:docs[n]=ordinary_file(root,Path("sources")/n,128*1024).decode("utf-8-sig")
            issues,_=public_research(spec,docs,raw.decode("utf-8-sig"))
            if tool=="review_claim":
                entry=args["field"]
                if not isinstance(entry,str) or entry not in fields:raise ValueError("Choose a registered field from this report")
                receipt.update(kind="source_review",field=entry,sources_sha256=sha(json.dumps(docs,sort_keys=True,ensure_ascii=False).encode()))
                if issues:
                    receipt.update(status="fix public issues first",problems=issues)
                    return receipt
                item=json.loads(raw.decode("utf-8-sig"))["answers"][entry]
                receipt["review"]=second_read(args["question"],item,docs)
                return receipt
            receipt.update(kind="citations",result={"pass":not issues,"problems":issues},sources_sha256=sha(json.dumps(docs,sort_keys=True,ensure_ascii=False).encode()),
                           scope="Fields, quote occurrence and arithmetic. Source authority, applicability and missing evidence require a content review.")
        else:raise ValueError("Unknown registered check kind")
        return receipt

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project",help="Check this registered project and print its receipt")
    parser.add_argument("--list",action="store_true",help="List registered projects")
    options=parser.parse_args()
    checker=WorkspaceChecks()
    if options.project:
        print(json.dumps(checker.call("check_artifact",{"project":options.project}),indent=2,ensure_ascii=False))
    elif options.list:
        print(json.dumps(checker.call("list_checks",{}),indent=2,ensure_ascii=False))
    else:
        serve_mcp("workspace_checks",TOOL_SPECS,checker.call)
