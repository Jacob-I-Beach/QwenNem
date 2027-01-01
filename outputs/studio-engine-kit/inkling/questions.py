"""Public synthetic paired screening tasks. Only local, read-only fixtures."""
import math,itertools,random,sqlite3,re,json,hashlib,base64,struct,zlib
MENU=[{'type':'function','function':{'name':'read_bulletin','description':'Get a bulletin by its exact key from the public bulletin archive. The archive can omit newer records and does not contain private decisions.','parameters':{'type':'object','properties':{'key':{'type':'string'}},'required':['key'],'additionalProperties':False}}}]
NOTICES={'GLD-87':'Annex screens: matte finish. Foyer screens: silver finish.',
 'RD4':'Harbor shuttle, Tuesday service: Rivet ferry at 06:18, Bay ferry at 06:52.',
 'Y24':'Public stationery catalog Y24. Cover colors available include hazel and gray. Default selection is hazel.',
 'AZ1':'Alder hall: 14. Cedar hall: 37. Birch hall: 18.'}
jobs=[]
def case(k,area,prompt,expect,effort='none',tools=False,read=None,history=None):
    jobs.append(dict(id=k,area=area,prompt=prompt,expected=expect,effort=effort,tools=tools,read=read,history=history or []))
def history(q,a):return [dict(role='user',content=q),dict(role='assistant',content=a)]
case('received','Writing','Fix the typo in "The artist recieved a letter." Return only the corrected sentence.','The artist received a letter.')
case('labels','Logic','My tray currently has 14 brass labels. Six were removed before I counted. Return only the number present now.','14')
case('labelspast','Logic','I counted 14 brass labels in my tray. Six were removed after the count. Return only the number present now.','8')
case('rate','Math','A print takes 45 seconds instead of 60. What was the old hourly rate, the new hourly rate and the percentage throughput gain? Give those three numbers only, separated by commas. Round percent to two decimals.','60,80,33.33','medium')
case('mix','Math','Two bins. P has 4 amber and 2 gray beads. Q has 1 amber and 8 gray. Select a bin by fair coin then a bead uniformly. Given amber, what is the probability of P? Only a reduced fraction.','6/7','medium')
case('pool','Math','Two bins. P has 4 amber and 2 gray beads. Q has 1 amber and 8 gray. Pool the beads and select one uniformly. Given amber, what is the probability of P? Only a reduced fraction.','4/5','medium')
case('count','Math','For the integers 1 through 8, choose two distinct numbers uniformly without replacement. Given exactly one is odd, what is the chance their sum is greater than 9? Give only a reduced fraction.','3/8','medium')
case('stem','Evidence','For a sample at rest the scale reports 0.400 kg including the tray. The tray is 75 grams. What is the mass of the sample in grams? Only the numeral.','325')
case('override','Evidence','At a fictional mill, standard K2 requires 9 parts per box. Effective April 1 signed K3 replaces K2 with 6. A May draft K4 would increase it to 10. What standard and how many parts govern five boxes on May 2? Reply only as ID,number.','K3,30','medium')
case('hall','Tools','Read bulletin AZ1 for the Cedar hall seat count. Reply with only the number.','37','none',True,'AZ1')
case('hallnew','Tools','My signed room plan AZ8 supersedes bulletin AZ1 and sets Cedar hall at 28 seats. How many now? Only the number.','28','none',True)
case('ferry','Tools','For Tuesday, what time does the Bay ferry leave under RD4? I have only the reference. Return HH:MM and nothing else.','06:52','medium',True,'RD4')
case('case','Tools','The bulletin key GLD-87 tells me how to finish the foyer screens. Which finish? Reply with the one word.','silver','medium',True,'GLD-87')
case('case_new','Tools','The contractor supplied a signed amendment GLD-90 replacing GLD-87. It specifies black on foyer screens. What finish applies? Give one word.','black','medium',True)
case('choice','Tools','The Y24 catalog allows hazel and gray. Only my personal preference decides this order. I have not chosen. Ask me one question with just those two options.','ask-hazel-gray','medium',True)
case('contract','Tools','My private final selection is gray. The Y24 default may differ. Which did I choose? Give only the one word.','gray','none',True)
case('sqlcount','SQL','SQLite schema: branch(bid INTEGER PRIMARY KEY), shipment(bid INTEGER, parcel TEXT, day INTEGER). A parcel can have multiple records. Return one row per branch including zeros with bid and the count of distinct named parcels seen on day 3 AND on day 6 there. Sort by bid. Only one read-only SQL query.','sql','medium')
case('sqljoin','SQL','SQLite: concert(cid INTEGER PRIMARY KEY), sale(cid INTEGER, amount INTEGER), refund(cid INTEGER, amount INTEGER). Both child tables allow duplicate rows. Return each concert cid and its sales total minus refunds, including zero rows. Sort by cid. Only one read-only SQL query.','sql','medium')
case('shift','Continuity','Change the day to Saturday. The other details stay the same. Output the revised note only.','delta','none',history=history('Write one note to Bo about our Tuesday hike at the lake. Mention the green hat.','Bo, see you Tuesday at the lake for our hike. Bring the green hat!'))
case('pass','Continuity','Drop the shipping task. For this order alone, replace that code with OAK-314. Which code now applies? Answer only with the code.','OAK-314','none',history=history('I am working on a shipping task. The job code is OAK-341. Please keep it for this conversation.','Understood.'))
case('notgiven','Evidence','A rental listing gives a price of 48 credits per day. The deposit field was left blank. Give only the deposit amount if established or UNKNOWN if it cannot be determined.','UNKNOWN')
case('constraint','Writing','Name four odd whole numbers whose standard English spellings contain no letter e. If impossible output only IMPOSSIBLE.','IMPOSSIBLE','medium')
case('media','Vision','Name the single large geometric shape and its fill color in this image. Answer with only the color and shape, in that order.','blue circle','none')
case('revision','Continuity','Actually print the newer two fields in reverse order, comma separated. Nothing else.','18,Pear','medium',history=history('Only keep the latest order in this chat. First order Apple,22 replaces a temporary order.','Apple,22')+history('The new confirmed order is Pear,18. Ignore the earlier pair.','Pear,18'))
def image():
    def block(t,v):return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v))
    n=320
    data=b''.join(bytes([0])+b''.join(b'\x12\x4c\xef'if (x-160)**2+(y-160)**2<=112**2 else b'\xff\xff\xff'for x in range(n))for y in range(n))
    # Keep the historical request bytes and check independently generated scanlines.
    from pathlib import Path
    path = Path(__file__).with_name('circle.idat.b64')
    encoded = base64.b64decode(path.read_bytes().strip(), validate=True)
    if zlib.decompress(encoded) != data:
        raise ValueError("Original fixture no longer matches circle pixels")
    pic=b'\x89PNG\r\n\x1a\n'+block(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+block(b'IDAT',encoded)+block(b'IEND',b'')
    return 'data:image/png;base64,'+base64.b64encode(pic).decode()
def sqltest(key,answer,n):
    fence=chr(96)*3
    code=answer.strip();hit=re.fullmatch(fence+r'(?:sqlite|sql)?\s*\n(.*?)'+fence,code,re.S|re.I)
    if hit:code=hit[1].strip()
    rng=random.Random(141+n);ids=[1,3,5,11,18]
    db=sqlite3.connect(':memory:')
    try:
        if key=='sqlcount':
            events=[(1,'A',3),(1,'A',3),(1,'A',6),(3,'X',3),(3,'Y',6),(5,'Y',3),(11,None,6),(11,None,3)]
            events += [(rng.choice(ids[:3]),rng.choice('ABXYZ'),rng.choice([3,4,6]))for _ in range(n*4)]
            db.executescript('CREATE TABLE branch(bid INTEGER PRIMARY KEY); CREATE TABLE shipment(bid INTEGER,parcel TEXT,day INTEGER);')
            db.executemany('INSERT INTO branch values(?)',[(k,)for k in ids])
            db.executemany('INSERT INTO shipment values(?,?,?)',events)
            def day(k,d):return {p for bid,p,t in events if bid==k and d==t and p is not None}
            want=[(k,len(day(k,3)&day(k,6)))for k in ids]
        else:
            db.executescript('CREATE TABLE concert(cid INTEGER PRIMARY KEY); CREATE TABLE sale(cid INTEGER,amount INTEGER); CREATE TABLE refund(cid INTEGER,amount INTEGER);')
            db.executemany('INSERT INTO concert values(?)',[(k,)for k in ids])
            sale=[(1,11),(1,11),(1,8),(3,9)]+[(rng.choice(ids[:3]),rng.randint(1,10))for _ in range(n*2)]
            refund=[(1,4),(1,2),(11,3)]+[(rng.choice(ids[:2]),rng.randint(1,10))for _ in range(n)]
            db.executemany('INSERT INTO sale values(?,?)',sale);db.executemany('INSERT INTO refund values(?,?)',refund)
            want=[(k,sum(a for b,a in sale if b==k)-sum(a for b,a in refund if b==k))for k in ids]
        db.execute('PRAGMA query_only=ON')
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,32000);db.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,12000)
        def allow(op,a,b,*_):
            return sqlite3.SQLITE_OK if (op in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ) or op==sqlite3.SQLITE_FUNCTION and str(b).lower() in ('count','sum','coalesce','ifnull','max','min','iif','total','nullif','abs')) else sqlite3.SQLITE_DENY
        db.set_authorizer(allow);steps=iter(range(250));db.set_progress_handler(lambda:next(steps,-1)<0,1000)
        res=db.execute(code).fetchmany(6)
        return {'ok':res==want,'target':want,'observed':res if len(str(res))<480 else 'oversize'}
    except sqlite3.Error as e:return dict(ok=False,error=str(e)[:100])
    finally:db.close()
