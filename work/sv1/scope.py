"""Permit the two trusted, locally installed text-only skills in each disposable profile."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'qwen4-tool-catalog'))
from test_scope import decide
def decision(ev,rootfile):
    n=ev.get('tool_name');a=ev.get('tool_input') or {}
    if n=='tool_call':
        n=a.get('name');a=a.get('arguments') or {}
    if n=='skill' and a.get('skill') in ('source-check','scoped-file-work'):return {}
    if n=='read_file':
        value=a.get('file_path',a.get('path'))
        if isinstance(value,str) and Path(value).is_absolute():
            allowed=[(rootfile.parent/'profile'/'skills'/name/'SKILL.md').resolve() for name in ('scoped-file-work','source-check')]
            if Path(value).resolve() in allowed:return {}
    return decide(ev,rootfile)
if __name__=='__main__':print(json.dumps(decision(json.load(sys.stdin.buffer),Path(sys.argv[1]))))
