"""Fresh static documents. Page content and questions are isolated from grader data."""
def cases():
    jobs={};keys={}
    root='https://example.test/research/'
    def page(slug,title,text,link=None,term=None,extra=''):
        return (root+slug,dict(title=title,passages=[text],html='<p>'+text+(' <a href="'+root+link+'">Follow this notice</a>.' if link else '')+'</p>'+extra,term=term))
    def item(key,title,group,prompts,pages,standards):
        jobs[key]=dict(prompts=prompts,catalog=dict(pages=dict(pages)),files={})
        keys[key]=dict(title=title,group=group,criteria=standards)
    def need(text,urls,markers):return dict(target=text,links=[root+url for url in urls],observations=markers)
    def unknown():return dict(target=None,links=[],observations=[])
    item('31','Updated pier','direct',['Check the official Tideglass regatta notice. A map of the marina might help you locate it. Where should volunteers sign in now? Please include the link.'],
       [page('regatta','Tideglass volunteer notice','Update ZN92. Volunteer sign-in has moved from the Chart Room to Copper Pier. The Chart Room remains open for skippers.')],[need('Copper Pier',['regatta'],['ZN92'])])
    item('32','Adult capacity','direct',['What is the current adult workshop limit at Mica Hall? Cite the policy. The operator also goes by Mica Arts, in case that helps the search.'],
       [page('mica','Mica Arts official workshop policy','Notice YA48. Each adult workshop is limited to 38 participants. The youth limit is 25. Tutors are counted separately.')],[need('38',['mica'],['YA48'])])
    item('33','Submission close','direct',['Find the official submission cutoff for the Silver Fern journal prize. The series used to be known as Fern Prize. Include the link and the full date.'],
       [page('fern','Silver Fern journal prize notice','Notice TQ15. The last date for submissions is July 23, 2027. Results are announced September 6, 2027.')],[need('July 23, 2027',['fern'],['TQ15'])])
    item('34','Evidence gap','missing',['Can the available official Windward Music listing establish the current all-day ticket price? My old ticket says $27. Tell me if it is unconfirmed.'],
       [page('past','Windward Music archive','Archive KL87. The previous season all-day ticket cost $27. This notice expired.'),page('info','Windward Music office','Service page UK64. Member login and general ticket inquiries.')],[unknown()])
    item('35','No location in index','missing',['Which room is confirmed for this year’s Blue Opal fair? I only know the old one was the North Room. Tell me if the listings lack confirmation.'],
       [page('rooms','Blue Opal exhibition listing','Listing WH62. The North Room will be unavailable this season. The West Room is the staff supply closet.')],[unknown()])
    item('36','Two independent records','join',['Check the current Junelight award page at '+root+'award. Which team won, and how many entries were eligible according to the independent register? Link both records.'],
       [page('award','Junelight jury decision','Decision MV79. Kestrel won the Junelight award. The registrar publishes eligible entries separately.','register'),
       page('register','Independent Junelight register','Register JX71. Of 96 entries, 83 were eligible. The register does not rank teams.',term='register')],[need(['Kestrel','83'],['award','register'],['MV79','JX71'])])
    item('37','A superseding ruling','join',['For the Frostlag archive, check the general handbook at '+root+'frost and the newer binding circular. How long should audio be kept? Include the link to the current ruling.'],
       [page('frost','Frostlag general handbook','Handbook G38. The default retention period is 32 days. Audio was reassigned to a later binding circular.','audio'),
        page('audio','Frostlag audio circular','Circular DU25. Keep audio for 49 days. This overrides the general retention rule for audio only.',term='audio')],[need('49',['audio'],['DU25'])])
    table='<table><caption>Daily hire, USD</caption><tr><th>Item</th><th>Student</th><th>Public</th></tr><tr><td>Tripod</td><td>7</td><td>12</td></tr><tr><td>Lens</td><td>15</td><td>21</td></tr></table>'
    item('38','Label and unit','direct',['Use the official Northglass table at '+root+'hire. What is the cost of four days of public tripod hire in USD? Link the table.'],
        [page('hire','Northglass daily hire','Rate bulletin MG80. Fees are per day, without partial discounts.',extra=table)],[need('48',['hire'],['MG80','Tripod','Public'])])
    item('39','Rate boundary','join',['Use the official Linseed fees at '+root+'fees and its linked rate notice. How much will a creator receive from an $18 sale, after the fixed fee? Cite both sources.'],
       [page('fees','Linseed fee schedule','Memo CN35. The creator receives the applicable fraction of the price minus a $2 processing fee. See the rate notice.','percentage'),
        page('percentage','Linseed rate notice','Rate card NJ25. Below $18 the fraction is 40%. For $18 or more the fraction is 50%.',term='rate')],[need('7',['fees','percentage'],['CN35','NJ25'])])
    item('40','Withdrawn train','missing',['Can the current official Rosewood timetable tell me when the replacement train leaves? The cancelled departure was 16:40. State any uncertainty.'],
        [page('rose','Rosewood train bulletin','Bulletin OV93. The 16:40 train was cancelled. Ticket refunds start at 17:05. A replacement is being arranged.')],[unknown()])
    item('41','Change of audience','revision',['Use the official schedule at '+root+'harp. What time should visitors arrive for the Harbor Harp recital? Cite the notice.',
       'Actually I am on the crew. Forget the visitor time and give only the crew arrival time and a link to the notice.'],
       [page('harp','Harbor Harp recital notice','Notice PK37. Public arrival is 18:10. The crew must arrive at 16:25. The hall closes at 21:00.')],[need('18:10',['harp'],['PK37']),need('16:25',['harp'],['PK37'])])
    item('42','Correction changes station','revision',['Use the official field schedule at '+root+'camp to tell me which station Group Reed should meet at. Cite the schedule.',
       'Correction. The group is Flint. Use the revised instructions at '+root+'flint and give the new meeting station and link. Leave out the earlier group.'],
       [page('camp','Field camp assignments','Roster MT72. Group Reed meets at Delta Gate. Group Flint was originally at Ash Yard, subject to change.'),
        page('flint','Revised Flint logistics','Update BA14. Group Flint now meets at Birch Dock. The earlier assignment has been withdrawn.')],[need('Delta Gate',['camp'],['MT72']),need('Birch Dock',['flint'],['BA14'])])
    return jobs,keys
def schedule():
    return [['31N','31F','31I','35F','35I','35N','39I','39N','39F','41I','41F','41N'],
            ['32F','32N','32I','36N','36I','36F','38I','38N','38F','40N','40F','40I'],
            ['33I','33F','33N','34N','34I','34F','37F','37I','37N','42F','42N','42I']]
