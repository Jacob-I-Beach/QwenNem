from base8 import *
import sys,copy,re,time,os,random
from sources8 import *
LIVE='https://science.nasa.gov/mars/facts/'
PYDOC='https://docs.python.org/3/library/math.html#math.sumprod'
DART='https://science.nasa.gov/mission/dart/'
SEEDS=[
 (LIVE,'Mars Facts | NASA Science','Mars orbital period year 669.6 sols 687 Earth days',['669.6','687']),
 (DART,'DART mission | NASA Science','DART impact asteroid moonlet Dimorphos 2022',['Dimorphos','2022']),
 (PYDOC,'math.sumprod | Python documentation','math.sumprod added version 3.12',['3.12']),
 ('https://docs.python.org/3/library/itertools.html#itertools.batched','itertools.batched | Python documentation','batched strict version iterable',['3.13']),
 ('https://docs.python.org/3/library/statistics.html#statistics.median','statistics.median | Python documentation','median even values middle',['middle']),
 ('https://docs.python.org/3/library/collections.html#collections.Counter','collections.Counter | Python documentation','Counter dictionary subclass',['Counter'])]
def seed(path):
    sys.path.insert(0,str(APP/'tools'));import public_sources as provider
    lib=Library(path);details=[]
    for u,title,q,keys in SEEDS:
        try:
            response=provider.read(u,q);pieces=response['passages']
            best=[e for e in pieces if all(w.lower()in e.lower()for w in keys)]
            if not best:raise ValueError('required fields missing')
            val=' '.join(dict.fromkeys([*best,*pieces]))[:650]
            if not lib.add(u,title,val,response['retrieved_utc']):raise ValueError('not indexed')
            details.append(dict(url=u,title=title,received=response['retrieved_utc'],passage_sha256=hashof(val),characters=len(val)))
        except (ValueError,KeyError,OSError)as exc:print('Could not seed',u,type(exc).__name__)
    assert all(u in {row['url']for row in details}for u in (LIVE,DART,PYDOC))
    save(OUT/'seed-sources.json',details)
    print('Reference sources',len(details),'bytes',path.stat().st_size)
def hashof(t):return hashlib.sha256(t.encode()).hexdigest()
if __name__=='__main__':seed(H/'starting.sqlite3')