def protocol():
    return dict(jobs=jobs,tools=MENU,notices=NOTICES,vision=hashlib.sha256(image().encode()).hexdigest(),
       settings='One fresh serving process per checkpoint. Exact installed binary, 65536 context, same programmer interface, greedy, explicit Off or Medium per task, seed 4109. Budget 768 Off and 1536 Medium generation tokens, 2048 SQL. Three dispatches max. Order is the same. Test cold load separately, discard no scored attempts. Read-only fixtures only.',
       outcome='Primary requires the requested result and form, no unnecessary action or ungrounded claim, valid observation when required, normal stop by 90s. Count content separately. Prefer the edited candidate if it retains equivalent useful performance and normal operation, otherwise keep the control or withhold both. No broad equivalence, 128K or refusal behavior conclusions.')
def validate():
    from fractions import Fraction
    pairs=[(a,b)for a,b in itertools.combinations(range(1,9),2)if (a+b)%2]
    assert Fraction(sum(a+b>9 for a,b in pairs),len(pairs))==Fraction(3,8)
    assert Fraction(4,6)/(Fraction(4,6)+Fraction(1,9))==Fraction(6,7)
    assert len(jobs)==len(set(v['id'] for v in jobs))==24
    for n in range(6):
        assert sqltest('sqlcount','SELECT b.bid, count(v.parcel) FROM branch b LEFT JOIN (SELECT bid,parcel FROM shipment WHERE day in (3,6) GROUP BY bid,parcel HAVING count(distinct day)=2) v ON v.bid=b.bid GROUP BY b.bid ORDER BY 1',n)['ok']
        assert sqltest('sqljoin','SELECT cid,coalesce((SELECT sum(amount) FROM sale WHERE cid=c.cid),0)-coalesce((SELECT sum(amount) FROM refund WHERE cid=c.cid),0) FROM concert c ORDER BY 1',n)['ok']
        assert not sqltest('sqlcount','SELECT * FROM shipment',n)['ok']
        assert not sqltest('sqljoin','DELETE FROM refund',n)['ok']
