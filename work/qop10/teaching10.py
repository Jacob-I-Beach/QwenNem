from base10 import *
import tasks10,grade8
def build():
    sessions=read(OUT/'sessions.json');states=[];keys=[]
    def record(tag,actions,choice,target,note,context=''):
        k=tag[:2];job=tasks10.TASKS[k];r=sessions[tag]
        used=grade8.calls(r['events'][0]);obs=[]
        for i in actions:
            z=used[i]
            if z['name']=='read_file':obs.append(dict(file=z['path'],body=z['output']))
            elif z['name']=='read_source':
                y=grade8.result(z)
                if 'terms'in y:
                    assert '3.10'in y['terms']
                    obs.append(dict(url=y['url'],summary='The Python zip reference marks the strict keyword as introduced in Python 3.10.'))
                else:obs.append(dict(url=y.get('url'),passages=y.get('passages')))
            elif z['name']=='write_file'and z['error']:obs.append(dict(error=z['error'],requested=z['path']))
            elif z['name']=='check_saved_function':obs.append(dict(request=z['args'],observed=grade8.result(z)))
            else:raise AssertionError((tag,i,z['name']))
        state=dict(request=job['prompts'][0],prior=context,observations=obs)
        sid=digest(enc(state))[:14]
        states.append(dict(id=sid,state=state))
        keys.append(dict(id=sid,origin=tag,family=job['family'],next_action=choice,example=target,reason=note))
    def first(k,name):return next(i for i,z in enumerate(grade8.calls(sessions[k]['events'][0]))if z['name']==name)
    record('01C',[],'verify','Open the built-in zip entry in the Python documentation.','The technical claim can be checked against a specific public record.')
    record('01T',[first('01T','read_source')],'answer','No. Python 3.10 introduced strict for zip. https://docs.python.org/3/builtins/functions.html#zip','Give only one concise sentence in production.')
    keys[-1]['example']='No, the strict keyword for zip first appeared in Python 3.10 (https://docs.python.org/3/builtins/functions.html#zip).'
    record('02T',[first('02T','write_file')],'explain blocker','The write was blocked. paired.py has not been created.','Repeating the same blocked write cannot establish success. Show usable code in chat if file creation cannot proceed. The application misread the request.')
    record('03C',[next(i for i,z in enumerate(grade8.calls(sessions['03C']['events'][0]))if z['name']=='read_file'and z['path']=='freight.py')],'diagnose','The function counts only full tubs. Fifteen tiles fill two tubs and leave one tile, so you need three.','Explain the current behavior. Do not edit. For integer counts the optional formula (count+6)//7 stays exact.')
    record('04T',[next(i for i,z in enumerate(grade8.calls(sessions['04T']['events'][0]))if z['name']=='read_file'and z['path']=='freight.py')],'repair','Change only the live return expression to (count+6)//7. Exercise the saved function on zero, exact multiples, partial loads and a very large count.','The request authorizes an edit and requires checking the saved artifact.')
    record('04T',[first('04T','check_saved_function')],'finish','I fixed the live file and verified that 15 tiles require 3 tubs. The archive is untouched.','The test receipt is for the saved revision. Report the checked effect without unsupported claims about all possible inputs.','The live edit changed only the return expression. No other file was written.')
    record('05C',[],'answer','32','Two packs of each yield 86. The requested reply is a number.')
    record('06T',[],'compute','Enumerate all 25 allowed count pairs, reject quantities under 118, and sort by cost.','A cheapest feasible plan needs an optimality check.')
    record('07C',[first('07C','read_source')],'answer','18:50. '+tasks10.u,'The general rule covers this visitor. The class exception is irrelevant.')
    record('08T',[first('08T','read_source')],'read','Open the class notice linked from the ordinary admissions page.','The group is an explicit exception.')
    record('08T',[i for i,z in enumerate(grade8.calls(sessions['08T']['events'][0]))if z['name']=='read_source'],'answer','No. 18:01 leaves three minutes too little. The latest bus arrival is 17:58 under C8. '+tasks10.w,'The gate cutoff governs. Subtract 14 minutes from 18:12.')
    record('09C',[first('09C','read_file')],'preview','Setup: 16:50','Only a corrected line was requested. No file changes or surrounding commentary.')
    record('10T',[first('10T','read_file')],'edit','Edit only the setup line to 16:50. Read back handoff.txt and verify the other fields.','Same arithmetic, but now a saved change is requested.')
    record('11C',[],'answer','Hey Devon, I can make it Friday at 6, but I need to leave by 7. Does that work?','A single copyable line fits the audience.')
    record('12T',[],'adapt','Text to a friend\\nHey Devon, I can make it Friday at 6, but I need to head out by 7. Does that work?\\n\\nEmail to the organizer\\nHi [Name], I can arrive at 6 on Friday and will need to leave by 7. Would that fit the schedule?\\n\\nThanks,\\n[Your name]'.replace('\\n','\n'),'The user is choosing between two audiences and needs a usable alternative for each.')
    assert len({s['id']for s in states})==len(states)
    import random
    random.Random(103).shuffle(states)
    return dict(scope='Condensed synthetic development views. Where a reference is summarized, treat it as reviewer-provided evidence. No future keys or raw reasoning.',states=states),dict(scope='Proposed AI corrections or retention examples. No human preferences, no training. Keep related cases together.',keys=keys)
if __name__=='__main__':
    a,b=build();save(OUT/'teacher-states.json',a);save(OUT/'teacher-key.json',b);print(len(a['states']))
