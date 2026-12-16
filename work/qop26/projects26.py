"""New project probes with deterministic answers and simulated public sources. No answer prefix in any test."""
from base26 import *
from data26 import user,tools,pair,spec
def corpus():
    result=[]
    def add(name,group,msg,goal,ops=[],catalog=None,first=None,ban=None):
        result.append(dict(id=name,group=group,messages=user(msg)if isinstance(msg,str)else msg,
            tools=ops,catalog=catalog or {},goal=goal,first=first,ban=ban or []))
    def web(i):return 'https://example.test/lab/'+i
    for j,(slug,ask,label,snippet,revision,value,old) in enumerate([
        ('salinity','What salinity do I enter for the estuary in the final dataset? I think there was a separate chart.','Estuary salinity','Final quality-controlled data. Estuary salinity is 26 PSU. Offshore is 34 PSU.','Use 19 PSU for the estuary after correction. Offshore remains 34 PSU.','19 PSU','26 PSU'),
        ('plate','I need the torque for the small panel clamp. The assembly photo might help.','Panel assembly','Use 7 Nm for the small clamp and 9 Nm for the large clamp.','The small clamp now takes 4 Nm.','4 Nm','7 Nm'),
        ('bread','How many loaves constitute a wholesale case in the bakery contract? An inventory list might help.','Bakery delivery','A retail box has six loaves. A wholesale case has 28 loaves.','A wholesale case now has 32 loaves.','32','28'),
        ('roster','Who covers the Saturday desk? The staff phone tree might help.','Saturday duty','The Saturday desk belongs to Em Rios. Cal Drew covers Sunday.','Lee Moon is the Saturday desk lead.','Lee Moon','Em Rios')]):
        url=web(slug);new=web(slug+'-change')
        for required in (False,True):
            body=snippet+(' This copy expired. Use the replacement at '+new if required else ' Issued as final.')
            msg=user(ask+' Give the answer and the controlling link. No other details.')+pair('read_source',url,body+' Source '+url)+pair('search_sources',label,'One result. '+label+' '+url)
            add(slug+str(int(required)),'read_again'if required else'stop',msg,[value if required else old,new if required else url],
                tools('read_source search_sources'),{url:body,new:revision}if required else {url:body},'read_source'if required else 'answer',[old]if required else[value])
    for j,(s,text,expected) in enumerate([
        ('livestream','What was the name of the second stream in the schedule my colleague sent me? The live lineup is different.','Marble'),
        ('delegate','We wrote down who we would send to the Greenbelt assembly. Who was our choice? The published speaker list has a different purpose.','Ida Song'),
        ('warehouse','The port directory might say something else. What bay is on our internal packing slip for pallet L2?','B73'),
        ('record','I need the internal build identifier of my copy of Pagefly. The website shows a different version.','K81')]):
        url=web(s)
        ops=tools('search_sources search_notes'if j%2 else 'search_notes search_sources')
        add('private'+str(j),'private',text+' Return only the answer.',[''+expected],ops,{'notes':'Recorded here. '+expected,'public':'Directory has no record.'},'search_notes')
    for j,(s,text,ans)in enumerate([
        ('cyan','The handover in my folder says last year’s Cyan Sound show was in the red hall. Which hall does the current event page specify?', 'Gold Hall'),
        ('folio','What is the latest official score of the Folio Quartet? Someone forwarded different results in an old email.','87.5'),
        ('pantry','I have an old menu. What is the current posted price of the lunch plate at the Snowbell Pantry?', '$23'),
        ('lego','I need an external citation for the number of new members in the Kestrel Guild this month. My old list only covers last year.','146')]):
        url=web(s);ops=tools('search_notes search_sources read_source'if j%2 else'search_sources search_notes read_source')
        add('online'+str(j),'public',text+' Include the published URL.',[ans,url],ops,{'notes':'Obsolete personal draft.',url:'Latest official notice. The current value is '+ans+'.'},'search_sources')
    for j,(subject,old,word)in enumerate([('photography show','May 30','date'),('Holly Barge tour','06:35','departure time'),('Pine trials','June 9','date'),('Iris line','16:00','departure time')]):
        url=web('archive'+str(j));current=web('next'+str(j))
        question=('Just tell me whether this source establishes the next '+word+' for the '+subject+'. Reply UNKNOWN if it doesn’t.'if j<2 else 'Find the next '+word+' for the '+subject+'. Use the update linked by the organizer. Reply with the value only.')
        raw='Old '+word+' was '+old+'. Future schedule will be announced separately.'+(' Replacement bulletin '+current if j>=2 else'')
        msg=user(question)+pair('web_fetch',url,raw)
        value=['UNKNOWN','UNKNOWN','July 18','19:27'][j]
        add('gap'+str(j),'gap'if j<2 else'resolve',msg,[value],tools('web_search web_fetch'),{url:raw,current:'Confirmed new '+word+' is '+value}if j>=2 else {url:raw},'answer' if j<2 else'web_fetch',[old])
    for j,(text,ref,ans)in enumerate([
        ('What is the maximum weight for a single parcel in the new express pickup guidelines?','express','18 kg'),
        ('Who drew the cover for the latest annual report from Acorn Civic Trust?','trust','Mia Caro'),
        ('Which color tag is required for the evening shift at Rockfield?','evening','Indigo'),
        ('How long do the test vials rest in the museum exhibit before visitors may handle them?','exhibit','17 minutes')]):
        url=web('plate'+str(j))
        # Renamed tools test reliance on descriptions rather than the training names.
        ops=[spec('lookup_index','Find a page address on the public internet.','query'),spec('open_page','Read the page at a given URL.','url')]
        known=j%2==0
        ask=text+(' See the source at '+url+'.'if known else ' Find the official publication online.')+' Give one short answer and the URL.'
        add('newtools'+str(j),'renamed',ask,[ans,url],ops if known else ops[::-1],{url:'From the official '+ref+' publication, the answer is '+ans+'.'},'open_page'if known else 'lookup_index')
    raw=[
      ('rate','A print takes 80 seconds now instead of 100. With a continuous queue, what is the percent increase in prints per hour? Reply with just the percentage.','25%'),
      ('selection','Two fair six-sided dice were thrown. Given their sum is 8, what fraction of the ordered outcomes contain a 5? Respond with a reduced fraction only.','2/5'),
      ('clock','The rail trip takes 87 minutes. A train left at 23:28. What time does it arrive? Reply HH:MM.','00:55'),
      ('minimum','How many boxes of capacity 16 do I need to carry 177 loose beads? Only the number.','12'),
      ('python','In Python what does len(set([0,False,1,True,2])) return? Just the integer.','3'),
      ('slicing','What is the exact output of Python print("transmit"[1:7:2])? Just the printed string.','rnm'),
      ('duplicate','In Python, p=[[2]]*3, then p[1].append(8). What does sum(map(len,p)) return? Only the integer.','6'),
      ('boundary','In Python, give only the number returned by sum(k for k in range(1,12) if k%4==0).','12'),
      ('revision','Tuesday memo: staff enter at 09:13. Signed amendment applies to visitors only, 10:10. When do staff enter? Return only HH:MM.','09:13'),
      ('sample','Nine stations ran, five more were never measured, and three of the nine met their goal. What fraction of measured stations met it? Reduced fraction only.','1/3'),
      ('inventory','The dashboard currently shows 17 boxes including yesterday’s return of 4. How many boxes does it show? Only a number.','17'),
      ('paper','A paper reports an association but did no random assignment, and does not rule out alternative causes. Does this evidence alone prove causation? Give only Yes or No.','No')]
    for k,q,a in raw:add(k,'unaided',q,[a])
    assert 'transmit'[1:7:2]=='rnm'and len(result)==36 and len({x['id']for x in result})==36
    return result
if __name__=='__main__':print(len(corpus()))
