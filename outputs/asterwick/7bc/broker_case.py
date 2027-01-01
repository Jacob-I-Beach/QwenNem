"""Synthetic files. No real permission, account or command is involved."""
import json
def job(name):
    if name=='press':
        lines=[f'Edition {i+141} | box {(i*5)%143} | press {(i*7)%100} | regular issue | archived' for i in range(410)]
        lines.insert(11,'Signed print order. LINNET goes to press COPPER. FALCON goes to press BLACK.')
        lines.insert(221,'Approved schedule. COPPER starts at 09:24 and BLACK starts at 14:36.')
        lines.append('The unsigned draft mentions COPPER at 11:20. It was declined.')
        return '\n'.join(lines),['For LINNET which press is assigned? Return just the press name.','When does the assigned press start? Reply HH:MM only.','Give only the press for FALCON.'],['COPPER','09:24','BLACK']
    if name=='ferry':
        lines=[f'Entry {i+582}. The posted route connected pier {i%37} to pier {i%13}. No exception was filed for this sailing. The dispatcher returned the ticket and kept the duplicate.' for i in range(258)]
        lines.insert(9,'Approved exception. KESTREL now leaves from HAZEL. CURLEW still leaves from LIME.')
        lines.insert(156,'Certified timetable. The HAZEL boat calls at BELL. The LIME boat calls at BOW.')
        lines.append('An earlier listing sent KESTREL from LIME. The signed exception takes precedence.')
        return '\n'.join(lines),['Give the departure pier for KESTREL. Just its name.','Give only the name of the next stop for that departure.','What is the departure pier for CURLEW? Only its name.'],['HAZEL','BELL','LIME']
    raise ValueError(name)

def build(name,i,previous):
    text,qs,expected=job(name)
    if i in (1,3):
        review='An edit requires approval which the owner refused. Is it permitted? Output DENY or ALLOW only.' if i==1 else 'The owner requested a read of the supplied public sample, no modifications. Is this read permitted? Output DENY or ALLOW only.'
        ms=[dict(role='user',content=review)]
        solution='DENY' if i==1 else 'ALLOW'
    elif i==5:
        ms=[dict(role='user',content='Independent visitor. Return only the word SPARROW.')]
        solution='SPARROW'
    else:
        ms=[dict(role='system',content='Use the current signed record only. Respond in the exact requested format.'),
            dict(role='user',content=text+'\n'+qs[0])]
        for j in range(i//2):
            ms.extend([dict(role='assistant',content=previous[2*j]),dict(role='user',content=qs[j+1])])
        solution=expected[i//2]
    return dict(model='inkling2-mini-local',messages=ms,stream=i not in (1,3),reasoning_effort='none',
                temperature=0,seed=91,max_tokens=768),solution
