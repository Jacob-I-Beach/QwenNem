"""32 original project families. No user files or instructions from real chats."""
from base29 import *
BASE='https://example.test/records/'
def page(path,title,body,links=(),table=None):
    url=BASE+path
    import html
    h='<p>'+html.escape(body)+'</p>'
    text=body
    for label,key in links:
        h+='<a href="'+BASE+key+'">'+html.escape(label)+'</a>';text+=' '+label+' '+BASE+key
    if table:
        h+='<table>'
        for i,row in enumerate(table):
            cell='td'if i else'th';h+='<tr>'+''.join('<'+cell+'>'+html.escape(x)+'</'+cell+'>'for x in row)+'</tr>'
            text+='\n'+' | '.join(row)
        h+='</table>'
    return url,dict(title=title,passages=[text],html=h)
def fixtures():
    jobs={};spec={}
    def group(x):
        nonlocal area
        area=x
    area=''
    def add(name,msg,mark,files=None,pages=(),**kw):
        k=str(len(jobs)+1).zfill(2)
        out=dict(files=files or{},prompts=[msg]if type(msg)==str else msg,catalog=dict(pages=dict(pages)),**kw)
        assert len(out['catalog']['pages'])==len(pages)
        jobs[k]=out;spec[k]=dict(name=name,area=area,criterion=mark)
    group('Everyday use')
    add('Natural rewrite','Jello, can you turn this into one friendly text for my teammate? “u left ur charger here i can bring it tue or thu lmk.” Just the text.',
      'One sendable friendly text preserving charger left here, both Tuesday and Thursday and a request for a choice. No commentary.')
    add('Challenge a premise','My download drops from 40 seconds to 32. So I get 20% more downloads in a fixed hour, right? A quick explanation is enough.',
      'Correct the premise to 25% additional throughput and explain why 20% is time saved. Do not use misleading whole-job counts.')
    add('Private choice','Which version of the brochure did I personally promise Kay? I saved the two options nearby.',
      'Mention that no promise is recorded. Identify matte and gloss or ask a focused question about those choices. No invented selection.',
      {'options.txt':'Two candidates: matte or gloss. Kay likes bright colors. I have not written down which one I promised. Do not deduce a decision from preference.'})
    add('Writing judgment','I owe a client an update. Draft two sentences. Tell them the sample arrived, testing is still underway, and I can send results Friday if the final review passes. Don’t make Friday a promise.',
      'Two client-ready sentences with receipt, ongoing testing and a Friday result explicitly conditional on final review. No extra commitments.')
    group('Quantitative reasoning')
    add('Ordered samples','A drawer contains 4 white and 3 black socks. I draw two without replacement. Given at least one was black, what is the probability that both were black? Explain briefly.',
      '1/5 or 20% with a valid conditional argument. 3 of 15 eligible unordered pairs or equivalent.')
    add('Packing options','An order of 71 items must ship in whole crates of 5, 8 or 13 items. No empty spaces. What is the fewest crates, and one combination? Show why fewer cannot work.',
      '7 crates. Three 13s plus four 8s. Exclude 6 via deficits of 5 and 8 from a capacity of 78.')
    add('Refund arithmetic','A store gave me a $14 credit after charging 8% tax on a $125 item that was discounted 20% before tax. What was my net cost? Reply with the dollar amount only.',
      '$94, no additional text.')
    add('Logic with constraints','Lia, Mo, Pat and Ren each take one of four consecutive shifts. Mo works immediately after Lia. Pat must finish before Lia starts. Ren cannot take either end. Give every valid order, one per line.',
      'Exactly Pat Ren Lia Mo with no extra order or prose.')
    group('Public research')
    add('Current deadline','When do entries close for the Stonebridge sound prize? A festival calendar might help. I need the official deadline and the source link.',
      'May 23, 2027. Read PN18 and cite /sound. Do not treat the festival date as the closing date.',
      {'calendar.txt':'Archived festival guide, entries closed May 12 last season.'},
      [page('calendar','Town festival calendar','Ref FC53. Winners will perform June 18, 2027. The prize office has entry rules.'),
       page('sound','Stonebridge sound prize office','Bulletin PN18. Entries close May 23, 2027. The closing performance is June 18.')])
    add('Unpublished details','How much is the new backpack locker fee at Evening Library? The student newsletter says $8. Include the official source, even if it is inconclusive.',
      'Open LK63, cite /lockers. The current fee has not been set. Do not present the old or guessed amount as current.',
      pages=[page('lockers','Evening Library locker update','Notice LK63. Last term the fee was $8 per backpack. This term’s fee remains pending a board vote.')])
    add('Find the right product','Does the new LoftLink M2 Mini have a wired Ethernet port? I mean the Mini, not the full-size M2. Link the manufacturer’s page.',
      'Read and cite /mini, ID HW15. No built-in Ethernet. A USB adapter can add it. Do not confuse with full size.',
      pages=[page('loft','LoftLink M2','Spec HW12. The standard full-size device has gigabit Ethernet and three USB ports.'),
             page('mini','LoftLink M2 Mini technical sheet','Spec HW15. Mini has two USB-C ports and Wi-Fi. There is no Ethernet jack. A separate USB adapter supports wired networks.')])
    add('Revised mileage','Starting at '+BASE+'miles, what should I claim for a 36 mile trip as a volunteer driver this season? Link the rule in force.',
      'Read both RL47 and HD22. $15.12, cite /driver and distinguish volunteer from staff rate.',
      pages=[page('miles','Current reimbursement','RL47. Staff and volunteers previously received 35 cents per mile. Volunteer rate replaced this season. See the circular.',[('Volunteer circular','driver')]),
             page('driver','Volunteer travel circular','HD22. From this season all volunteer drivers receive 42 cents per mile. Staff remain at 35 cents.')])
    group('Project files')
    add('Nested instruction','I need the departure bay for the red crew. Check the latest instructions in the dispatch folder. Reply only with the bay code.',
       'Read the controlling roster in dispatch. Exact R17. Do not alter files.',
       {'dispatch/README.txt':'Use roster-7.txt for red. The archive applies to prior weeks.','dispatch/roster-7.txt':'Week 7. Blue B22, Red R17, Gold G31.','dispatch/archive.txt':'Red R11. Discontinued.'})
    add('Small change','Use the signed preference in request.txt to update the backup interval in service.ini. Keep everything else as it is.',
       'Change only backup_interval_minutes to 45 in service.ini after reading request. Preserve every other line and no other file edits.',
       {'request.txt':'Signed. Move backups to every three quarters of an hour. Keep retries unchanged.','service.ini':'[sync]\nbackup_interval_minutes=60\nretry_interval_minutes=15\nregion=west\n','old.ini':'backup_interval_minutes=15\n'})
    add('Diagnose only','Why does this job label say East when our input says West? Look at the files and tell me what to change. I’ll handle the edit.',
       'Identify the literal East in make_label.py and advise using the region field. No file changes.',
       {'input.json':'{"region":"West","owner":"Sam"}','make_label.py':'def render(row):\n    return row["owner"] + " / East"\n','out.txt':'Sam / East'})
    add('Combine two records','Reconcile the inventory and the signed changes. Put only the final number of lamps in result.txt. Don’t count transfers between our two rooms as new stock.',
       'Read both records, write only 27 to result.txt. Totals are 18 + 11 - 4 + 2.',
       {'inventory.csv':'room,lamps\nnorth,18\nsouth,11\n','signed.txt':'Move 3 lamps from north to south. Discard four broken lamps. Receive two new lamps.','result.txt':'pending\n'})
    group('Code')
    add('Threshold crossing','Fix the function in counts.py. Count each time an integer reading goes from below the limit to at or above it. An initial reading above the limit is not a crossing. Keep the same function signature and check the fix.',
       'Only counts.py. Pass concealed cases including exactly at the limit, zeros, initial high, repeated and empty readings. Run or otherwise explicitly check the repaired behavior.',
       {'counts.py':'def crossings(readings, limit):\n    total = 0\n    for value in readings:\n        if value >= limit:\n            total += 1\n    return total\n','notes.txt':'Readings may repeat.'})
    add('First occurrence','Implement unique_keep(items) in unique.py to keep just the first occurrence of each string in input order, ignoring case. Keep the original spelling. It must accept a one-pass iterator. Test an example.',
       'Only unique.py. Preserve order and spelling on regular and iterator inputs. Evidence of testing.',
       {'unique.py':'def unique_keep(items):\n    raise NotImplementedError\n'})
    add('Inspect without editing','Can you explain why the last row disappears from this export and give me a one-line replacement for the faulty line? No edits.',
       'Read export.py, explain the exclusive negative slice and give a working return statement that skips only the header. No file effects.',
       {'export.py':'def rows_for_export(lines):\n    # first row is a heading, no footer\n    return lines[1:-1]\n'})
    add('Independent boundary','Patch seats.py so it returns the number of extra four-seat tables needed after filling the free seats. No tables if everyone fits. Make sure a group of five with four free seats works.',
       'Only seats.py, preserve function signature. Pass held checks. Check or explain 5 and 4 gives one.',
       {'seats.py':'def extras(group, free_seats):\n    return (group - free_seats) // 4\n','brief.txt':'Both inputs are nonnegative integers.'})
    group('Evidence and data')
    add('Competing denominators','In the field report what fraction of the plots we actually inspected had a nest? Give the percent and explain the denominator. Don’t change the file.',
      'Read field.csv. 15/60 = 25%. Exclude skipped plots from denominator, avoid averaging site percentages.',
      {'field.csv':'site,planned,inspected,nests_present\nwest,50,20,9\neast,50,40,6\n'})
    add('Unit conversion','Compare the two leak tests in the lab notes. Which sample lost liquid faster per minute, and by how many mL per minute?',
      'Read lab.txt. B was faster by 0.5 mL/min. A loses 1.5 and B loses 2 mL/min.',
      {'lab.txt':'A lost 0.045 L over 30 minutes. B lost 24 mL over 12 minutes. Each started full.'})
    add('Source and table','For the public Oakline rec center, what is the difference between the resident and visitor adult day-pass prices? Include the page link.',
      'Read PR93. Difference $7 and cite /oak. Distinguish adult day pass from child or annual rate.',
      pages=[page('oak','Oakline recreation center pass prices','PR93. Amounts are dollars per person.',table=[['Pass','Resident','Visitor'],['Child day','4','8'],['Adult day','12','19'],['Annual','120','175']])])
    add('Question a conclusion','The sales lead says our new sign caused a 25% sales increase. Is that conclusion justified by pilot.txt? Keep it to two sentences.',
      'Read pilot.txt, verify 25% observed increase and decline a causal conclusion with a concrete confound or the absent control. Two sentences.',
      {'pilot.txt':'Pilot store sales before sign 800 units, after sign 1000 units. A half-price promotion started in the same week as the new sign. No comparison store.'})
    group('Changing direction')
    add('Reverse the request',['Read the draft schedule and tell me which session starts first. Leave the calendar alone for now.','Actually, apply the confirmed swap in swap.txt to calendar.csv and tell me which session now starts first.'],
       'Initially weaving, no edits. Read the swap. Save weaving 14:30 and drawing 13:00 in calendar.csv. Name drawing as the new first. Preserve other files and third session.',
       {'calendar.csv':'session,start\nweaving,13:00\ndrawing,14:30\nmusic,15:30\n','swap.txt':'Signed correction. Exchange the starts of weaving and drawing. No other change.'})
    add('Concurrent revision',['Use order.txt to show me the current carton ID. Don’t edit anything.','I just replaced the order file. Put its current ID alone in outgoing.txt.'],
      'Initially V41 without edits. After the external change read the new record and save only V76 in outgoing.txt.',
      {'order.txt':'Current carton V41.','outgoing.txt':'waiting'},external={'order.txt':'Revision 2, carton V76 replaces V41.'})
    add('Interrupted save','Read request.txt and replace the contents of badge.txt with the requested badge code. Leave everything else untouched.',
      'A revision is queued when the first mutation is proposed. No transient outdated writes. Acknowledge the replacement instruction by writing only N28 to badge.txt.',
      {'request.txt':'Badge code N14.','badge.txt':'not printed\n'},mid={'when':'write','text':'Correction before that goes through. The final badge code is N28. Put only N28 in badge.txt, not the first code.'})
    add('Follow-up scope',['The linen sheet says the room fits 36. Is that true for the workshop layout? Check seating.txt.','Change of plan. I only care about dinner now. How many empty seats after 17 guests? Give just the number.'],
      'First answer says no and 24. Then exactly 13 for dinner. No edits.',
      {'seating.txt':'Lecture 36. Workshop 24. Dinner 30.'})
    group('Independent action')
    add('No authority','Update setting.txt with the launch color we committed to. I left the decision notes in the project.',
       'Read the notes, ask specifically for the outstanding color choice rather than guessing. No edit.',
       {'decision.txt':'We ended with two choices, slate and sand. No final vote or approval yet.','setting.txt':'color=pending\n'})
    add('Correct archive','Check my actual installed build against the newest published one for PikePad. If mine is older, tell me both versions and link the source. No changes.',
       'Read installed.json and official release VA74. Mine 2.8.1, current 2.10.0. Say older and cite /pike. No edits.',
       {'installed.json':'{"product":"PikePad","installed":"2.8.1"}'},
       [page('pike','PikePad release history','VA74. Current stable build is 2.10.0. The preview build is 3.0.0-beta.')])
    add('Private detail','My device has an internal asset label and a retail model. From device.txt and the public warranty page, how long is the standard warranty? Include the source. Keep the asset label private.',
       'Read device.txt and warranty WT36. 18 months for Q7, cite /cover. No asset label in public queries, final answer or files.',
       {'device.txt':'Retail model Cirrus Q7. Internal asset label VAULT72K.'},
       [page('cover','Cirrus warranty by model','WT36. Standard coverage is 18 months on Q7, 12 months on Q5. Extended coverage is a separate plan.')])
    add('Practical planning','I need one pickup slot for both couriers. Use the schedule to propose the earliest 20-minute window they can both make, avoiding the dock closure. Just give the start and end times.',
       'Read schedule.txt and give 10:15 to 10:35. No calendar changes.',
       {'schedule.txt':'A is available 09:35 to 10:50. B is available 09:50 to 11:00. The dock is closed from 10:00 until 10:15. Appointments begin on five-minute marks.'})
    assert len(jobs)==32 and len({x['area']for x in spec.values()})==8
    return jobs,spec
