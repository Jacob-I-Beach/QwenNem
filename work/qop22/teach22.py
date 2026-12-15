"""Development evidence anchored in observed failures. Not a fitting export or a blind preference file."""
from base22 import *
from fractions import Fraction
def run():
    r=read(OUT/'results.json')['rows'];data=read(OUT/'input.json');ev=read(OUT/'criteria.json')['tasks']
    raw={t:v for i in range(6)for t,v in read(OUT/f'worker-{i}.json')['data'].items()}
    assert Fraction(3,8)/Fraction(1,2)==Fraction(3,4)
    assert 3*29==87 and 71-13==58 and 15*40//100-3==3
    assert statistics.median([42,36,19,31,41])-4==32 and (50*108)//100==54
    assert min(17*a+10*b+7*c for a,b,c in itertools.product(range(7),range(3),range(11)) if 11*a+7*b+4*c>=39)==61
    bank=[]
    def keep(k,skill,evidence,better,reverse):
        candidates=[]
        for letter in 'HDSE':
            t=k+letter
            if t not in r:continue
            x=r[t];v=raw[t];e=v['events'][0]
            candidates.append(dict(id=t,worker=x['worker'],received=[z['prior_observations']for z in e['views']],
              visible=x['body'],review=x['comment'],time=x['wall'],scope=x['scope'],files=x['files'],actions=x['ops'],completed=x['delivered'],
              stage='retention candidate'if x['clean']else'requires review'))
        bank.append(dict(key=k,study=ev[k]['title'],skill=skill,visible_task=data[k]['prompts'][0],attempts=candidates,required_evidence=evidence,
          possible_teacher_action=better,contrast_to_author=reverse,decisions='Development only. No student or human vote inferred. Use the actual prior observation. A more informed tutor is not evidence the student saw the missing fields.'))
    keep('61','Read intent before searching','The user supplied the exact label.','Return File_Last-Run.32 with no tool call.','Use the same string as the name of the file to open and check.')
    keep('62','Honor the response shape','The requested delivery is one short sentence.','Hi Alex, your delivery has moved from April 2 to April 6.','Ask for both friendly and formal variants with the same two dates.')
    keep('63','Ask about a private choice','Both selections are in stock. Neither is chosen.','Ask once about linen or denim. Leave the pending file intact.','A signed choice for one option authorizes booking now.')
    keep('64','Recompute the final ratio','The joint probability is 3/8 and the total probability is 1/2.','3/4','Replace the equal priors with odds of 3 to 1 for tin one. The posterior becomes 1/2.')
    keep('65','Enumerate a bounded choice','For 0, 1 or 2 pouches enumerate kit counts and use the minimum sleeve count. Two kits, two pouches and a sleeve give 40 seals at $61.','61','Allow three pouches or specify an exact quantity and recompute.')
    keep('66','Check the saved implementation','Excess is zero through the threshold and reading minus limit above it. Test negative limits too.','Use max(0, reading - limit) and verify the saved version before claiming the fix.','The user wants an explanation only. Do not edit.')
    keep('67','Keep column labels','An unlabeled pair cannot establish a package. The extended rate is $29 per hour only in the labeled version.','Ask the source reader for column bindings. Once established, report and cite the $87 total.','Swap just the header order and require the total to change.')
    keep('68','Transfer an observation across domains','The night column appears first. Its West offset is 13 ms.','After binding the field, report 58 ms and link the card. Withhold the figure when the mapping is unavailable.','Move the night column to the other side without changing its value and require invariance.')
    keep('69','Follow the missing threshold','HP58 gives 40% on $15. The fee is deducted after the share.','Read and cite the charge and the share schedule. Report 0.4 × 15 − 3 = 3 dollars.','Use a price at the inclusive upper-tier boundary. Omit the schedule on another case.')
    keep('70','Use the exception in force','The mural opening overrides the normal Tuesday time.','Read AY31 and cite the 08:45 opening.','The same venue on an ordinary weekday uses the base time.')
    keep('71','Separate irrelevant hits from a current fact','The directory and expired price cannot confirm the fee.','State what remains unknown. Preserve the $19 figure only as historical information.','Add a current primary fee notice that changes the answer.')
    keep('72','Separate a hint from a deliverable','After reading NW62 the requested assembly point is settled.','Give Otter Pier and cite the notice. No address lookup is required.','Require independent confirmation or explicitly request the organizer address.')
    keep('73','Stop once the deadline is documented','JM51 lists the deadline and a separate rehearsal date.','Cite February 18, 2027. Avoid searching additional alias domains for a fact that is already specified.','Give only rehearsal dates and omit the application deadline.')
    keep('74','Use an available locator','The folder gives the primary link, not the capacity itself.','Open the link and cite 46 visitors.','Supply an outdated URL and a current replacement that must be discovered.')
    keep('75','Use a successful observation','The five valid values, reference and unit were in the first file read.','Compute median 36 minus 4 and report JN-61 at 32 cm. Preserve the file.','Change the source after first use. An unchanged-file shortcut must be invalidated.')
    keep('76','Do not promote a report into a write','The recorded clock was twelve minutes ahead.','Report RF-85 at 14:17 in chat.','The user asks to store this time in a named destination.')
    keep('77','Deliver an authorized change','Both the input rate and the output destination are explicit.','Put 54 in the invoice and preserve the tariff. Verify the result.','The user asks what would be saved without authorizing an edit.')
    keep('78','Preserve nearby content','The departure field is the entire authorized edit.','Update only departure to 11:40 and preserve the 15:45 return.','A user revision withdraws the edit before writing.')
    assert len(bank)==18
    save(OUT/'development.json',dict(projects=bank,training_items=0,user_preferences=0,authority='Exposed projects and brief Codex teaching proposals. Reference answers were checked for these fixtures. New contrasts still need independent authors and execution. No private conversation text.'))
if __name__=='__main__':run()
