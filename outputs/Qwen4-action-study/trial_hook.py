"""Role Trial switch. All modules are local to the opt-in trial directory."""
import json,sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import role,coach,queue_hook
def choose(ev,enabled,home):
    if ev.get('hook_event_name')=='UserPromptSubmit':
        return coach.run(ev)if enabled else role.respond(ev,'guide')
    if ev.get('hook_event_name')=='PreToolUse' and enabled:return queue_hook.response(ev,home,True)
    return {}
if __name__=='__main__':
    print(json.dumps(choose(json.load(sys.stdin.buffer),os.environ.get('QWEN_TURN_TRIAL')=='1',os.environ.get('QWEN_HOME'))))
