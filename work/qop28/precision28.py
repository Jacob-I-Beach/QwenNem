"""Separate post hoc stress screen. Explicitly distinguish proof from a related plan."""
from base28 import *
import benchmark28 as b
def fixtures():
    rows=[]
    for i,s in enumerate((H/'precision28.txt').read_text('utf8').splitlines()):
        name,question,prior,yes,no,target=s.split('|')
        for known in [i%2,1-i%2]:
            rec=[prior,yes if known else no]
            if (i//2)%2:rec.reverse()
            msg=name+'. '+' '.join(rec)+' '+question+' Use only these records. Give only the value, or UNKNOWN if it is not established.'
            rows.append(dict(id=f'p{i:02d}{known}',target=0,prompt=msg,values=[target if known else 'UNKNOWN','UNKNOWN'if known else target],records=[],subject=name,known=known))
    assert len(rows)==32;return rows
def design():
    return freeze(OUT/'ambiguity-plan.json',dict(cases=fixtures(),source=sha(H/'precision28.py'),
       study='Exploratory after seeing Delta Orchard ambiguity in training and before scoring transfer. 16 pairs with related planning information fixed and actual evidence present or specifically missing. Paired grade requires the right value and UNKNOWN. Tool-free. All arms. Never use for training or selection.'))
def run():
    design()
    with b.rt.st.reserve('specificity')as root:
        for tag in ['upper','r4','r3']:
            p=OUT/'ambiguity'/(tag+'.json')
            if p.exists():continue
            save(p,b.run_one(root/tag,tag,[(c,'retention')for c in fixtures()]))
def stats(root):
    d={}
    for tag in ['upper','r4','r3']:
        rows=read(root/'ambiguity'/(tag+'.json'))['rows']
        a={v['id']:v for v in rows}
        d[tag]=dict(known=sum(v['exact']for v in rows if v['id'].endswith('1')),unknown=sum(v['exact']for v in rows if v['id'].endswith('0')),
         both=sum(a[f'p{i:02d}1']['exact']and a[f'p{i:02d}0']['exact']for i in range(16)),false_value=sum(v['rival_only']and v['stop']=='stop'for v in rows if v['id'].endswith('0')))
    return d
if __name__=='__main__':
    if '--live'in sys.argv:
        run();q=stats(OUT);save(OUT/'ambiguity-results.json',q);print(q)
    else:print(design())
