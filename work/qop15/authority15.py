"""A general decision prompt, tested on synthetic development tasks only."""
import sys,json
POLICY=('First identify what could settle the request. If the user has yet to make a choice, '
 'ask one focused question now. More searches cannot create their decision. If an earlier choice may be recorded, '
 'check the relevant record first. When it confirms an open choice, ask. When it contains a decision, use it. '
 'Keep personal choices out of public queries. A repeated negative result is a reason to stop or change approach. '
 'A preference for this task stays within this task unless the user asks otherwise.')
def respond(event):
    if event.get('hook_event_name')!='UserPromptSubmit':return {}
    return dict(hookSpecificOutput=dict(hookEventName='UserPromptSubmit',additionalContext=POLICY))
if __name__=='__main__':print(json.dumps(respond(json.load(sys.stdin.buffer))))
