"""This hook runs only inside disposable benchmark projects."""
import json
from pathlib import Path
import sys

def decide(ev,rootfile):
    n=ev.get("tool_name","");a=ev.get("tool_input") or {}
    if n=="tool_call":
        n=a.get("name","");a=a.get("arguments") or {}
    base={"read_file","list_directory","glob","grep_search","edit","write_file","replace"}
    ok=n in ("tool_search","ToolSearch","ask_user_question") or n.startswith(("mcp__local_desk__","mcp__local_workbench__","mcp__local-notes__","mcp__workspace_checks__","mcp__local_images__"))
    if n in base:
        root=Path(rootfile.read_text(encoding="utf8")).resolve(strict=True)
        ok=Path(ev.get("cwd","")).resolve()==root
        for k in ("path","file_path","dir_path","directory","absolute_path","pattern","include"):
            v=a.get(k)
            if not isinstance(v,str) or (k=="pattern" and n=="grep_search"):continue
            path=Path(v)
            if ".." in path.parts:ok=False;break
            if path.is_absolute():
                try:path=path.relative_to(root)
                except ValueError:ok=False;break
            if path.drive or any(part.startswith(".") for part in path.parts):ok=False;break
            if not any(i in v for i in "*?[]") and not (root/path).resolve().is_relative_to(root):ok=False;break
    return {} if ok else {"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"Choose an operation within this synthetic project and its documentation index."}}
if __name__=="__main__":print(json.dumps(decide(json.load(sys.stdin.buffer),Path(sys.argv[1]))))
