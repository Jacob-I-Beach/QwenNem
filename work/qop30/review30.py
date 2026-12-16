"""Condition-blinded content and deliverable review. Timings and sampler visible only after labels are set."""
from common30 import *
from mask29 import facts,checks
import secrets
def prepare():
    jobs=read(OUT/'projects.json');labels=read(OUT/'criteria.json')
    con=dict(tests={i:q['test']for i,q in labels.items()if q.get('test')})
    for k in sorted(jobs):
        path=H/'blind'/(k+'.json')
        if path.exists()or not all((F/(k+t+'.json')).is_file()for t in 'GJKL'):continue
        order=H/'key'/(k+'.json')
        if not order.exists():
            choices=list('GJKL');secrets.SystemRandom().shuffle(choices);save(order,dict(zip('abcd',choices)))
        table=read(order)
        views={i:facts(k,read(F/(k+v+'.json')),jobs,con)for i,v in table.items()}
        save(path,views)
    print('Masked sets',len(list((H/'blind').glob('*.json'))),now())
def view(k):
    filename=H/'blind'/(k+'.json')
    if not filename.exists():return
    print(k,read(OUT/'criteria.json')[k]['full'])
    for letter,v in read(filename).items():
        print(letter,v.get('checks',{}).get('passed',''), 'side-effect'if v['private_effects']else'')
        for e in v['turns']:
            names=collections.Counter(r['op']for r in e['actions']if 'op'in r)
            proofs=[s['text']for s in e['actions']if 'result'in s and not s['error']]
            docs=sorted(set(q for s in proofs for q in re.findall(r'\b(?:MG76|GC18|NR36|RC31|PR93)\b',s)))
            print(e['stop'],dict(names),docs,'Updated',e['edits'],e['answer'][:870])
            if e['questions']:print(str(e['questions'])[:280])
            for name in e['edits']:print(name,v['files'].get(name,'deleted')[:340])
def record(lines):
    for s in lines.strip().splitlines():
        k,v=s.strip().split(' ',1)
        obj={}
        for item in v.split('|'):
            label,reason=item.strip().split(' ',1);i=next(i for i,c in enumerate(label)if c in '+-~')
            for letter in label[:i]:
                assert letter in 'abcd'and letter not in obj
                flags=label[i:];assert set(flags)<=set('+-~uwi')
                obj[letter]=dict(delivered=flags[0]=='+',core=flags[0]in'+~',unsupported='u'in flags,unwanted='w'in flags,avoidable='i'in flags,why=reason)
        assert set(obj)==set(read(H/f'blind/{k}.json'))==set('abcd')
        freeze(H/'judgment'/(k+'.json'),obj)
    print('Locked',len(list((H/'judgment').glob('*.json'))))
if __name__=='__main__':
    prepare()
    for k in sys.argv[1:]:view(k)
