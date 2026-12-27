"""Offline D2 validators. No generated Python; execute bounded, read-only SQLite only."""
import sqlite3,itertools,re,random
from collections import defaultdict
SCHEMAS={
 'studio':['bookings(bid INTEGER PRIMARY KEY,troupe TEXT)','invoices(bid INTEGER,cents INTEGER)','credits(bid INTEGER,cents INTEGER)'],
 'craft':['groupset(gid INTEGER PRIMARY KEY,district TEXT)','events(gid INTEGER,artisan TEXT,status TEXT)'],
 'power':['Readings(sensor TEXT,seq INTEGER PRIMARY KEY,hr INTEGER)']}
def data(f,n):
    rng=random.Random(911+n)
    ids=[(8,'W'),(5,'W'),(1,'B'),(3,'H'),(2,'H'),(6,'K')]
    if f=='studio':
        return [ids,[(5,12),(5,12),(8,7),(1,9),(1,40)]+[(rng.choice([5,1,2,8]),rng.randint(1,55)) for _ in range(4*n)],
                [(5,8),(8,2),(1,2),(1,2),(2,17)]+[(rng.choice([3,1,5]),rng.randint(1,12))for _ in range(n)]]
    if f=='craft':
        return [ids,[(5,'Max','IN'),(5,'Max','IN'),(8,'Max','IN'),(1,'Max','IN'),(8,'Jo','OUT'),(3,None,'IN'),(2,'Ada','OUT')]+[(rng.choice([5,1,2,3]),rng.choice(['An','Max','Jo']),rng.choice(['IN','OUT'])) for _ in range(5*n)]]
    xs=[('D',3),('D',3),('D',4),('D',5),('D',9),('F',-4),('F',2),('J',2),('J',2),('T',20),('T',21)]+[(rng.choice(['T','D','F']),rng.randint(-6,8))for _ in range(n*2)]
    rng.shuffle(xs)
    return [[(name,i,hr)for i,(name,hr) in enumerate(xs,1)]]
def answers(f,i,items):
    if f=='power':
        r={}
        for s in {a for a,_,_ in items[0]}:
            hrs={h for a,_,h in items[0]if a==s}
            starts=[h for h in hrs if h-1 not in hrs]
            lengths=[]
            for t in starts:
                j=1
                while t+j in hrs:j+=1
                lengths.append(j)
            r[s]=max(lengths) if i else len(starts)
    else:
        by_group=(f=='studio')==bool(i)
        lookup={k:g if by_group else k for k,g in items[0]}
        r={k:0 for k in lookup.values()}
        if f=='studio':
            for sign,rows in [(1,items[1]),(-1,items[2])]:
                for key,val in rows:r[lookup[key]]+=sign*val
        else:
            seen=defaultdict(set)
            for key,name,tag in items[1]:
                if tag=='IN'and name is not None:seen[lookup[key]].add(name)
            r.update({k:len(v)for k,v in seen.items()})
    return sorted(r.items())
def query(f,i,text,n):
    code=text.strip()
    match=re.fullmatch(chr(96)*3+r'(?:sqlite|sql)?\s*\n(.*?)'+chr(96)*3,code,re.S|re.I)
    if match:code=match[1].strip()
    con=sqlite3.connect(':memory:')
    try:
        v=data(f,n)
        for s,rows in zip(SCHEMAS[f],v):
            con.execute('CREATE TABLE '+s)
            con.executemany('INSERT INTO '+s.split('(')[0]+' VALUES ('+','.join('?'*len(rows[0]))+')',rows)
        con.execute('PRAGMA query_only=ON')
        con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,32768)
        con.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,15000)
        def auth(op,a,b,*_):
            ok=op in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ,sqlite3.SQLITE_RECURSIVE) or (op==sqlite3.SQLITE_FUNCTION and str(b).lower()in 'iif nullif ifnull coalesce abs max min total sum count lag lead row_number dense_rank rank first_value last_value'.split())
            return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY
        con.set_authorizer(auth)
        steps=iter(range(320))
        con.set_progress_handler(lambda:next(steps,-1)<0,1000)
        target=answers(f,i,v);actual=con.execute(code).fetchmany(len(target)+2)
        return dict(ok=actual==target,expected=target,observed=actual if len(str(actual))<420 else 'oversized')
    except sqlite3.Error as e:return dict(ok=False,error=str(e)[:145])
    finally:con.close()
def suite(k,text):return [query(k[:-1],int(k[-1]),text,j)for j in range(6)]
def reference(k):
    f,i=k[:-1],int(k[-1])
    if f=='power':
        metric='max(m)' if i else 'count(*)'
        return f'WITH d AS (SELECT DISTINCT sensor,hr FROM readings),g AS (SELECT sensor,hr-row_number() OVER (PARTITION BY sensor ORDER BY hr) AS h FROM d), r AS(SELECT sensor,h,count(*) AS m FROM g GROUP BY sensor,h) SELECT sensor,{metric} FROM r GROUP BY 1 ORDER BY 1'
    if f=='craft':
        first='gid'if i else'district'
        return f"SELECT {first},count(distinct case when status='IN' then artisan end) FROM groupset LEFT JOIN events USING(gid) GROUP BY 1 ORDER BY 1"
    return 'SELECT '+('troupe'if i else'bid')+',sum(coalesce((SELECT SUM(cents) FROM invoices i WHERE i.bid=b.bid),0)-coalesce((SELECT SUM(cents) FROM credits c WHERE c.bid=b.bid),0)) FROM bookings b GROUP BY 1 ORDER BY 1'
def test():
    import projects
    for f in SCHEMAS:
        for n in ('0','1'):
            k=f+n
            assert all(q['ok'] for q in suite(k,reference(k)))
            assert not any(q['ok']for q in suite(k,reference(f+str(1-int(n)))))
            assert not query(f,int(n),'DELETE FROM '+SCHEMAS[f][0].split('(')[0],0)['ok']
    answers=[x['target']for x in projects.spec if x['area']=='Sampling']
    assert answers==['11/20','41/84','5/7','5/11','2/5','4/9']
    for n in (7,6):
        a=[('Hawk',5,11),('Lynx',4,7),('Pika',4,n),('Dove',6,15)]
        results=[(sum(k[2]for k in m),[k[0]for k in m])for r in (1,2)for m in itertools.combinations(a,r)if sum(k[1] for k in m)<=9]
        assert [x[1] for x in results if x[0]==18]==([['Hawk','Lynx'],['Hawk','Pika']]if n==7 else [['Hawk','Lynx']])
        assert max(t[0]for t in results)==18
    for t in ['R','Q']:
        valid=[''.join(s) for s in itertools.permutations('PQRS')if s.index('P')<s.index('R') and s.index('Q')<s.index('R')and s.index(t)<s.index('S')]
        assert all(v[2]=='R' for v in valid)==(t=='R')
    return True
if __name__=='__main__':print(test())
