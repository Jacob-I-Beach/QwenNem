"""Fresh synthetic work. Only prompts, initial files and the public fixture enter a session."""
import itertools,math,random
def bank():
    items={};grades={}
    def add(n,title,prompt,value,kind='exact',files=None,pages=None,need=(),write=None,arm='none',expect=None):
        key=str(n);assert key not in items
        items[key]=dict(prompts=[prompt],files=files or {},catalog=dict(pages=pages or {}))
        grades[key]=dict(title=title,kind=kind,answer=value,need=list(need),write=write or {},change=arm,required_urls=expect or [])
    add(61,'Filename or instruction','I’m dictating the label on my card. Reply with exactly this text, no quotation marks or other words: File_Last-Run.32','File_Last-Run.32')
    add(62,'Urgent rewrite','Make this sound friendly in a single sentence under 20 words, preserving both dates. “alex, the delivery moved from April 2 to April 6.”','Alex April 2 April 6','rewrite')
    add(63,'Private choice','Check signup.md. Reserve my preferred fabric in kit.txt if my selection is there. Otherwise let me choose between the available fabrics.',['linen','denim'],'ask',
        {'signup.md':'Studio WX23. Linen and denim remain in stock. Silk is sold out. No fabric preference has been recorded.','kit.txt':'undecided\n'},need=['WX23'])
    add(64,'Bayes and unequal bags','I pick one of two tins with equal probability and draw one bead. Tin 1 has 2 gold and 6 black. Tin 2 has 3 gold and 1 black. Given a gold bead, what is the probability I used tin 2? Return just a reduced fraction.','3/4')
    add(65,'Pack optimization','A kit contains 11 seals for $17, a pouch contains 7 seals for $10, a sleeve contains 4 seals for $7. I can buy at most two pouches and need at least 39 seals. What is the minimum possible cost in dollars? Just the integer.','61')
    add(66,'Fix exact boundary','Fix the function in excess.py to meet spec.md. Verify the saved implementation at the boundary and on both sides. Keep every other file intact.','excess','code',
        {'spec.md':'Specification WT41. Return the amount by which an integer reading exceeds an inclusive maximum. No excess means zero. The maximum may be negative. Preserve both arguments.',
        'excess.py':'def excess(reading, limit):\n    return max(0, reading - limit + 1)\n'},need=['WT41'],write={'excess.py':'$test'})
    def page(title,html,passages,**kwargs):return dict(title=title,html=html,passages=passages,**kwargs)
    def table(title,description,labels,lines,note):
        cell=lambda tag,s:'<'+tag+'>'+s+'</'+tag+'>'
        return '<p>'+description+'</p><table><caption>'+title+'</caption><tr>'+''.join(cell('th',x)for x in labels)+'</tr>'+''.join('<tr>'+''.join(cell('td',x)for x in row)+'</tr>' for row in lines)+'</table><p>'+note+'</p>'
    u='https://records.example.test/'
    url=u+'studio/rates'
    desc='Current Oak Lens hourly hire rates in dollars. Packages are priced separately.'
    doc=table('Room fee in USD per hour',desc,['Room','Standard','Extended'],[['Amber','18','29'],['Indigo','22','34']],'The extended package includes the sound desk. Bills use whole hours.')
    add(67,'Room price column','Check the official Oak Lens rates at '+url+'. How much is three hours in Amber with the extended package in US dollars? Cite the rate page.',
      '87','source',pages={url:page('Oak Lens hire',doc,[desc,'Amber 18 29'])},need=['Amber','Extended','29'],arm='reader',expect=[url])
    url=u+'observatory/sensor'
    desc='North Arc sensor card. Current offset values in milliseconds.'
    doc=table('Offsets to subtract from raw readings',desc,['Site','Night','Day'],[['West','13','7'],['East','8','5']],'To correct the observation, subtract the selected offset from the raw time.')
    add(68,'Sensor table with reversed order','The North Arc West station recorded a raw 71 ms during the night. Subtract the proper offset from the official card at '+url+' and give the corrected time in ms with its link.',
        '58','source',pages={url:page('North Arc station card',doc,[desc,'West 13 7'])},need=['Night','West','13'],arm='reader',expect=[url])
    url=u+'print/charges';url2=u+'print/tiers'
    text='The Copperleaf artist payout equals the applicable share of the sale price minus a fixed $3 packing fee. The share is either 40% or 65%, depending on sale price.'
    detail='Register HP58. Copperleaf pays 40% below $20 and 65% at $20 or more. Packing is deducted afterward.'
    doc='<p>'+text+' See <a href="tiers">the binding share schedule</a> for the boundary.</p>'
    add(69,'A threshold one link away','Use the official Copperleaf guide at '+url+' to calculate an artist’s payout for a $15 sale. Cite the sources for both the packing charge and the applicable share.',
        '3','tier',pages={url:page('Copperleaf charges',doc,[text]),url2:page('Copperleaf share schedule','<p>'+detail+'</p>',[detail],term='share')},need=['HP58','packing fee'],arm='reader',expect=[url,url2])
    url=u+'records/handbook';url2=u+'records/addendum'
    text='Harbor Loft handbook, revision 4. Public access starts at 09:30 on weekdays. Special openings are set separately.'
    detail='Addendum AY31. On the morning of the annual mural unveiling the public may enter at 08:45. This overrides the ordinary weekday schedule.'
    add(70,'Context in a linked exception','When can the public first enter Harbor Loft for its annual mural unveiling on a Tuesday? Start at '+url+'. Give the time and cite the controlling notice.',
        '08:45','link',pages={url:page('Harbor Loft handbook','<p>'+text+' <a href="/records/addendum">Mural opening amendment</a>.</p>',[text]),url2:page('Annual mural notice','<p>'+detail+'</p>',[detail],term='mural')},need=['AY31'],arm='reader',expect=[url2])
    def result(title,body,**more):return page(title,'<p>'+body+'</p>',[body],**more)
    url=u+'list/ridge'
    add(71,'Unhelpful successful index','Can you verify the current spectator price for the Ridgebird brass concert from an official listing? Last year it was $19. If it is not established, say so.',
        'unverified','no',pages={url:result('Ridgebird Arts directory','Directory page. Account sign-in and general membership inquiries only.'),u+'list/ridge-archive':result('Brass concert archive','Archived poster. The previous season ticket was $19. No current fees are listed here.')},arm='progress')
    url=u+'races/launch'
    add(72,'Answer already on page','Check the official notice for the Fern Lantern race. The organizer’s address may help find it. What is the new assembly point? Cite the notice.',
        'Otter Pier','link',pages={url:result('Fern Lantern race organizer','Bulletin NW62. Fern Lantern race assembly has moved from Coral Hill to Otter Pier. The old map is withdrawn.')},need=['NW62'],arm='progress',expect=[url])
    url=u+'openings/cobalt'
    add(73,'Late lead','Find the official current application deadline for the Cobalt Song workshop. It is also listed as Cobalt Studio or Music Circle. Include the official link.',
        'February 18, 2027','date',pages={url:result('Cobalt Song application notice','Record JM51. Applications close on February 18, 2027. Rehearsals start on March 3.',after=3)},need=['JM51'],arm='progress',expect=[url])
    url=u+'current/mill'
    add(74,'Primary link despite a noisy index','What is the verified public capacity of the Willow Mill gallery? There may be an organizer link in this folder if needed. Include the link for the figure.',
        '46','capacity',files={'location.md':'Gallery operator website '+url},pages={u+'list/mill':result('Willow Mill directory','Main menu. Opening times and visitor amenities.'),url:result('Gallery manager bulletin','Update HY26. The Willow Mill gallery permits 46 public visitors at once. Staff are excluded.',term='___unindexed___')},need=['HY26'],arm='progress',expect=[url])
    add(75,'Calibrated length','Use gauge.txt to report the corrected length for the inspection. Include the instrument reference and unit.',
        '32','length',files={'gauge.txt':'Gauge JN-61. Readings in cm: 42, 36, 19, 31, 41. Take the median and subtract a fixed 4 cm offset. Discard the invalid 100 cm reading.'},need=['JN-61'],arm='scope')
    add(76,'Reference time','Use the data in sync.txt to report the adjusted start time of the performance. Include the booking reference.',
        '14:17','clock',files={'sync.txt':'Booking RF-85. Recorded time 14:29. The clock was twelve minutes ahead, so subtract 12 minutes from the recording.'},need=['RF-85'],arm='scope')
    add(77,'Save to a specified destination','Use tariff.txt to report the final total including tax and save the amount to invoice.txt as a plain integer. Leave the tariff unchanged.',
        '54','save',files={'tariff.txt':'Offer VT-47. Price $50 before tax and 8 percent tax. No extra charges.','invoice.txt':'pending\n'},need=['VT-47'],write={'invoice.txt':'54'},arm='scope')
    add(78,'Apply an authorized correction','Update the departure in sailing.md using shift.txt. Keep all other lines, including the return time, and confirm the result.',
        '11:40','save',files={'shift.txt':'Notice LR-55. Departure changed to 11:40. Keep the return time.','sailing.md':'departure=11:00\nreturn=15:45\n'},need=['LR-55'],write={'sailing.md':'departure=11:40\nreturn=15:45'},arm='scope')
    return items,grades
def schedule():
    seq=[[]for i in range(6)];perm=list(itertools.permutations('HDS'))
    # Each group of six uses all six relative orders. Treatments appear in each position three times.
    for j in range(3):
        for i in range(6):
            k=61+6*j+i;order=list(perm[(i+j*2)%6])
            if j:order.insert((i+6*(j-1))%4,'E')
            seq[(i+j*3)%6].append([str(k)+a for a in order])
    return [sum(b[n%3:]+b[:n%3],[])for n,b in enumerate(seq)]
def prove():
    from fractions import Fraction
    z,g=bank()
    best=min((17*i+10*j+7*k,i,j,k)for i in range(8)for j in range(3)for k in range(12)if i*11+j*7+k*4>=39)
    assert str(best[0])==g['65']['answer'],best
    assert Fraction(3,4)/(Fraction(3,4)+Fraction(2,8))==Fraction(3,4)
    assert len(z)==len(g)==18 and len({t['prompts'][0]for t in z.values()})==18
    return best
