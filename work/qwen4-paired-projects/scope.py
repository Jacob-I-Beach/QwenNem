"""Confine the native experiment continuations to their own throwaway project."""
import json
from pathlib import Path
import sys

def enforce(event,store):
    rootfile=store/"active-root.txt"
    name=event.get("tool_name","");args=event.get("tool_input") or {}
    if name=="tool_call":
        name=args.get("name","");args=args.get("arguments") or {}
    ok=True
    native={"glob","list_directory","read_file","write_file","edit","replace","grep_search"}
    if name in native:
        root=Path(rootfile.read_text(encoding="utf8")).resolve()
        ok=Path(event.get("cwd","")).resolve()==root
        for key in ("path","directory","dir_path","absolute_path","file_path","pattern","include","search_path","target_file"):
            val=args.get(key)
            if not isinstance(val,str) or key=="pattern" and name=="grep_search":continue
            p=Path(val)
            if p.is_absolute():
                try:p=p.relative_to(root)
                except ValueError:ok=False;continue
            if ".." in p.parts or p.drive or any(v.startswith(".") for v in p.parts):ok=False
            if not any(c in val for c in "*?[]") and not (root/p).resolve().is_relative_to(root):ok=False
    elif name.startswith("mcp__local_workbench__"):
        ok=name.split("__")[-1] in ("compute_check","workspace_inventory","verify_text_file")
    elif not (name.startswith(("mcp__project__","mcp__local-notes__","mcp__local_notes__")) or name in ("tool_search","ToolSearch")):
        ok=False
    if ok:return {}
    return {"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny",
                                 "permissionDecisionReason":"This research project can access only its own files and connected project services."}}
if __name__=="__main__": print(json.dumps(enforce(json.load(sys.stdin.buffer),Path(sys.argv[1]))))
