"""AdditionalContext hook for disposable Qwen Code Desktop profiles. No file contents."""
from pathlib import Path
import sys,json,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ground15
def main(event,marker):
    if event.get('hook_event_name')!='UserPromptSubmit':return {}
    marker=Path(marker)
    if not marker.is_file():return {}
    cwd=Path(marker.read_text(encoding='utf8'))
    root=marker.parent/'chats'
    if not cwd.is_dir()or cwd.resolve()!=cwd or cwd.parent!=root.resolve()or cwd.is_symlink()or not ground15.safe_item(cwd):return {}
    return dict(hookSpecificOutput=dict(hookEventName='UserPromptSubmit',additionalContext=ground15.card(ground15.inventory(cwd))))
if __name__=='__main__':print(json.dumps(main(json.load(sys.stdin.buffer),sys.argv[1])))
