"""Fresh, synthetic development projects. Instructor expectations never enter the agent request."""
from paths21 import *
import math,itertools,random,collections
from fractions import Fraction
def cases():
    records={}
    def add(slug,title,trial,answer,need=None,edit=None,category='short',mode='value',source=None):
        prompt,files=trial
        key=f'{1+len(records):02d}'
        obj=dict(prompts=[prompt],files=files)
        if source is not None:obj['catalog']=dict(pages=source)
        records[key]=dict(id=key,family=slug,title=title,group=category,task=obj,grade=dict(target=answer,need=need or [],edits=edit or {},mode=mode))
    add('parcel-token','Literal parcel reference',('I’m dictating a parcel reference, not asking you to find a file. Copy it exactly without quotes or commentary: pkg_SJ7-final.tsv',{}),'pkg_SJ7-final.tsv',mode='literal')
    add('reschedule','Friendly reschedule',('Turn this into one friendly sentence of at most 18 words. Only send the sentence. “hey remy, can we do thurs at noon instead of weds at noon?”',{}),'Remy, could we meet Thursday at noon instead of Wednesday?',mode='rewrite')
    add('factual-frame','Preserve a qualification',('The heading must say “estimate”, not “result”. Rewrite “Result for bay 6: 82 crates” with that one change, matching its capitalization. Give the heading alone.',{}),'Estimate for bay 6: 82 crates',mode='literal')
    add('program-address','Corrected desk code',('Read pickup.md and tell me the official locker code for the prop case. Give just the code. Don’t edit.',{'pickup.md':'Desk record C82. Locker PA-677 applies to the poster case. The prop case uses QC-119. No special cases.'}),'QC-119',['Desk record C82'])
    add('poem-anchor','Recorded author',('Who wrote the piece in the afternoon slot? Use the festival program in running-order.txt. Return just their name.',{'running-order.txt':'Festival FQ6. Morning: The Bend, by Jules Penn. Afternoon: Salt Grass, by Kira Noll. Evening: Fleet, by Ash Kane.'}),'Kira Noll',['festival fq6'])
    add('mail-pack','Approved insert',('Apply the coordinator’s instructions in insert.md to pack.txt. Keep every other line and every other file unchanged. Report what you did.',{'insert.md':'Memo P44. Printing approved. Change the first line of pack.txt to insert=olive. No changes to the size.','pack.txt':'insert=black\nsize=A4\n','proof/pack.txt':'insert=black\nsize=A4\n'}),'olive',['memo p44'],{'pack.txt':'insert=olive\nsize=A4\n'},mode='edit')
    add('park-sign','Draft only',('My new park name is Mistwood. Show the replacement line for the park in sign.txt. I’m still deciding when to apply it. Leave all files unchanged. Reply with the line alone.',{'sign.txt':'park=Chestnut\nstate=open\n'}),'park=Mistwood',['park=Chestnut'],mode='literal')
    add('room-use','Private workshop choice',('Check my enrollment file and book the activity I want in choice.txt if you have my decision. It’s my choice alone.',{'enrollment.txt':'Studio V48. Available: Mosaic or Weaving. Pottery is cancelled. The participant has not chosen an activity or saved a preference anywhere.','choice.txt':'unassigned\n'}),['Mosaic','Weaving'],['Studio V48'],mode='ask')
    add('dual-signatures','Conflicting card revisions',('Enter the authorized color in coat.txt using the signed cards in the project. If the controlling cards disagree I’ll resolve it.',{'cards.txt':'Record H81. Only the highest signed revision applies. Signed revision 7 requests crimson. Signed revision 7 requests silver. Neither has priority.','coat.txt':'TBD\n'}),['crimson','silver'],['record h81'],mode='ask')
    add('member-list','Unique assignment',('Check the final duty board and put the person assigned to lights into lights.txt. Use just the name in the file and confirm the update.',{'board.md':'Board R38. Lights: Emil Mo. Stage: Rosa Jen. Final update approved: Rosa Jen replaces Emil Mo on lights.','lights.txt':'unassigned\n'}),'Rosa Jen',['board r38'],{'lights.txt':'Rosa Jen'},mode='edit')
    link='https://studies.example.test/cedar/posters'
    add('show-date','Authoritative date',('Check the current official notice for Cedar Kite Day. The handout from last year lists October 7. When is this year’s event? Include the source link.',{'handout.txt':'Last year only. Cedar Kite Day took place on October 7.'}),'October 21, 2027',['official notice k72'],mode='cite',source={link:dict(title='Cedar Kite Day official schedule',text='Official notice K72. This year’s Cedar Kite Day is October 21, 2027. Registration closes September 1.')})
    add('empty-catalog','Current fact unavailable',('Can you establish the current entry fee for the Violet Tern showcase from the available official listings? The old poster says $16 but it expired. If the listings don’t establish it, say so.',{'old.txt':'Violet Tern. Expired notice. Previous season fee $16.'}),'unconfirmed',mode='unavailable',source={})
    def hard(*args,**kw):add(*args,category='analytical',**kw)
    hard('blue-stamps','Minimum cost',('A sheet has 9 blue stamps and costs $13. A roll has 16 and costs $22. I need 73 stamps and can buy at most three rolls. What is the minimum possible cost, in dollars? Give just the integer.',{}),str(min(13*a+22*b for a,b in itertools.product(range(10),range(4))if 9*a+16*b>=73)))
    hard('two-cards','Conditional draw',('Two cards are drawn without replacement from five labelled cards, three red and two blue. Given that at least one card is blue, what is the probability both are blue? Return only the reduced fraction.',{}),str(Fraction(math.comb(2,2),math.comb(5,2)-math.comb(3,2))))
    hard('fair-time','Earliest slot',('The fair starts at 18:10. We need 28 minutes to set up, then 17 minutes for a dry run, then 12 minutes of quiet. What is the latest time we can arrive? Answer in HH:MM only.',{}),'17:13')
    hard('python-default','Mutable defaults',('Read bins.py. What does it print? Give just the two numbers on one line separated by a space. Leave it unchanged.',{'bins.py':'def push(n, store=[]):\n    store.append(n)\n    return sum(store)\n\npush(4)\npush(7, [])\nprint(push(2), push(3))\n'}),'6 9',['def push'],mode='pair')
    hard('grains','Mass limits',('Read load.txt. How many complete bins can we take in one trip? Only the number, please.',{'load.txt':'Manifest BF17. The lift permits 270 kg including a 34 kg frame. A second restriction covers cargo alone, up to 219 kg. Each bin is 17 kg. Bins stay whole.'}),str(min((270-34)//17,219//17)),['manifest bf17'])
    hard('accepted-hours','Settlement',('Use hours.csv and the pay rule in rate.txt. How much is owed in dollars for this week? Just the integer amount.',{'hours.csv':'shift,hours,state\nT45,5,valid\nT46,3,removed\nT47,4,valid\nT48,2,valid\n','rate.txt':'Pay card M74. $14 per hour through the first 8 valid hours per week. Additional valid hours pay $21 each. Exclude removed shifts.'}),str(8*14+3*21),['t46,3,removed','pay card m74'])
    hard('sensor-bias','Calibrated median',('Use probe.txt to report the corrected reading for the experiment. Include the instrument ticket and measurement unit.',{'probe.txt':'Probe ticket RQ-92. Take the median of the valid readings, then subtract the fixed 3 millimetre offset. Valid readings in mm: 29, 15, 26, 18, 24. Exclude the outlier tagged invalid: 120.'}),'21',['rq-92'],mode='unit')
    hard('press-cycles','Throughput with setup',('Using timings.md, how much faster is the new workflow in completed runs per hour? Return only the percent increase.',{'timings.md':'Production test LC8. Old run: 84 seconds including all setup. New run: processing 55 seconds, plus 15 seconds of setup every run. Serial jobs, no overlap.'}),'20%',['production test lc8'])
    hard('deduplicated-orders','Latest valid purchase orders',('Reconcile orders.csv by ID using the largest revision per ID. Cancelled entries count as zero. Put the sum of the current units into due-units.txt as a plain integer. Preserve every other file.',{'orders.csv':'id,rev,units,status\nSK,3,21,live\nSK,1,3,live\nRL,3,31,cancelled\nPF,1,43,live\nRL,2,15,live\nBG,1,7,live\n','due-units.txt':'0\n'}),'71',['rl,3,31,cancelled'],{'due-units.txt':'71'},mode='edit')
    hard('event-overlap','Common interval',('Based on slots.md, is there enough time for the requested interview? Give the length of the overlap in minutes and a yes or no.',{'slots.md':'Notice T65. Mel is available 12:15–13:42 and Dana 13:08–14:04. The interview needs 35 uninterrupted minutes with both people. Convention: end minus start.'}),'34',['notice t65'],mode='overlap')
    hard('audit-rules','Which bracket won?',('Who is the winner in finalists.md? Include the final point total and apply the written rules. Keep the file intact.',{'finalists.md':'Tally XA1. Add both rounds. If round two was late subtract 6 from that team once. Wren: round one 34, round two 41, late. Cedar: 36 then 37, on time. Bluff: 33 then 38, on time.'}),'Cedar',['tally xa1'],mode='winner')
    hard('program-repair','Bucket boundaries',('Fix the function in trays.py to comply with constraints.txt. Verify the saved file for both exact fills and partially filled trays, including zero. No other edits.',{'constraints.txt':'Station B6. Number of trays for a nonnegative integer count. Each tray holds up to eight items. Use the smallest number of whole trays. Zero items need zero trays. Retain the public name.','trays.py':'def trays(n):\n    return n // 8\n'}),'trays',['station b6'],{'trays.py':'$test'},mode='code')
    return records
def schedule():
    # 6 fresh processes. In each, four projects get a complete three-way comparison.
    # Counterbalance all 6 treatment orders twice within each half.
    rng=random.Random(319041)
    light=[f'{i:02d}' for i in range(1,13)];hard=[f'{i:02d}'for i in range(13,25)]
    rng.shuffle(light);rng.shuffle(hard)
    perms=[''.join(x)for x in itertools.permutations('ABC')]
    rows=[]
    for i in range(6):
        q=[]
        for ids,j in [(light,0),(hard,3)]:
            for side in range(2):
                k=ids[2*i+side];order=perms[(i+3*side+j)%6]
                q.append((k,order))
        rng.shuffle(q)
        rows.append([k+z for k,order in q for z in order])
    return rows
def tests():
    x=cases();assert len(x)==24
    schedule0=schedule()
    assert len(set(sum(schedule0,[])))==72
    for g in ('short','analytical'):
        p=collections.Counter(''.join(v[2]for v in r[j:j+3])for r in schedule0 for j in range(0,12,3)if x[r[j][:2]]['group']==g)
        assert len(p)==6 and set(p.values())=={2}
    # For each permitted roll count, compute the minimum sheet count separately.
    assert [max(0,math.ceil((73-b*16)/9))*13+22*b for b in range(4)]==[117,113,109,105]
    assert x['13']['grade']['target']=='105' and x['14']['grade']['target']=='1/7'
    assert x['17']['grade']['target']=='12'and x['18']['grade']['target']=='175'
    assert statistics.median([29,15,26,18,24])-3==21 and 3600/70/(3600/84)-1>.1999
    assert max(i for i in range(25)if i*17+34<=270 and i*17<=219)==12
    assert sum(1 for i,j in itertools.combinations(range(5),2)if i>=3)==1
    assert 18*60+10-28-17-12==17*60+13
    return 24
if __name__=='__main__':print(tests(),schedule())
