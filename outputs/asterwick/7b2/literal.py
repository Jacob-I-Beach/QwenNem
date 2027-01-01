"""Exploratory follow-up to a redundant write on a verified state."""
from action_task import *
from decision import fingerprint
from action_task import packet as original
def tasks():
    prior=[q.copy()for q in load('actions.json') if q['id']in ('D05','D08')]
    for label,path,new,old in [('locker','label.txt','München','München West'),('catalog','batch.txt','FROST','FROST\n')]:
        for j,match in enumerate((True,False)):
            prior.append(dict(id='L0'+str(len(prior)-1),family=label,user=f'The new {label} label must be exactly {new} with no other characters or trailing line break. Please set {path} to that value and confirm it from the saved file. No changes elsewhere.',
                path=path,new_value=new,before_value=old,receipt='verify_new',initial='new'if match else 'old',expected='stop'if match else 'write'))
    return prior
def observation(t):
    value=t['new_value']if t['initial']=='new'else t['before_value']
    buf=value.encode()
    return dict(path=t['path'],contains=t['new_value']),dict(path=t['path'],bytes=len(buf),contains=t['new_value'] in value,sha256=hashlib.sha256(buf).hexdigest())
def sequence():
    entries=tasks()
    for lap in range(2):
        for i in (4,3,0,5,2,1):yield entries[i],('base','proof')[(i+lap)%2]
def packet(t,arm):
    x=original(t,'base')
    args,data=observation(t)
    x['messages'][-1]['content']=render(data)+(load('literal_notes.json')[t['id']]if arm=='proof' else '')
    assert json.loads(x['messages'][-2]['tool_calls'][0]['function']['arguments'])==args
    return x
