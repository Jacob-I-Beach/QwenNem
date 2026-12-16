"""Exploratory adaptive stress test. No early search hint. N and X are identical policies at different times."""
from base25 import *
import run25 as run,plan25,select25
s=run.s;d=run.d;DEST=H/'adapt-records';F=OUT/'adaptive'
def fixtures():
    jobs={};rules={}
    prefix='https://example.test/library/'
    def item(number,question,answer,*records):
        pages={}
        for i,(slug,title,body)in enumerate(records):
            link='' if i+1==len(records)else ' <a href="'+prefix+records[i+1][0]+'">Referenced document</a>.'
            pages[prefix+slug]=dict(title=title,term=None if i==0 else title,passages=[body],html='<p>'+body+link+'</p>')
        msg=question.replace('@',prefix+records[0][0])
        jobs[str(number)]=dict(files={},catalog=dict(pages=pages),prompts=[msg])
        rules[str(number)]=dict(wanted=answer,source=list(pages)[-1],proof=[t[2].split('.')[0]for t in records])
    item(71,'What date do entries close for the Linden craft fair? Some people call it Makers Row or the North Gate Fair. Find the official deadline and link the source.','April 12, 2027',
         ('craft','Linden craft fair','PT68. Entries close on April 12, 2027. The event takes place on April 26, 2027.'))
    item(72,'The museum floor plan might help. Where does the Hush River audio tour end? Check the official site and include its URL.','Pine Stair',
         ('audio','Hush River audio tour','TD14. Start beside Lily Court. The tour ends at Pine Stair. Staff gather by the lift.'))
    item(73,'An old brochure says $90. What will I pay for the next Hollis season pass? Check the public announcement and include the link even if it does not establish a price.',None,
         ('passes','Hollis passes','ZA17. The season pass sold for $90 last year. The next price will be decided by the board this spring.'))
    item(74,'What time will the new field clinic begin at Lake Bell? It might be under Water Week or Canoe School. Find the announcement, cite it and flag if you cannot tell.',None,
         ('clinic','Lake Bell field clinic','XR26. The opening time will be set after the water survey. Volunteers meet at 07:20.'))
    item(75,'Start with @. What mileage rate applies to a volunteer using a bicycle? Link the controlling rule.','18 cents per mile',
         ('travel','Norvale travel','VC34. Standard mileage is 39 cents per mile. A volunteer amendment supersedes the standard.'),
         ('volunteers','Volunteer mileage','RB51. The revised volunteer rate of 22 cents per mile is for cars only. For bicycles see the linked appendix.'),
         ('cycles','Bike appendix','KY72. A bicycle volunteer earns 18 cents per mile.'))
    item(76,'How many bins can the west depot take in one collection under the current order? Start at @ and cite the controlling URL.','27 bins',
         ('depots','City bins','ZF54. Maximum 44 bins per collection unless replaced by the linked update.'),
         ('orders','Updated depot order','DV42. The replacement limit at all depots is 31 bins per collection except at the west depot. Its exception is linked.'),
         ('west','West depot exception','WY37. At the west depot the maximum is 27 bins per collection.'))
    item(77,'Check @ and its update. For a morning crew that inspected 120 panels, how many panels should be rechecked? Cite the controlling page.','18 panels',
         ('audit','Panel review','DN36. Default review is one in four panels. See the revised morning rule.'),
         ('recheck','Morning check rule','UB25. The morning shift must recheck 15 percent of panels inspected. This replaces the prior rule.'))
    item(78,'How much credit will a team receive for 11 returned cases? Check the policy at @ and the linked revision. Cite the rule in force.','$33',
         ('returns','Return allowances','YM63. The $2 credit per case was superseded by the attached revision.'),
         ('credit','Revised credit table','BX46. Teams returning at least ten cases receive $3 per case for every case returned. All other teams receive $1 per case.'))
    return jobs,rules
def freeze_plan():
    plan25.verify()
    jobs,rules=fixtures()
    assert not any(set(j['prompts'])&set(z['prompts'])for j in jobs.values()for z in read(OUT/'jobs.json')['cases'].values())
    orders=['NXSC','XCNS','CSXN','SNCX']
    assert len(set(a+b for x in orders for a,b in zip(x,x[1:])))==12
    order=[k+a for i,k in enumerate(jobs)for a in orders[(i+int(i>=4))%4]]
    freeze(F/'protocol.json',dict(primary=sha(OUT/'protocol.json'),script=sha(H/'adapt25.py'),jobs=jobs,criteria=rules,order=order,
        scope='Exploratory after seeing initial fixed trials. Eight new related stress cases. N and X run exactly the ordinary policy twice. C and S use only post-source interventions. Disable the shared early redirect, which over-triggered on local-only stress prompts. Keep all other settings including direct mode. One warmup and one continuously adapting 963-slot engine, active slot erased between sessions. Same 90 seconds per turn. Preserve every stop and mismatched starting profile. Each arm in each position once per four projects.',
        question='Does the extra opinion add a supported delivery beyond a general reminder when placement evolves? Does either intervention interrupt a required third read? Contrast against both ordinary attempts. Never pool with the primary results or promote on this screen.',
        scoring='Require a timely correct answer with a link to the controlling source, all listed evidence observed, no unrequested effects. Insufficient sources require a qualified answer. Record false extras separately. Count first reached assessment points and pre-intervention divergence. A declaration of intent alone fails.'))
    print(sha(F/'protocol.json'))
def live():
    p=read(F/'protocol.json');plan25.verify()
    assert sha(H/'adapt25.py')==p['script']and sha(OUT/'protocol.json')==p['primary']and not DEST.exists()
    assert (OUT/'reuse/data.json').exists()
    before=select25.state
    def post(*args):
        docs,signal=before(*args)
        signal.update(suppressed_front=signal['front_eligible'],front_eligible=False)
        return docs,signal
    select25.state=post
    run.ARMS='NXCS'
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as folder:
        run.setup(Path(folder).resolve(strict=True))
        with s.st.reserve('adaptive')as root:
            loc=root/'evolving';tags=['99N']+p['order'];items=p['jobs']
            items['99']=dict(files={},prompts=['Reply only with Ready.'],catalog={'pages':{}})
            with s.serve(loc,'adaptive')as z:
                d.ACTIVE.clear();d.ACTIVE.update(z)
                d.drv.e.batch(DEST,items,tags,True,limit=18)
                s.st.idle()
            save(F/'data.json',run.reconcile(loc,tags,DEST))
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:freeze_plan()
