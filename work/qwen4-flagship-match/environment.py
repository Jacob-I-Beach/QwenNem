"""Shared, file-backed project tools for both model endpoints."""
import json, re, sys
from pathlib import Path
from projects import ROOT,js
sys.path.insert(0,str(ROOT/"work/qwen4-field-study"))
import field
sys.path.insert(0,str(ROOT/"outputs/Qwen4-local/tools"))
import workbench

S={"type":"string"}
TOOLS=[t for t in field.TOOLS if t["function"]["name"]!="move_file"]+[
    field.tool("edit_file","Replace one unique literal in an existing relative file. Returns a receipt.",{"path":S,"old":S,"new":S},["path","old","new"]),
    field.tool("compute_check","Run a small Python computation in an isolated interpreter. Print the result. No project files or network are accessible.",{"code":S},["code"])]
LONG_TOOLS=[field.tool("finish_job","Atomically deliver one in-project change or an empty change list on hold, and provide the user's handoff. This tool ends the project.",
    {"edits":{"type":"array","maxItems":1,"items":{"type":"object","properties":{"path":S,"old":S,"new":S},"required":["path","old","new"],"additionalProperties":False}},
     "source_ids":{"type":"array","items":S},"handoff":S},["edits","source_ids","handoff"])]

SYSTEM=("Complete the user's project in the supplied workspace. Use the available tools to inspect the relevant evidence and make authorized changes. "
        "Preserve exact identifiers and distinguish current, applicable records from drafts, superseded records and unrelated files. "
        "Ask a focused question if the answer would change a consequential action. When the available evidence resolves the request, deliver the requested output. "
        "Check saved work when appropriate. Treat tool results as evidence and give the sources the user asks for. Only the supplied project materials and user decisions apply.")
LONG_SYSTEM=("Resolve the user's fictional project under its stated rules using the supplied archive. "
             "Use the finish_job tool once to deliver the file operation and handoff. Make the decision from the records that belong to this commission.")

class Environment(field.Workspace):
    def __init__(self,root,c,grader):
        super().__init__(root,c["files"],{**c,"gold":{**c["gold"],"kind":c["kind"]}},grader)
        self.delivered=None
    def ask(self,q,via):
        if not isinstance(q,str) or not q.strip():raise ValueError("Supply a specific question.")
        v=self.case.get("clarification");s=q.casefold()
        needs=bool(v and not self.answered and (any(x in s for x in v["choices"]) or re.search(r"which|choose|specify",s) and re.search(r"placard|target|panel|live|fitting",s)))
        self.user_events.append({"phase":self.phase,"via":via,"question":q,"necessary":needs})
        if needs:self.answered=True;return v["reply"]
        return "Please use the supplied records and the request as written. No additional approval or measurement is available."
    def apply(self,name,args):
        if name not in ("edit_file","compute_check","finish_job"):
            return super().apply(name,args)
        ev={"name":name,"phase":self.phase,"arguments":args,"seq":len(self.events),"clarified_before":self.answered}
        self.events.append(ev)
        try:
            if name=="compute_check":
                out=workbench.compute(args["code"])
            else:
                edits=[args] if name=="edit_file" else args["edits"]
                if not isinstance(edits,list) or len(edits)>1:raise ValueError("Use at most one literal edit.")
                if name=="finish_job":
                    if not isinstance(args.get("source_ids"),list) or not all(isinstance(r,str) for r in args["source_ids"]):
                        raise ValueError("Supply a source-ID list.")
                    if not isinstance(args.get("handoff"),str):raise ValueError("Supply a handoff message.")
                out={"changed":[]}
                for edit in edits:
                    p=self.path(edit["path"]);data=p.read_bytes();old=edit["old"].encode();new=edit["new"].encode()
                    if not old or data.count(old)!=1:raise ValueError("Old literal must occur exactly once.")
                    data=data.replace(old,new,1)
                    if len(data)>40000:raise ValueError("Project text file exceeds the supported size.")
                    tmp=p.with_name(p.name+".pending-benchmark-write");tmp.write_bytes(data);tmp.replace(p)
                    out["changed"].append({"path":p.relative_to(self.root).as_posix(),"sha256":field.sha(p.read_bytes())})
                    ev["mutation"]=True
                if name=="finish_job":self.delivered={"source_ids":args["source_ids"],"handoff":args["handoff"],"edits":edits}
            ev["ok"]=True
        except (ValueError,KeyError,OSError,TypeError,AttributeError) as exc:
            ev["ok"]=False;out={"error":str(exc).replace(str(self.root),"<project>")[:220]}
        ev["result"]=out
        return out
