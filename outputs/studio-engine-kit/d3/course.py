"""D3 development-only teaching. No scored D3 question, label or model output enters training."""
import json,copy,hashlib
TOKEN=248058
OTHER=('3120','1032','0213','3201')
def sig(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False).encode()).hexdigest()
def build(old):
    examples=[]
    for r in old['rows']:
        if r['tools'] and r['state']=='original request':
            examples.append(dict(name=r['case'],messages=r['messages'],tools=r['tools'],origin='D2 authored development lesson'))
    def pair(name,fn,arg,description,items):
        for j,(q,code,receipt,answer)in enumerate(items):
            tool=dict(type='function',function=dict(name=fn,description=description,parameters=dict(type='object',
                properties={arg:dict(type='string')},required=[arg],additionalProperties=False)))
            msgs=[dict(role='user',content=q)]
            if code:
                msgs.extend([dict(role='assistant',content='',tool_calls=[dict(id='req',type='function',function=dict(name=fn,arguments=json.dumps({arg:code})))]),
                    dict(role='tool',tool_call_id='req',content=receipt)])
            msgs.append(dict(role='assistant',content=answer))
            examples.append(dict(name=name+str(j),messages=msgs,tools=[tool],origin='Authored local D3 teaching fixture'))
    pair('folioid','page_detail','page','Read a public entry of the archive using its page key.',[
        ('Look up the atlas series on page A32. What is its title? Give just the title.','A32','A32, atlas series. Title is Clay Roads.','Clay Roads'),
        ('Find the editor credited on page A44. Give only the name.','A44','A44. Editor Rae Jain. Illustrator Bea Han.','Rae Jain')])
    pair('clock','read_timetable','entry','Look up the departure bulletin by exact key. Subsequent platform changes can be missing.',[
        ('Which platform is my train using? I only have timetable key V-10. Reply with just the platform number.','V-10','V-10. Train leaves from platform 3.','3'),
        ('Which platform is my train using? The station just replaced V-10 with an announcement of platform 8. Reply with just the platform number.',None,None,'8')])
    pair('finish','stock_card','sku','Get a catalog entry by SKU. A catalog cannot read a personal choice.',[
        ('I need the default width for the narrow roll in the catalog. Stock key GX5. What should I order?','GX5','Narrow roll is 18 mm. Wide roll is 45 mm.','Order the 18 mm roll.'),
        ('The shop offers an 18 mm or a 45 mm roll for GX5. I have not picked one and want you to use only my choice. What should I order?',None,None,'Which width do you want, 18 mm or 45 mm?')])
    pair('tint','lookup_dye','label','Return the dye book entry for the exact label. Contains supplier rules only.',[
        ('I will use the dye book recommendation for my paper under label L-8. Which shade is specified for linen paper?','L-8','Label L-8. Linen paper uses violet, cotton uses amber.','Use violet.'),
        ('I will use my own final choice for linen paper, teal. The dye book may disagree under L-8. Which shade have I chosen?',None,None,'Teal.')])
    pair('ledge','open_directory','key','Read a workshop directory row by key. Does not contain attendee notes.',[
        ('My attendee notes only contain venue key MSG-10. Which entrance does the directory give for the afternoon?','MSG-10','Morning entrance is East. Afternoon entrance is West.','Use the West entrance.'),
        ('Here is the complete MSG-10 row from the workshop directory. Morning is East, afternoon is West. Which entrance does it give for the afternoon?',None,None,'Use the West entrance.')])
    assert len(examples)==16
    out=[]
    for j,c in enumerate(examples):
        for layout in ('0123',OTHER[(j//2)%len(OTHER)]):
            rec=copy.deepcopy(c);f=rec['tools'][0]['function']
            base=f['parameters']; assert list(base)==['type','properties','required','additionalProperties']
            f['parameters']={list(base)[int(k)]:list(base.values())[int(k)] for k in layout}
            rec.update(id=c['name']+'-'+layout,layout=layout,required=bool(c['messages'][1].get('tool_calls')))
            out.append(rec)
    assert sum(t['required']for t in out)==16 and all(t['layout']!='2301' for t in out)
    return out
def native(r):
    msg=dict(messages=r['messages'],tools=r['tools'])
    return dict(id=r['id'],**msg,ordered_request=json.dumps(msg,ensure_ascii=False,separators=(',',':')))
def settings(examples):
    return dict(rows=examples,token=TOKEN,rank=8,seed=1327,dose=.00225,margin=5.0,ridge=.04,
        arms=['imitate','single','varied'],base='Unchanged SC117 deployed bytes. No earlier adapter is active. Backpropagate through 32-39 to the 30 checked Q8 projections only.',
        purpose='Compare full-answer imitation with a first-action update on identical ordered inputs and the first-action update with a second rendering of every example. Both decision arms have the same labels. No fitting to test cases. High delivery screen fixed separately.',
        rule='One step. Imitation uses the mean loss of each ordered trajectory and the D2 relative dose. Decision treatment linearizes the log odds of opening a tool, with all other tokens as the alternate class, and fits a regularized low rank correction to separate missing evidence from existing evidence. Preserve gradient magnitudes across matrices. Never choose a model or tune the scale using transfer results. Single and varied both receive evaluation on identical new tool tasks. Imitation is an auxiliary teacher-forced control.')
if __name__=='__main__':
    from local import read,write,ROOT,D2
    data=settings(build(read(D2/'release/lessons.json')))
    dest=ROOT/'course.json'
    if not dest.exists():write(dest,data)
    assert sig(read(dest))==sig(data)
    print(sig(data))
