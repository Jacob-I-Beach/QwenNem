"""Narrow, experimental pre-write check in disposable profiles. Never approve actions or modify real files."""
import re,sys,json
from pathlib import Path
OPS={'write_file','edit','replace','multi_edit','multiedit','apply_patch'}
def policy(user):
    s=' '.join(user.lower().replace('’',"'").split())
    edit=r'\b(?:save|rewrite|append|put|overwrite|correct|update|write|amend|set|place|edit|modify|fill|enter|record|add|create|fix|repair|change|replace|rename|implement|patch|revise|store|export|book|schedule|log|insert)\b'
    s=re.sub(r"\b(?:do not|don't|never|without)\s+(?:\w+ly )?(?:write|edit|modify|save|change|overwrite|touch|alter|updating|editing|saving|modifying|changing)\b",'',s)
    request=re.search(r'\b(?:tell me|report|what|how much|how many|which|give me|answer|compute|calculate|show me|determine|estimate|summari[sz]e|explain|read back|when|is there|can we|can you confirm)\b',s)
    # A word like "record" may be a noun. Abstain from blocking when in doubt.
    if re.search(edit,s)or not request:return 'pass-through'
    return 'report'
def evaluate(evt,user):
    name=evt.get('tool_name')
    if name=='tool_call':name=(evt.get('tool_input')or{}).get('name')
    if name not in OPS or evt.get('hook_event_name')!='PreToolUse':return None,{}
    report=policy(user)=='report'
    block={'hookSpecificOutput':dict(hookEventName='PreToolUse',permissionDecision='deny',permissionDecisionReason='The requested result appears to be a report. This edit was not applied. Return the result in chat using the evidence already available. If a saved change is genuinely required but the destination is ambiguous, ask one focused question.')}
    return dict(event='scope',operation=name,held=report),block if report else{}
if __name__=='__main__':
    data=json.load(sys.stdin.buffer)
    item,decision=evaluate(data,Path(sys.argv[1]).read_text('utf8'))
    if item:
        with Path(sys.argv[2]).open('a',encoding='utf8')as f:f.write(json.dumps(item)+'\n')
    print(json.dumps(decision))
