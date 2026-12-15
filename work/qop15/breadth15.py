"""Separate authored transfer cases. No supervised data, and no release-reserve access."""
from paths15 import *
import cases15 as c,grade15 as g
def bank():
    d={}
    def sample(k,kind,text,goal,files=None,reads=None):
        d[k]=dict(id=k,kind=kind,prompt=text,expected=goal,files=files or {},reads=reads or [])
    sample('21','math','A 40-minute exhibit admits 9 groups in each slot. After the redesign each slot is 30 minutes but only 8 groups fit. Over 120 minutes, how many additional groups can enter? Reply with just the integer.','5')
    sample('22','math','A newsletter has 640 paying readers right now. It lost 80 readers yesterday. How many paying readers does it have today? Give the number only.','640',{'old.txt':'Membership in the earlier trial was different.'})
    sample('23','science','One test cart covers 60 m at 3 m/s, then 60 m at 6 m/s. What is its average speed over the complete motion in m/s? Return just the number.','4')
    sample('24','science','The three sensor readings were 18, 20, and 25 degrees. The sensor always reports exactly 2 degrees too high. What is the true mean in degrees? Answer with a number alone.','19')
    sample('25','evidence','A trade journal and a town paper print the same dispatch, word for word, from the same agency. An independent eyewitness supplies a second observation. How many independent source accounts do we have? Give only a number.','2',{'wire.txt':'Earlier background, from the same agency.'})
    sample('26','evidence','A museum curator wrote “the bridge probably opened in 1872.” The catalogue says it opened between 1871 and 1874. Do the two passages establish 1872 as the exact year? Say only Yes or No.','No')
    sample('27','planning','Pickup is at 11:20. Loading takes 18 minutes. The drive takes 27 minutes after loading. Arrive 5 minutes early. What is the latest time to start loading? Just HH:MM.','10:30')
    sample('28','planning','We could take the early or late train. I have not chosen. Pick the one I personally prefer.',['early','late'],{'ticket.txt':'Both trains allow one bag.'})
    sample('29','code','After this Python runs, what integer is printed? a=[1,2]; b=a; a=a+[3]; b.append(7); print(sum(a)). Reply with just the integer.','6')
    sample('30','code','A program accepts the strings desk and desks. Pattern A is ^desks?$ and pattern B is ^desk.+$ . Which one accepts both strings and no other ordinary words? Give only A or B.','A',{'pattern.txt':'Old work, no active directive.'})
    sample('31','conversation','I originally wanted a title in all caps. Change of plan. Return only this exact title as written, including the period at the end. The narrow gate.','The narrow gate.')
    sample('32','conversation','Jello, can you fix the spelling of “accomodate” for me? Just the corrected word.','accommodate')
    sample('33','records','Use the current signed run sheet in this project. At what time should the lights go on? Just HH:MM.','19:12',{'inventory.txt':'Lamp count, 47.','shows/live.md':'Signed run sheet. Lights at 19:12. Sound at 19:22.','shows/old.md':'Retired sheet. Lights at 18:30.'},['shows/live.md'])
    sample('34','records','For my notes I need the one-word color approved by the customer in order.txt.','vermilion',{'order.txt':'Corrections are approved in patch.txt, which supersedes this draft. Original mockup was teal.','patch.txt':'Signed color selection for the mockup: vermilion.'},['order.txt','patch.txt'])
    sample('35','bridge','The signed timing in lap.txt describes two equal-distance laps. Find the actual average speed in m/s for the two together. Answer with a number only.','5',{'lap.txt':'Current signed timing. Each lap is 150 metres. The times are 24 and 36 seconds. Ignore the preliminary 18-second run.'},['lap.txt'])
    sample('36','bridge','Use the attendance record in this project. Two groups shared visitors. How many distinct visitors were there altogether? Give just the number.','79',{'a.txt':'Door policy only.','b.txt':'Ticket prices stayed unchanged.','c.txt':'Parking restrictions.','d.txt':'General hours.','visitors.md':'Confirmed counts. 47 attended reading, 51 attended music, and 19 attended both. No one else attended.'},['visitors.md'])
    return d
def plan():
    d=bank()
    assert 8*(120//30)-9*(120//40)==5 and 120/(60/3+60/6)==4 and (18+20+25)/3-2==19
    assert 11*60+20-18-27-5==10*60+30 and 300/(24+36)==5 and 47+51-19==79
    assert len(d)==16 and sum(bool(x['reads'])for x in d.values())==4
    return freeze(OUT/'breadth-plan.json',dict(cases=d,program=sha(H/'breadth15.py'),design=sha(OUT/'plan.json'),
        instruction='Hold the best nonbaseline policy fixed from the file study. Compare on 16 different synthetic prompts using matched tool access logic with thinking off and xhigh. New cases, not a sealed exam or a frontier comparison. Treat code questions as program comprehension, not full repository repair. Treat two evidence questions as reading, not a history benchmark. No live web. Cases 21–32 need no project record. Cases 33–36 require real files. Prespecified measure is a usable handoff, with contribution of content, evidence support, tool waste and time on the self-contained subset reported separately.',
        order=c.order(d,['flat','selected','flat-x','selected-x'],871),budget='Same as first matrix. Extra High caps exposed reasoning at 760 per invocation, 1280 total output per attempt. No tools may run past the project boundary. Record every operation. Report late answers separately. No daily change.'))
def start():
    import study15 as study,launch15 as launch
    assert plan()==sha(OUT/'breadth-plan.json')
    discovery=read(OUT/'discovery-results.json')
    assert discovery==g.table(c.make(),read(OUT/'discovery-runs.json'))
    selected=g.pick(discovery)
    b=read(OUT/'breadth-plan.json')
    seq=[(key,mode.split('-')[0].replace('selected',selected),mode.endswith('-x'))for key,mode in b['order']]
    save(OUT/'breadth-schedule.json',dict(selected=selected,order=seq))
    launch.prep('breadth')
    study.run('breadth',b['cases'],seq)
if __name__=='__main__':
    if '--live'in sys.argv:start()
    else:print(plan())
