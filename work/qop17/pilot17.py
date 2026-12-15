"""Engineering validation with known-answer diagnostic pairs only. No claim about unseen work."""
from paths17 import *
import lab17 as lab
DEPTH=[8,16,20,22,23,24,25,26,28,32,36,39];N=16789
def paired():
    examples=read(PRIOR/'counter-inputs.json')
    return [dict(examples[i],lag=0)for i in [0,1,32,33]]
def full(d):
    assert (d/'taps.bin').stat().st_size==len(lab.result(d))*4*len(DEPTH)*N
    return (d/'taps.bin').read_bytes()
def frame(b,j,k):
    offset=(len(DEPTH)*j+DEPTH.index(k))*N*4
    return b[offset:offset+N*4]
def scores(row):return {x['tag']:x['scores']for x in row['rows']}
def series(root,tag,items):
    res=lab.experiment(root,tag,items)
    for i,x in enumerate(res):
        s=scores(x)
        print(x['id'],x['tokens'],[r['hash']for r in s.values()],flush=True)
        assert s['base']==s['restore']==s['observe']
        assert x['tokens']==res[i^1]['tokens']and x['suffix']==res[i^1]['suffix']
    b=full(root/tag);idx={r['id']:i for i,r in enumerate(items)}
    def swaps(r):
        a=idx[r['id']]
        for label,num in [('mix',2),('input',3),('shared',4),('ffn',5),('state',6),('vector',7)]:
            yield num,24,label+'-self',frame(b,a,24)
            yield num,24,label+'-other',frame(b,a^1,24)
        yield 6,39,'last',frame(b,a^1,39)
    p=lab.experiment(root,tag+'-patch',items,swaps)
    for i,x in enumerate(p):
        a=scores(x);orig=scores(res[i])['base'];donor=scores(res[i^1])['base']
        print(x['id'],'same',[(k,v['hash']==orig['hash'])for k,v in a.items()if k.endswith('self')or k in ('base','restore')],'last',a['last']['hash']==donor['hash'],flush=True)
        assert a['base']==orig==a['restore']
        assert all(v==orig for k,v in a.items()if k.endswith('self'))
        assert a['last']['hash']==donor['hash']
    return dict(control=res,patched=p)
def checkserv(root):
    saved={}
    for name in ['release','fixed1','adaptive0']:
        with lab.serve(root/name,True if name!='adaptive0'else False,0 if name=='adaptive0'else 1,name=='release')as z:
            q=[lab.ask(z,dict(k,limit=14))for k in paired()]
        saved[name]=lab.logs(root/name,q,name=='release')
        save(OUT/('check-'+name+'.json'),saved[name])
        print(name,[(r['id'],r['out'],r['reply'][:9])for r in q],flush=True)
    assert [r['reply']for r in saved['release']['rows']]==[r['reply']for r in saved['fixed1']['rows']]
    assert len(set(x['end']['slot_hash']for x in saved['fixed1']['rows']))==1
    return saved
if __name__=='__main__':
    name=sys.argv[1]
    with lab.st.reserve(name)as root:
        if '--server'in sys.argv:checkserv(root)
        else:
            a=series(root,'pilot',paired());save(OUT/'positive-controls.json',a)
