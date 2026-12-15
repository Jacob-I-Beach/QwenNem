"""Scripted fixture instrumentation only. Store field shapes and fragments of the synthetic operation."""
import json,sys
from pathlib import Path
x=json.load(sys.stdin.buffer);p=Path(sys.argv[1])
with p.open('a',encoding='utf8')as out:
    info=dict(keys=sorted(x),hook=x.get('hook_event_name'),name=x.get('tool_name'),prompt=bool(x.get('prompt_id')),session=bool(x.get('session_id')),
        fields=sorted((x.get('tool_input')or {}).keys()),response=str(x.get('tool_response'))[:130],error=str(x.get('error'))[:130])
    out.write(json.dumps(info)+'\n')
print(json.dumps({'hookSpecificOutput':dict(hookEventName=x['hook_event_name'],additionalContext='Fixture receipt.')}))
