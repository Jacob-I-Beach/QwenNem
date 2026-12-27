"""Compare a single read-only SQLite statement against independent Python reducers."""
import sqlite3, re, itertools, random
from collections import defaultdict
SCHEMAS={
 'routes':['trips(tid INTEGER PRIMARY KEY, carrier TEXT)','tickets(tid INTEGER,cents INTEGER)','reversals(tid INTEGER,cents INTEGER)'],
 'habitats':['sites(sid INTEGER PRIMARY KEY,valley TEXT)','sightings(sid INTEGER,species TEXT,accepted INTEGER)'],
 'attendance':['visits(member TEXT,slot INTEGER)'],
 'revision':['meters(seq INTEGER PRIMARY KEY,section TEXT,unit TEXT,tick INTEGER,volume INTEGER)'],
 'stores':['kiosks(kid INTEGER PRIMARY KEY,region TEXT)','payments(kid INTEGER, clerk TEXT,dollars INTEGER)']}
def population(f,n):
    r=random.Random(715+n)
    parents=[(4,'West'),(7,'East'),(11,'East'),(9,'North'),(15,'West')]
    if f=='routes':
        return [parents,[(7,30),(11,21),(11,21),(4,9),(4,9)]+[(r.choice([7,4,11]),r.randrange(5,51)) for _ in range(n)],[(7,6),(4,1),(4,2),(15,7)]+[(r.choice([7,4,11]),r.randrange(8))for _ in range(n)]]
    if f in ('habitats','stores'):
        z=[(4,'A',1),(4,'A',1),(4,'B',0),(7,'L',0),(11,'A',1),(15,'A',1),(15,'B',1)]
        z.extend([(4,None,1),(7,None,1)]if f=='habitats'else [(11,'F',15),(4,'L',-20)])
        return [parents,z+[(r.choice([4,7,11,15]),r.choice('CDEM'),r.choice([0,1])) for _ in range(n*3)]]
    if f=='attendance':
        z=[('Lin',t)for t in (0,1,1,2,5,9,10)]+[('Sol',4),('Sol',4),('Rev',1),('Rev',12)]
        z+= [(r.choice(['Lin','Rev']),r.randrange(-3,10)) for _ in range(2*n)]
        r.shuffle(z)
        return [z]
    z=[(1,'Bay','e',4,12),(2,'Bay','f',6,9),(3,'Bay','f',6,None),(4,'Peak','h',1,None),(5,'Bay','e',2,80),(6,'West','k',2,15),(7,'West','m',2,15)]
    z+=[(9+i,'West',r.choice(['k','m']),r.randrange(8),r.choice([None,0,12,23])) for i in range(3*n)]
    return [z]
def expect(f,v,db):
    groups={}
    if f=='routes':
        sales=defaultdict(int)
        for i,sgn in [(1,1),(2,-1)]:
            for k,val in db[i]:sales[k]+=sgn*val
        for k,name in db[0]:
            g=k if v else name;groups[g]=groups.get(g,0)+sales[k]
    elif f in ('habitats','stores'):
        level=(v==1)if f=='habitats'else(v==0)
        index={k:name if level else k for k,name in db[0]}
        seen={s:set()for s in index.values()}
        for k,x,flag in db[1]:
            if x is not None and flag>0:seen[index[k]].add(x)
        groups={s:len(b)for s,b in seen.items()}
    elif f=='attendance':
        for name in set(r[0]for r in db[0]):
            runs=[];last=None
            for slot in sorted(set(t for p,t in db[0]if p==name)):
                if last is None or last+1!=slot:runs.append(0)
                runs[-1]+=1;last=slot
            groups[name]=len(runs) if v else max(runs)
    else:
        latest={}
        for seq,name,u,t,x in db[0]:
            if u not in latest or latest[u][:2]<(t,seq):latest[u]=(t,seq,name,x or 0)
        for unit,(_,__,section,x)in latest.items():
            g=unit if v else section;groups[g]=groups.get(g,0)+x
    return sorted(groups.items())
def check(f,v,answer,n):
    stmt=answer.strip()
    m=re.fullmatch(chr(96)*3+r'(?:sql|sqlite)?\s*\n(.*?)'+chr(96)*3,stmt,re.I|re.S)
    if m:stmt=m[1].strip()
    con=sqlite3.connect(':memory:')
    try:
        data=population(f,n)
        for schema,rows in zip(SCHEMAS[f],data):
            con.execute('CREATE TABLE '+schema)
            con.executemany('INSERT INTO '+schema.split('(')[0]+' VALUES ('+','.join('?'*len(rows[0]))+')',rows)
        con.execute('PRAGMA query_only=ON')
        con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,32768)
        con.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,12288)
        def allow(op,a,b,*rest):
            ok=op in (sqlite3.SQLITE_READ,sqlite3.SQLITE_SELECT,sqlite3.SQLITE_RECURSIVE) or (op==sqlite3.SQLITE_FUNCTION and str(b).lower()in 'row_number dense_rank rank lag lead count sum total ifnull coalesce min max first_value last_value iif nullif abs'.split())
            return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY
        con.set_authorizer(allow)
        steps=iter(range(300))
        con.set_progress_handler(lambda:next(steps,-1)<0,1000)
        correct=expect(f,v,data);x=con.execute(stmt).fetchmany(len(correct)+2)
        return dict(ok=x==correct,rows=len(x),expect=len(correct))
    except sqlite3.Error as e:return dict(ok=False,error=str(e)[:90])
    finally:con.close()
def suite(f,v,answer):return [check(f,v,answer,n)for n in range(6)]
def reference(f,v):
    if f=='routes':
        k='tid'if v else 'carrier'
        return f'SELECT {k},SUM(COALESCE((SELECT SUM(cents) FROM tickets t WHERE t.tid=p.tid),0)-COALESCE((SELECT SUM(cents) FROM reversals t WHERE t.tid=p.tid),0)) FROM trips p GROUP BY 1 ORDER BY 1'
    if f in ('habitats','stores'):
        a,b,c,d,e,h=('sites','sightings','species','accepted','sid','valley') if f=='habitats' else ('kiosks','payments','clerk','dollars','kid','region')
        k=h if (f=='habitats')==bool(v)else e
        return f'SELECT {k},count(distinct case when {d}>0 then {c} end) FROM {a} LEFT JOIN {b} USING({e}) GROUP BY 1 ORDER BY 1'
    if f=='revision':
        k='unit' if v else 'section'
        return f'SELECT {k},sum(ifnull(volume,0)) FROM (SELECT *,row_number() OVER(PARTITION BY unit ORDER BY tick DESC,seq DESC) AS n FROM meters) WHERE n=1 GROUP BY 1 ORDER BY 1'
    metric='count(*)' if v else 'max(sz)'
    return f'WITH d AS (SELECT DISTINCT member,slot FROM visits), v AS (SELECT member,slot-row_number() OVER(PARTITION BY member ORDER BY slot) AS b FROM d), g AS (SELECT member,b,count(*) AS sz FROM v GROUP BY member,b) SELECT member,{metric} FROM g GROUP BY 1 ORDER BY 1'
def tests():
    for f in SCHEMAS:
        for j in [0,1]:
            assert all(q['ok']for q in suite(f,j,reference(f,j))),f
            assert not any(q['ok']for q in suite(f,j,reference(f,1-j))),f
            assert not check(f,j,'DELETE FROM '+SCHEMAS[f][0].split('(')[0],0)['ok']
    return True
if __name__=='__main__':print('SQL controls',tests())
