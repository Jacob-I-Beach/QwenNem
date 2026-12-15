"""Experimental file-action interlock for a trusted local host, restricted to fixture sessions.
No access to the user's workspace or prompt. Only a matching signal can trigger a denial.
"""
import hashlib,json,sys
from pathlib import Path
MUTATIONS={'edit','replace','write_file','multi_edit','multiedit','apply_patch','save_memory','mcp__local-notes__save_note','mcp__local_notes__save_note'}
def evaluate(ev,st):
    if ev.get('hook_event_name')!='PreToolUse':return {},'other'
    name=ev.get('tool_name','')
    if name=='tool_call':
        d=ev.get('tool_input')or{}
        name=d.get('name') if isinstance(d,dict)else''
    if not isinstance(name,str)or name not in MUTATIONS:return {},'other'
    if not st.get('enabled') or st.get('session')!=ev.get('session_id'):return {},'observe'
    if not st.get('pending'):return {},'current'
    return {'hookSpecificOutput':dict(hookEventName='PreToolUse',permissionDecision='deny',
             permissionDecisionReason='A newer user instruction is pending. This operation was not applied. Read the new request before deciding what to do next. Do not repeat the superseded operation.')},'held'
def run(ev,signal,log):
    st=json.loads(signal.read_text(encoding='utf-8'))
    result,status=evaluate(ev,st)
    if status!='other':
        with log.open('a',encoding='utf8')as f:f.write(json.dumps(dict(event=status,pending=st.get('pending'),generation=st.get('generation')))+'\n')
    return result
if __name__=='__main__':
    print(json.dumps(run(json.load(sys.stdin.buffer),Path(sys.argv[1]),Path(sys.argv[2]))))
