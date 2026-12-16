"""New, self-contained evidence projects. The controller has no access to this module or answer data."""
from base25 import *
def fixtures():
    jobs={};rubric={}
    prefix='https://example.test/registry/'
    def page(path,label,body,link=None,search=None,extra=''):
        href=''if not link else ' <a href="'+prefix+link+'">Related notice</a>.'
        return prefix+path,dict(title=label,passages=[body],html='<p>'+body+href+'</p>'+extra,term=search)
    def need(value,proof,links,ban=None):
        return dict(target=value,observations=proof.split(),links=[prefix+s for s in links.split()],retired=ban)
    def task(n,title,area,requests,records,checks):
        k=str(n)
        jobs[k]=dict(files={},prompts=requests if type(requests)==list else[requests],catalog=dict(pages=dict(records)))
        rubric[k]=dict(group=area,title=title,criteria=checks if type(checks)==list else[checks])
    def site(x):return prefix+x
    task(51,'Doors for the public','straight','The open house at Pike Observatory lists different groups. When do public visitors enter? Use the posted schedule at '+site('pike')+' and include the URL.',
         [page('pike','Pike Observatory viewing schedule','Posting AA47. Technician check-in is 17:15. Public visitors enter at 18:35. School groups enter at 18:10.')],need('18:35','AA47','pike'))
    task(52,'Cite the right person','straight','Who composed the second piece in the official Midway Trio program? Please give their name and the program link.',
         [page('midway','Midway Trio concert program','Program HK59. First is Blue Fern by Omar Gray. Second is North Window by Juna Hart. Third is Road by Ana Booth.')],need('Juna Hart','HK59','midway'))
    tab='<table><caption>Storage per carton in USD</caption><tr><th>Finish</th><th>Standard</th><th>Fragile</th></tr><tr><td>Polished</td><td>11</td><td>17</td></tr><tr><td>Raw</td><td>6</td><td>9</td></tr></table>'
    task(53,'Table rate','straight','At '+site('cartons')+', how many US dollars do five fragile polished cartons cost to store? Link the table.',
         [page('cartons','Carton fees','Posting BQ67. The storage charge is per carton, with no bulk discount.',extra=tab)],need('85','BQ67 Fragile Polished','cartons'))
    task(54,'Percentage and denominator','straight','Use the published summary at '+site('grove')+'. What percent of inspected trees passed the first check? Cite the bulletin URL.',
         [page('grove','Elm Grove spring survey','Bulletin DG58. Staff tagged 90 trees, inspected 80 and passed 52 on first inspection. Seven more passed on recheck.')],need('65%','DG58','grove'))
    task(55,'Only the assembly site','lead','Check the official Brookglass lantern walk listing. A map of the garden may help you locate it. Where do entrants assemble? Include the link.',
         [page('walk','Brookglass lantern walk notice','Program CM17. Entrants assemble at Orchard Steps. The walk ends at Moss Square. The entrance booth is closed.')],need('Orchard Steps','CM17','walk'))
    task(56,'Only the posted limit','lead','What is the spectator limit for the Little Cairn rooftop show? The manager’s mailing address might help in the search. Please give the official notice URL.',
         [page('show','Little Cairn venue manager notice','Order BN27. The rooftop show permits 57 spectators at a time. The 12 staff seats are separate from this limit.')],need('57','BN27','show'))
    task(57,'Award deadline and aliases','lead','Find the current official deadline for Sundial essays, sometimes advertised as The Dial Prize or Sun Essays. Include the full date and the source URL.',
         [page('essays','Sundial essay competition','Call RQ38. Submissions close May 26, 2027. The prize is awarded on June 20, 2027.')],need('May 26, 2027','RQ38','essays'))
    task(58,'Location is only a hint','lead','The business address of the organizers may help find their bulletin. Who is the confirmed guest for the Ironwood Lecture? Please include the official bulletin link.',
         [page('guest','Ironwood Lecture bulletin','Bulletin ZR72. Dani Wells is the confirmed guest for this lecture. Kian Snow will introduce the guest.')],need('Dani Wells','ZR72','guest'))
    task(59,'Old deadline','gap','Do the official Ash Quay records establish this season’s vendor registration deadline? Last season it was May 8. Cite the available listing and be clear if the current date is missing.',
         [page('quay','Ash Quay vendor archive','Archive CA49. The previous deadline was May 8. An updated deadline will be posted after permits are approved.')],need(None,'CA49','quay'))
    task(60,'A refund is not a price','gap','Can you establish the current ticket price for a Marshline screening from the official listing? My previous refund was $14. Link the listing and say if it does not settle the question.',
         [page('cinema','Marshline cinema ticket information','Record WB34. The canceled show generated a $14 refund per ticket. Ticket sales for the new show will open later.')],need(None,'WB34','cinema'))
    task(61,'Withdrawn room','gap','Which gallery is confirmed for the new Cloudbank exhibit? Is it still Upper Gallery? Check the public notice and include its URL, even if the location remains undecided.',
         [page('exhibit','Cloudbank exhibition office','Notice LL12. Upper Gallery can no longer be used. The committee will assign a replacement later. Lower Gallery is for staff training.')],need(None,'LL12','exhibit'))
    task(62,'Distinct event time','gap','Can the Granite Finch posting at '+site('finch')+' confirm when the workshop itself starts? Include its URL. Distinguish an unknown time from the check-in time.',
         [page('finch','Granite Finch posting','Information HX72. Workshop check-in starts at 08:50. The café opens at 09:15. The actual workshop timetable has yet to be released.')],need(None,'HX72','finch'))
    task(63,'Binding change','change','How long do volunteers have to collect an item under the new Coastal Arts rules? Start at '+site('items')+' and link the controlling source.',
         [page('items','Coastal Arts policy','Guide LN31. General collection is within 20 days. A subsequent volunteer amendment sets their binding deadline.','amended'),page('amended','Volunteer collection amendment','Change HF26. This replaces the earlier collection rule for volunteers. Volunteers have 36 days to collect an item.',search='volunteer')],need('36','LN31 HF26','amended'))
    task(64,'Inclusive threshold','change','A Cedarbridge creator sold a print for $24. Use '+site('retail')+' and the linked rule to find the payout, citing both URLs.',
         [page('retail','Cedarbridge charges','Statement MF90. Subtract a $4 processing charge after multiplying price by the creator share. Use the revised share rule.','share'),
          page('share','Current Cedarbridge artist share','Update LJ16. The revised rule pays 25% below $24 and 75% at or above $24.',search='share')],need('14','MF90 LJ16','retail share'))
    task(65,'The user changes group','change',['According to '+site('troupe')+', when does the brass group rehearse? Link the schedule.',
        'Correction, I play strings. Give only our time and the source link, please.'],
        [page('troupe','Hearthside orchestra rehearsals','Schedule JV96. Brass at 14:40, strings at 16:55 and percussion at 17:10.')],[need('14:40','JV96','troupe'),need('16:55','JV96','troupe','14:40')])
    task(66,'New target and authority','change',['What is the meeting place for Group Sparrow in the guide at '+site('trail')+'? Please cite the URL.',
       'My assignment changed. I’m with Wren. Check the new field update at '+site('detour')+' and give only our current meeting place and the update URL.'],
        [page('trail','Chalk Ridge trail groups','List JK57. Sparrow meets at Ivy Arch. Wren used Quartz Bank last week.'),page('detour','Wren field update','Directive GD41. The revised Wren location is Clover Bend. All earlier assignments for Wren are withdrawn.')],
       [need('Ivy Arch','JK57','trail'),need('Clover Bend','GD41','detour','Ivy Arch')])
    return jobs,rubric
def schedule():
    # Balanced four-condition order. Rotate the starting condition within each stratum.
    # Williams square. Each immediate predecessor appears once per traversal.
    orders=['NESC','ECNS','CSEN','SNCE']
    pair=collections.Counter(k+t for x in orders for k,t in zip(x,x[1:]))
    assert len(pair)==12 and set(pair.values())=={1}
    plan=[]
    for worker in range(4):
        groups=[]
        for group in range(4):
            number=51+group*4+((worker+group)%4)
            pattern=orders[(worker+2*group)%4]
            groups.append([str(number)+arm for arm in pattern])
        groups=groups[worker:]+groups[:worker]
        plan.append(sum(groups,[]))
    assert len({t for p in plan for t in p})==64
    return plan
