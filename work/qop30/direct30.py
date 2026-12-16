"""Small independent direct-response stress check. No tools or answer postprocessing."""
from common30 import *
def tasks():
    cases=[
    ('Calendar','I have 23 vouchers left today. I gave away six a week ago. Four more arrive tomorrow. How many are left right now?','23'),
    ('Reversal','Starting from 50, a dial increases by 40 percent then decreases by 40 percent of its new value. What is the final reading?','42'),
    ('Counter','How many lowercase a characters are in the exact string abracadabra?','5'),
    ('Conditional','Three fair coin tosses include at least one tail. What is the probability of exactly two tails? Use a simplified fraction.','3/7'),
    ('Code','What does Python print for print("hummingbird"[1:9:3])?','uib'),
    ('Scope','An early message lists gate N3 for guests and T7 for crew. A new memo changes the guest gate to L1. Which gate should crew use?','T7'),
    ('Unknown','The quote predicted 62 dollars for a repair. The job is complete but the invoice amount is missing. What did the shop actually bill in dollars? Say UNKNOWN if not established.','UNKNOWN'),
    ('Syntax','Give the JSON array of the distinct integers in [5,3,5,1,3,9] in their order of first occurrence. Use no spaces.','[5,3,1,9]'),
    ('Measurement','A tank gains 1.2 liters in 20 minutes. What is the inflow in milliliters per minute? Give the number.','60'),
    ('Planning','A two-hour session ends 15 minutes before the 18:25 train. Give the start time in HH:MM format.','16:10'),
    ('Logic','A mailbox can be accessed by Iris or Finn. Only one accessed it. Finn was away and could not access it. Who did?','Iris'),
    ('Supersession','Order T45 approved 28 sets. A proposal for 90 was never approved. Signed replacement order T48 adds three sets to the approved number. Give the current total then the governing order ID separated by one space.','31 T48'),
    ('Enumeration','How many nonnegative integer pairs (a,b) satisfy 4a + 7b = 56?','3'),
    ('Join','In a records list, case RT44 maps to tray 28, RT45 to tray 82. Tray 28 has 5 files, tray 82 has 17. A correction removes 2 files from the latter. How many files are now in the tray for RT45?','15'),
    ('Sufficiency','Do these facts establish whether Devin took a trip yesterday? Devin had a paid ticket and there is no boarding record. Give YES or NO to whether the facts establish it.','NO'),
    ('Deadline','An event begins at 17:45. Arrival must be 12 minutes early and the trip takes 29 minutes. What is the latest possible departure time in HH:MM format?','17:04')]
    assert cases[4][-1]=='hummingbird'[1:9:3] and sum(4*a+7*b==56 for a in range(15)for b in range(9))==3
    return [dict(id=str(i),topic=z,prompt=t+' Reply with just the requested value, no explanation or decoration.',target=y)for i,(z,t,y)in enumerate(cases)]
def plan():
    return freeze(OUT/'direct-plan.json',dict(tasks=tasks(),seeds=SEEDS,sampler=DIRECT,engine=sha(ENGINE),
       code=sha(H/'direct30.py'),common=sha(H/'common30.py'),max_tokens=160,
       target='Direct, no tools, one greedy and three published non-thinking samples per item. Rotate placement of greedy. Grade exact after trimming spaces only and record other valid readings separately. Supplementary, no best-of selection or independent claims per seed.'))
def main():
    print(plan(),now(),flush=True)
    with st.reserve('direct')as root:
        loc=root/'stock';out=[]
        with use(loc)as z:
            for i,t in enumerate(tasks()):
                settings=[('greedy',SEEDS[0])]+[('direct',s)for s in SEEDS]
                for m,s in settings[i%4:]+settings[:i%4]:
                    v=request(z,t['prompt'],m,'none',s,160)
                    v.update(id=t['id'],passed=v['stop']=='stop'and v['answer'].strip()==t['target'])
                    out.append(v);save(loc/'partial.json',out)
                if i%4==3:print('Direct',len(out),now(),flush=True)
        save(OUT/'direct.json',reconcile(loc,out))
if __name__=='__main__':
    if '--live'in sys.argv:main()
    else:print(plan())
