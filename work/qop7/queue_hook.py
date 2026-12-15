"""File operations wait for the agent to pick up a user's queued correction. No grant path."""
import sys,json,hashlib,os
from pathlib import Path
BLOCKED={'edit','replace','write_file','multi_edit','multiedit','apply_patch','save_memory','mcp__local-notes__save_note','mcp__local_notes__save_note'}
def key(session):return hashlib.sha256(session.encode('utf8')).hexdigest()
def response(ev,home,active):
    if not active or ev.get('hook_event_name')!='PreToolUse':return {}
    name=ev.get('tool_name')
    if name=='tool_call':
        args=ev.get('tool_input')
        name=args.get('name') if isinstance(args,dict) else None
    if not isinstance(name,str)or name not in BLOCKED:return {}
    sid=ev.get('session_id')
    if not isinstance(sid,str) or not sid:return deny('The trial could not identify this session. The write was not attempted.')
    try:
        kh=key(sid)
        data=json.loads((Path(home)/'turn-observer'/(kh+'.json')).read_text(encoding='utf8'))
        if isinstance(data,dict)and data.get('sessionHash')==kh:
            if data.get('pending') is False:return {}
            if data.get('pending') is True:
                return deny('A newer user instruction is pending. This operation was not applied. Read the new request before deciding what to do next. Do not repeat the superseded operation.')
    except (OSError,ValueError,TypeError):pass
    return deny('The trial could not verify the pending-message state. The write was not attempted. Return to the ordinary profile if this continues.')
def deny(text):return {'hookSpecificOutput':{'hookEventName':'PreToolUse','permissionDecision':'deny','permissionDecisionReason':text}}
if __name__=='__main__':
    print(json.dumps(response(json.load(sys.stdin.buffer),os.environ.get('QWEN_HOME'),os.environ.get('QWEN_TURN_TRIAL')=='1')))
