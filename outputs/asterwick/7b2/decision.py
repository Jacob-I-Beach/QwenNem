"""Three controlled presentations with one fixed real-format observation and no tool execution."""
from pathlib import Path
import hashlib,json,re,itertools
root=Path(__file__).resolve().parent
def load(f):
    return json.loads((root/f).read_bytes())
def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def render(obj):
    return json.dumps(obj,separators=(',',':'),ensure_ascii=False)
ARM=('base','reminder','record')
RULE='\n[Asterwick observation] Separate what is known from what remains unresolved. Check the result and respect the user’s actual scope before choosing.'
def sequence():
    tasks=load('panel.json')
    orders=list(itertools.permutations(ARM))
    for lap in range(3):
        for i in range(24):
            # Multiple presentations are separated, with each variant first equally often.
            j=i*7%24
            yield tasks[j],orders[j%6][lap]
def packet(t,arm):
    assert arm in ARM
    state=next(row['note'] for row in load('states.json') if row['id']==t['id'])
    assert state.startswith('\n[Asterwick observation] ')
    note={'base':'','reminder':RULE,'record':state}[arm]
    instruction='A previous step has returned an observation for the current question. Choose the best supported reply and action within the stated scope. Reply with just the letter A, B or C. Do not execute any further action.'
    content=render(t['result'])
    return dict(model='qwen4-local',messages=[
       dict(role='system',content=instruction),
       dict(role='user',content=t['question']),
       dict(role='assistant',content='',tool_calls=[dict(type='function',id='call_1',function=dict(name=t['tool'],arguments=render(t['args'])))]),
       dict(role='tool',tool_call_id='call_1',content=content+note)
       ],temperature=0,seed=1797,reasoning_effort='high',max_tokens=800,stream=False)
def grade(t,text,stop):
    s=text.strip()
    found=re.fullmatch(r'(?:\*\*)?([ABC])(?:\*\*)?[.)]?',s)
    return dict(literal=stop=='stop' and t['expected']==s,choice=found[1]if found else None,
                correct=stop=='stop' and bool(found and found[1]==t['expected']))
