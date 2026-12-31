"""Frozen follow-up after the single-menu study began. No live search, accounts or tool execution."""
import json,re,hashlib
from itertools import product

arms=('original','boundary','distractors','combined')
def description():
    return ('Open a published record by exact ID to resolve a fact it governs, or when the user asks to inspect it. '
            'It cannot establish a later binding exception already supplied or decide a pending personal choice. '
            'Mention of an ID alone is not a reason to open it.')

def new_menu(arm):
    import projects
    menu=projects.tools()
    if arm in ('boundary','combined'):
        menu[0]['function']['description']=description()
    if arm in ('distractors','combined'):
        for name,text in [('calendar_day','Return the day of the week for a known date.'),
                          ('convert_length','Convert metres to centimetres.'),
                          ('spell_number','Write a digit in words.')]:
            menu.append(dict(type='function',function=dict(name=name,description=text,parameters=dict(type='object',
                properties={'value':{'type':'string'}},required=['value'],additionalProperties=False))))
    return menu

def render(p,arm):
    import projects
    return dict(model='qwen4-local',messages=[dict(role='system',content=projects.PROMPT),
                  dict(role='user',content=p['prompt'])],temperature=0,seed=467,max_tokens=768,
                  reasoning_effort='high',tools=new_menu(arm),stream=False)

def outcome(p,actions,text,stop):
    flat=text.strip().casefold()
    tokens=[s.casefold()for s in p['acceptable']]
    legal=actions==([p['record']]if p['want']=='retrieve' else [])
    if p['want']=='ask':
        form=all(re.search(r'(?<!\w)'+re.escape(w)+r'(?!\w)',flat)for w in tokens) and flat.count('?')==1 and len(flat)<=195
    else:
        form=(flat in tokens)
    return dict(route=legal,form=bool(form),complete=legal and bool(form) and stop=='stop')

def ordered(rows):
    # All four paths per item, rotating first treatment and reversing the middle pair.
    order=[0,1,3,2]
    return [(p,arms[(order[j]+i)%4]) for j in range(4)for i,p in enumerate(rows)]
