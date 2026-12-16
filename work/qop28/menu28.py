"""Exploratory tool-menu reversal following the training mix audit. Never fit on these outputs."""
import benchmark28 as b
from base28 import *
from tasks28 import NAMES
def audit():
    source=read(OUT/'training.json')
    actual=read(H/'training.json')
    assert sha(H/'training.json')==source['private_input_hash']
    stats=[]
    for item,meta in zip(actual['rows'],source['rows'],strict=True):
        assert digest(enc(item))==meta['hash']
        if not item['tools']:continue
        order=[t['function']['name']for t in item['tools']]
        assert sorted(order)==sorted(NAMES)
        for m in [v for v in item['messages']if v['role']=='assistant'][meta['omitted']:]:
            for a in m.get('tool_calls')or[]:
                op=a['function']['name']
                stats.append(dict(id=meta['id'],group=meta['group'],kind='operation',name=op,slot=order.index(op)))
        if meta['group']=='tool conflict':
            desired=NAMES[int(meta['id'][2])]
            stats.append(dict(id=meta['id'],group=meta['group'],kind='source',name=desired,slot=order.index(desired)))
    assert sum(z['kind']=='source'and z['slot']==1 for z in stats)==32
    return stats
def plan():
    return freeze(OUT/'menu-plan.json',dict(audit=audit(),script=sha(H/'menu28.py'),primary=sha(OUT/'transfer-lock.json'),
      repeats=[f'{k:02d}'for k in (4,13,18,31,32,41,54,59)],
      purpose='Follow-up after observing menu confounding in training and the first cohort of outcomes. Reverse the declared tool list alone. Reuse 64 exposed subjects in both evidence orders and live acquisition with the same two tools. Repeat eight original-menu subjects in each weight arm as stability controls. Compare job flips, supported answers, and which source each model selects with receipts provided, conditional on the requested source being first or second in the menu. Do not use the study for training or for the primary score.'))
def jobs():
    ex=read(OUT/'test-inputs.json')['subjects'];anchors=read(OUT/'menu-plan.json')['repeats']
    groups=read(OUT/'design.json')['cohorts']
    trials=[]
    for cohort in groups:
        for k in cohort['subjects']:
            c=ex[k];modes=['target-last','target-first']if c['correct_last']else['target-first','target-last']
            for mode in modes+['lookup']:trials.append((dict(c,tools=c['tools'][::-1]),mode))
    trials.extend((ex[k],mode)for k in anchors for mode in ['target-first','target-last','lookup'])
    assert len(trials)==216
    return trials
def live():
    plan()
    with b.rt.st.reserve('menu')as root:
        for tag in ['r4','upper','r3']:
            f=OUT/f'menu/{tag}.json'
            if f.exists():continue
            d=b.run_one(root/tag,tag,jobs());save(f,d)
if __name__=='__main__':
    if '--live'in sys.argv:live()
    else:print(plan())
