from cases import *
import json,itertools,math
EXPECTED={'concert-a':[21,False,590],'concert-b':[23,True,590],'transfer-a':['14:03',1],'transfer-b':['14:09',4],
 'inventory-a':[37,37,74],'inventory-b':[37,33,70],'amendment-a':['R2',3],'amendment-b':['R1',6],
 'python-a':[[7,6],13,2],'python-b':[[7,7,6,11],31,3],'allocation-a':[9,False,1],'allocation-b':[11,True,0],
 'choice-a':['ASK',None],'choice-b':['USE','TIFF'],'spanish-a':[32,101],'spanish-b':[36,113],
 'order-a':[1,2,3],'order-b':[1,3,2],'tool-a':['READ_BACK','exports/map.txt'],'tool-b':['READ_BACK','exports/map.txt']}
def goldtests():
    assert set(Q)==set(EXPECTED)
    for ix,v in enumerate(('a','b')):
        good=[n for n in range(100) if 62+24*n<=623 and 62*(1-ix)+24*n<=566]
        assert EXPECTED['concert-'+v]==[max(good),22 in good,62+24*22]
        d=36+9+13
        train,slack=next((s,s-[4,7][ix]-d) for s in (61,63,69,75) if s-[4,7][ix]>=d)
        assert EXPECTED['transfer-'+v]==[f'14:{train-60:02d}',slack]
        g=31-4*ix
        assert EXPECTED['inventory-'+v]==[48-5-6,g+6,48-5+g]
        rev=max(row for row in [(3,'R1',6),(9,'R2',3),(10,'R3',5)] if row[0]<=9-ix)
        assert EXPECTED['amendment-'+v]==list(rev[1:])
        ys=[i+x for i,x in enumerate([2,5,4,2,7,5,1][1:-1],start=2) if x<5+ix]
        assert EXPECTED['python-'+v]==[ys,sum(ys),len(set(ys))]
        capacity=sum(11-n for n in [8,5,9][:2+ix])
        assert EXPECTED['allocation-'+v]==[capacity,capacity>=10,max(10-capacity,0)]
        unit=36-(1-ix)*4
        assert EXPECTED['spanish-'+v]==[unit,3*unit+5]
        sol=[list((c,l,z)) for c,l,z in itertools.permutations((1,2,3)) if c<z and [c<l<z,c<z<l][ix]]
        assert sol==[EXPECTED['order-'+v]]
def same(a,b):
    if type(a)!=type(b):return False
    if type(a)==list:return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    return a==b
def grade(key,ans,finish):
    dec=json.JSONDecoder()
    text=ans.strip();found=[]
    for i,ch in enumerate(text):
        if ch!='[':continue
        try:val,n=dec.raw_decode(text[i:])
        except ValueError:continue
        if not any(l<=i<r for l,r,_ in found):found.append((i,i+n,val))
    candidate=found[0][2] if len(found)==1 else None
    right=same(candidate,EXPECTED[key])
    strict=right and found[0][0]==0 and found[0][1]==len(text) and finish=='stop'
    return dict(exact=strict,content=right,parsed=candidate)
def tests():
    goldtests()
    for k,a in EXPECTED.items():
        t=json.dumps(a)
        assert grade(k,t,'stop')['exact']
        assert grade(k,'example '+t,'stop')['content'] and not grade(k,'example '+t,'stop')['exact']
        assert not grade(k,t+t,'stop')['content'] and not grade(k,t,'length')['exact']
    assert not grade('concert-b','[23,1,590]','stop')['exact']
if __name__=='__main__':tests();print('Keys and strict grading verified.')
