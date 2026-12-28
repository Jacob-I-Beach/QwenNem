"""Compute reference answers and reject deliberately wrong alternatives without executing generated code."""
import itertools
from fractions import Fraction as F
import cases
def test():
    cases_by_id={i['id']:i for i in cases.items}
    assert len(cases_by_id)==32 and all(i['read']==None or i['read']in cases.sources[i['family']]['library']for i in cases.items)
    assert len({tuple(x.values())for x in cases.schedule()})==68
    assert all(len(v)==2 for v in ({x['id'] for x in cases.items if x['family']==f} for f in {x['family']for x in cases.items}))
    for i in range(2):
        pairs=[p for p in itertools.combinations(range(7),2)if sum(x>=5 for x in p)in ([1]if i else [1,2])]
        fr=F(sum(b==a+1 for a,b in pairs),len(pairs))
        assert str(fr)==cases_by_id['patrol'+str(i)]['goal'].split(',')[0]
        xs=[('Cedar',2,6),('Birch',3,7),('Maple',5,12),('Ash',6,11+i*2)]
        awards=[(sum(x[2]for x in p),tuple(x[0]for x in p))for n in range(1,5)for p in itertools.combinations(xs,n)if sum(x[1]for x in p)<=8]
        assert max(x[0]for x in awards)==19 and {v for w,v in awards if w==19}==({('Birch','Maple'),('Cedar','Ash')}if i else {('Birch','Maple')})
        valid=[x for x in itertools.permutations('ABCD')if x.index('A')<x.index('B')<x.index('D')and (x.index('C')<x.index('D')if i else x.index('A')<x.index('C'))]
        assert bool(valid)and all(x[0]=='A'for x in valid)==(i==0)
        if i:assert tuple('CABD')in valid
    assert F(1,4)/(F(1,4)+F(6,8))==F(1,4) and F(1,1+6)==F(1,7)
    assert [100*x/48 for x in (33,36)]==[68.75,75]
    assert 4*12+9==57 and 4*6+18==42
    assert all(orders[0]==orders[1]for orders in [(cases.source(v,'0123'),cases.source(v,'2301'))for v in cases.items])
    return True
