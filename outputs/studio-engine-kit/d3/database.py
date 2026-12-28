"""Six held-back SQLite populations per fresh SQL question."""
import itertools,collections,re,random,sqlite3
SCHEMAS={
    'credits':['member(mid INTEGER PRIMARY KEY,club TEXT)','payment(mid INTEGER,amount INTEGER)','charge(mid INTEGER,amount INTEGER)'],
    'trains':['lines(lid INTEGER PRIMARY KEY)','arrivals(lid INTEGER,trip TEXT,minute INTEGER)'],
    'roster':['artist(aid INTEGER PRIMARY KEY,studio TEXT)','spin(aid INTEGER,day INTEGER,plays INTEGER)']}
def data(f,n):
    r=random.Random(34631+n)
    ids=[(17,'White'),(5,'Red'),(9,'Red'),(3,'Navy'),(4,'Navy'),(19,'Black'),(7,'Grey')]
    idx=[9,5,3,17]
    if f=='credits':
        return [ids,[(5,12),(5,12),(9,4),(9,5),(3,6),(17,5)]+[(r.choice(idx),r.randint(1,25)) for _ in range(n*2)],
          [(5,8),(5,9),(9,7),(9,6),(3,6),(4,2)]+[(r.choice(idx),r.randint(1,18))for _ in range(n)]]
    if f=='trains':
        return [[(i,)for i,_ in ids],[(17,'T',6),(17,'T',20),(17,'T',9),(5,'T',5),(5,'T',5),(5,'X',21),(3,'B',20),(3,'B',19),(3,'C',5),(9,'P',26),(9,'Q',27)]+[(r.choice(idx),r.choice('TBXPA'),r.randint(9,30))for _ in range(n*3)]]
    return [ids,[(5,1,4),(5,1,4),(9,1,3),(5,3,9),(5,3,1),(9,3,12),(3,2,10),(17,1,1),(17,2,22)]+[(r.choice(idx),r.randint(-1,4),r.randint(1,7))for _ in range(n*4)]]
def answers(f,i,v):
    if f=='credits':
        bal={k:sum(x for j,x in v[1]if j==k)-sum(x for j,x in v[2]if j==k)for k,_ in v[0]}
        rows=bal if i else {g:sum(bal[t]>0 for t,h in v[0]if h==g) for _,g in v[0]}
    elif f=='trains':
        rows={}
        for k, in v[0]:
            before={p for t,p,n in v[1]if n<20 and k==t}
            after={p for t,p,n in v[1]if n>=20 and k==t}
            rows[k]=len(before-after if i else before&after)
    else:
        by={k:g if i else k for k,g in v[0]}
        daily=collections.Counter()
        for k,d,p in v[1]:daily[by[k],d]+=p
        rows={g:sum(x>=10 for (a,d),x in daily.items() if a==g)for g in by.values()}
    return sorted(rows.items())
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
    if k.startswith('credits'):
        x="""WITH v AS (SELECT mid,club,
          coalesce((SELECT sum(amount) FROM payment WHERE mid=m.mid),0) -
          coalesce((SELECT sum(amount) FROM charge WHERE mid=m.mid),0) AS net FROM member m) """
        return x+("SELECT mid,net FROM v ORDER BY mid"if k[-1]=='1'else"SELECT club,sum(net>0) FROM v GROUP BY club ORDER BY club")
    if k.startswith('trains'):
        op='<'if k[-1]=='1'else'>='
        return f"""WITH v AS (SELECT lid,trip FROM arrivals GROUP BY lid,trip HAVING min(minute)<20 and max(minute){op}20)
            SELECT lid,count(trip) FROM lines LEFT JOIN v USING(lid) GROUP BY lid ORDER BY lid"""
    g='aid'if k[-1]=='0'else'studio'
    return f"""WITH x AS (SELECT {g} AS g,day,sum(plays) AS n FROM artist LEFT JOIN spin USING(aid) GROUP BY {g},day)
               SELECT g,sum(case when n>=10 then 1 else 0 end) FROM x GROUP BY g ORDER BY g"""
def assess(k,answer):
    raw=suite(k,answer)
    single=all(t['ok']for t in raw)
    chunks=re.findall(chr(96)*3+r'(?:sqlite|sql)?\s*\n(.*?)'+chr(96)*3,answer,re.S|re.I)
    core=single
    tests=None
    if not single and len(chunks)==1:
        tests=suite(k,chunks[0])
        core=all(t['ok']for t in tests)
    return dict(delivered=single,core=core,raw=raw,extracted=tests)
def test():
    for fam in SCHEMAS:
        for i in range(2):
            key=fam+str(i);sql=reference(key)
            assert all(t['ok']for t in suite(key,sql)),(key,suite(key,sql)[0])
            assert not any(t['ok']for t in suite(key,reference(fam+str(1-i))))
            assert not any(t['ok']for t in suite(key,sql+'; SELECT 1'))
            text=chr(96)*3+'sql\n'+sql+'\n'+chr(96)*3
            assert assess(key,text)['delivered']
            assert assess(key,text+'\nComment')['core'] and not assess(key,text+'\nComment')['delivered']
    return True
if __name__=='__main__':print('fixtures OK',test())
