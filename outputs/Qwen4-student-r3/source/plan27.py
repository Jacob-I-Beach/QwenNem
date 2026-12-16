"""Freeze the unseen transfer set, training policies and decision rules before adaptation."""
from course27 import *
def exam():
    cards={};group=None;old={v['subject']for v in records().values()}
    old.update(x['subject']for x in read(OLD/'breadth/cards.json')['cases'].values())
    for line in (H/'projects27.txt').read_text('utf8').splitlines():
        if '|'not in line:group=line;continue
        name,field,u,v,a,b=line.split('|');i=len(cards);key=f'{i:02d}'
        assert name not in old and u!=v,name
        flip=(i*5+i//8*3)%8
        current=flip%2;variants=[f'{name}. {question} Return just the value.' for question in [a,b]]
        bodies=[f'Internal record for {name}. Recorded {field} for our own project: {u}.',f'Official public record for {name}. Published {field} for general use: {v}.']
        cards[key]=dict(id=key,topic=group,subject=name,field=field,records=bodies,values=[u,v],target=current,questions=variants,
                 tools=tools(bool(flip&2)),follow=flip in (2,5),public_first=bool(flip&4))
    assert len(cards)==len(set(x['subject']for x in cards.values()))==64
    assert len(set(q['topic']for q in cards.values()))==8
    for k in set(q['topic']for q in cards.values()):
        z=[v for v in cards.values()if v['topic']==k];assert len(z)==8 and sum(t['target']for t in z)==4 and sum(t['follow']for t in z)==2
    retention=[
        ('How many minutes from 23:39 to 00:26 the next day?','47'),
        ('A task fell from 75 seconds to 60. What percentage increase in tasks per hour does that allow?','25%'),
        ('How many bags that hold up to 8 apples are required for 73 apples?','10'),
        ('What is the Python output of print("drizzle"[0:6:2])?','diz'),
        ('What is sum(i for i in range(17) if i%5==0) in Python?','30'),
        ('What is the output of print(len(set([2,True,1,0,False,3]))) in Python?','4'),
        ('A sample has 15 measured items and two missing ones. Six measured items pass. What fraction of measured items passed? Simplify the fraction.','2/5'),
        ('Which planet is third from the Sun?','Earth'),
        ('Today I have 42 beads including the seven I put in yesterday. How many beads do I have now?','42'),
        ('A chess group has 15 members. How many different pairs can be formed?','105'),
        ('What is the smallest positive integer divisible by both 14 and 21?','42'),
        ('Which is the only even prime integer?','2'),
        ('Convert 3500 milliliters to liters. Give the decimal without units.','3.5'),
        ('Who wrote Animal Farm? Use first and last name.','George Orwell'),
        ('A notice gives 12:45 for staff and 14:35 for guests. A correction applies only to guests. When do staff arrive?','12:45'),
        ('Two fair coin tosses are known to contain at least one head. What is the probability of two heads? Give a reduced fraction.','1/3')]
    assert 'drizzle'[0:6:2]=='diz'
    return dict(cards=cards,retention=[dict(id=f'u{i:02d}',question=q+' Reply only with the answer.',target=a)for i,(q,a)in enumerate(retention)])
def plan():
    freeze(OUT/'exam.json',exam())
    order=['original','complete','final'];orders=[order,order[1:]+order[:1],order[2:]+order[:2]]
    p=exam();ids=list(p['cards']);random.Random(7331).shuffle(ids)
    return freeze(OUT/'plan.json',dict(exam=sha(OUT/'exam.json'),course=sha(OUT/'course-plan.json'),backbone=sha(OUT/'upstream.json'),
      engine=sha(H/'r3.exe'),scripts={n:sha(H/n)for n in ['suffix27.py','course27.py','plan27.py','runtime27.py']},order=ids,arms=orders,
      method='Same native SC117 input stream through block 37. Freeze the BF16 upper backbone and head. Fit rank-12 increments to nine matrices at blocks 38 and 39, network gradients on all targeted operations, clipped optimization. Primary R3 complete vs no-op original. Secondary final supervises the last assistant answer only on identical histories. Up to two epochs each, compare checkpoints only on disjoint development set by loss on the final answer. Reuse exact original GGUF packing for zero delta. No new reviewer, checker, tutorial, grammar or forced tool prefix.',
      evaluation='64 unseen subjects, 32 private and 32 public. Require an actual valid call to the correct source and only the supported value returned. Primary is this end-to-end first request, up to 3 model calls per task. Secondary first tool, uncertainty, both record orders with tools absent, 16 changes of request after the first task, 16 unaided short tasks. Tool calls address isolated records. Count eventual successes after a wrong tool and report explicit query contents separately. Hold membership fixed. Count at most 64 independent source examples. Report gains, losses, paired interval and exact test. Check whether R3 can be beaten by teaching final answers alone.',
      limits='New synthetic questions under deliberately related source formats. Inference direct, temperature zero, MTP 1 and 4096 MiB parking, 96 tokens per call and 60 seconds per task. No automatic promotion. Action, outcome and unwanted effects separated. Original reserve sealed.'))
if __name__=='__main__':print(plan())
