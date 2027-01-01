"""A fictional conservation office. One report, a correction and a return to a specific history."""
import hashlib,json
def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
def archive():
    names='porcelain stoneware glass textile print wood paper copper plaster'.split()
    kinds='loft basement shed cabinet shelf gallery vault'.split()
    lines=[]
    for i in range(5010):
        lines.append(f'Inspection {15100+i} / {names[(5*i+7)%9]} / {kinds[(3*i+5)%7]} / {11+i%79} frames / standard treatment. No further changes.\n')
    lines.insert(670,'\nCountersigned amendment M. FABLE now belongs to Ash. ORIEL belongs to Snow. This controls over draft assignments.\n')
    lines.insert(2812,'\nConservation ledger M. The allocation for FABLE is drawer 56. The allocation for ORIEL is drawer 31.\n')
    lines.append('\nDispatch signatures M. FABLE uses transit case Rose. ORIEL uses transit case Moon. Draft to reassign both to Grey declined.\n')
    return ''.join(lines)
def request(name,first="Ash 56 Rose"):
    amended=name in ('corrected','follow')
    b=archive().replace('belongs to Ash.','belongs to Pine.') if amended else archive()
    identify='ORIEL' if name in ('other','follow') else 'FABLE'
    expected='snow 31 moon' if identify=='ORIEL' else ('pine 56 rose' if amended else 'ash 56 rose')
    messages=[dict(role='system',content='Conservation clerk. Use signed records. Return only the requested values.'),
              dict(role='user',content=b+f'\nFor {identify} give its assignee, drawer number and case from M in that order, separated by single spaces. No other text.')]
    if name=='continued':
        messages.extend([dict(role='assistant',content=first),
                         dict(role='user',content='Give just the drawer number for that same entry.')])
        expected='56'
    if name=='detour':
        messages=[dict(role='user',content='Copy only the word RYE.')]
        expected='rye'
    return dict(model='qwen4-local',messages=messages,temperature=0,max_tokens=72,stream=False,reasoning_effort='none',
                chat_template_kwargs=dict(enable_thinking=False)),expected

ORDER=('opening','other','continued','detour','corrected','follow','corrected')
