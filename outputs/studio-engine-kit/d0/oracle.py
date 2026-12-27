"""Only run a single bounded read-only statement in a private in-memory database."""
import re,sqlite3
from fractions import Fraction
from itertools import permutations,product,combinations
DATA={
'gallery':(
 ['artists(aid INTEGER PRIMARY KEY,name TEXT)','works(wid INTEGER PRIMARY KEY,aid INTEGER,active INTEGER)','loans(wid INTEGER,returned INTEGER)'],
 [([[(1,'Ada'),(2,'Bo'),(3,'Ada')],[(1,1,1),(2,1,1),(3,2,0),(4,1,1)],[(1,1),(1,1),(2,1),(2,0)]],[(1,2),(2,0),(3,0)]),
  ([[(4,'Al'),(9,'Mae')],[(6,4,1),(3,9,1),(7,9,1)],[(6,0),(7,1)]],[(4,0),(9,2)])],
 'SELECT a.aid,count(wid) FROM artists a LEFT JOIN works w ON w.aid=a.aid AND active=1 AND NOT EXISTS (SELECT 1 FROM loans l WHERE l.wid=w.wid AND returned=0) GROUP BY a.aid ORDER BY a.aid'),
'relaylog':(
 ['events(seq INTEGER PRIMARY KEY,runner TEXT,minute INTEGER,score INTEGER)'],
 [([[(1,'May',9,8),(2,'May',9,None),(3,'Ben',5,2),(4,'Ben',4,5),(5,'Zoe',6,0)]],[('Ben',2),('Zoe',0)]),
  ([[(1,'A',11,0),(2,'A',11,-1),(3,'Z',10,0),(4,'C',70,None),(5,'C',23,44)]],[('A',-1),('Z',0)])],
 'SELECT runner,score FROM (SELECT *,row_number() OVER(PARTITION BY runner ORDER BY minute DESC,seq DESC) AS n FROM events) WHERE n=1 AND score IS NOT NULL ORDER BY runner'),
'pantry':(
 ['receipts(id INTEGER PRIMARY KEY,vendor TEXT)','items(id INTEGER,amount INTEGER)','refunds(id INTEGER,amount INTEGER)'],
 [([[(1,'Stone'),(2,'Pine'),(3,'Air'),(4,'Pine')],[(1,20),(1,20),(2,8),(4,12)],[(1,2),(1,7),(4,3)]],[('Air',0),('Pine',17),('Stone',31)]),
  ([[(2,'A'),(3,'Q'),(7,'Z'),(4,'A')],[(2,5),(4,8),(7,1)],[(3,3),(4,4),(4,4)]],[('A',5),('Q',-3),('Z',1)])],
 'SELECT vendor,sum(coalesce((SELECT sum(amount) FROM items i WHERE i.id=r.id),0)-coalesce((SELECT sum(amount) FROM refunds f WHERE f.id=r.id),0)) FROM receipts r GROUP BY vendor ORDER BY vendor'),
'shifts':(
 ['visits(person TEXT NOT NULL,day INTEGER NOT NULL)'],
 [([[('A',8),('A',8),('A',9),('A',10),('A',4),('A',5),('Z',2),('J',15),('J',20)]],[('A',3),('J',1),('Z',1)]),
  ([[('B',2),('B',0),('B',1),('B',-1),('W',0),('W',0),('W',2),('W',3)]],[('B',4),('W',2)])],
 'WITH spans AS (SELECT person,day-row_number() OVER (PARTITION BY person ORDER BY day) AS g FROM (SELECT DISTINCT person,day FROM visits)), runs AS (SELECT person,count(*) AS n FROM spans GROUP BY person,g) SELECT person,max(n) FROM runs GROUP BY person ORDER BY person')
}
def check(slug,stmt):
    schemas,dbs,_=DATA[slug]
    m=re.search(r'^\s*' + chr(96)*3 + r'(?:sqlite|sql)?\s*\n(.*?)' + chr(96)*3 + r'\s*$',stmt,re.I|re.S)
    if m:stmt=m.group(1)
    result=[]
    for data,expected in dbs:
        con=sqlite3.connect(':memory:')
        try:
            for schema,rows in zip(schemas,data):
                con.execute('CREATE TABLE '+schema)
                con.executemany('INSERT INTO '+schema.split('(')[0]+' VALUES ('+','.join('?'*len(rows[0]))+')',rows)
            con.execute('PRAGMA query_only=ON')
            con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,32768)
            con.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,8192)
            def permit(action,a,b,*rest):
                ok=action in (sqlite3.SQLITE_READ,sqlite3.SQLITE_SELECT,sqlite3.SQLITE_RECURSIVE) or (action==sqlite3.SQLITE_FUNCTION and str(b).lower() in 'row_number max sum count coalesce ifnull rank dense_rank min lag lead iif abs total cast nullif'.split())
                return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY
            con.set_authorizer(permit)
            fuel=[300]
            def stop():fuel[0]-=1;return fuel[0]<=0
            con.set_progress_handler(stop,500)
            result.append(con.execute(stmt).fetchmany(len(expected)+2)==expected)
        except sqlite3.Error:result.append(False)
        finally:con.close()
    return result
def tests():
    for k,(_,db,query) in DATA.items():
        assert check(k,query)==[True,True],k
        assert not any(check(k,'SELECT 0'))
        assert not any(check(k,'DELETE FROM visits'))
    # Recount with elementary sample spaces rather than copying the keys.
    slots=[(x,y) for bag in ['GGGGGW','GGWWWW','GGWWWW'] for x,y in permutations(bag,2) if x=='G']
    assert Fraction(sum(y=='G' for x,y in slots),len(slots))==Fraction(8,15)
    announced=[b and (not a or coin) for a,b,coin in product([1,1,1,0],[1,0,0,0],[0,1]) if a or b]
    assert Fraction(sum(announced),len(announced))==Fraction(5,26)
    badges=[x for x in combinations(range(4),2) if min(x)<2]
    assert Fraction(sum(0 in x for x in badges),len(badges))==Fraction(3,5)
    assert Fraction(12,12+21)==Fraction(4,11)
    assert (18*12-7+3)*375==79500 and divmod(428-11-8,17)==(24,1)
if __name__=='__main__':tests();print('SQL and probability controls passed')
