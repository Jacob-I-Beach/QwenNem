"""Ordered document demonstration. Every name, number and ruling in the fixture is synthetic."""
import sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from research31 import Reader
from transport31 import Response
URL='https://notices.example.org/charges'
def fixture():
    body='<html><title>Picnic shelter booking</title><body><h1 id="start">Shelter fees and later changes</h1>'
    for i,(place,rate)in enumerate([('Spruce',25),('Paxton',32),('Alder',28),('Nectar',24),('Pine',42),('Creek',21)]):
        body+=f'<h2>{place} shelter</h2><p>The {place} shelter booking fee is {rate} dollars per day under schedule A.</p><p>Contact the district office to reserve.</p><p>Registration period ends in April.</p>'
    body+='<h2>Site registry</h2><p>Spruce is S9, Paxton is P8 and Pine is P1. Use the short codes in the final amendment.</p>'
    body+='<h2 id="revision">Signed amendment 4</h2><p>This replaces the earlier schedule for the locations below. Weekends cost more. Other locations are unchanged.</p><table><caption>Revised rates in dollars</caption>'
    body+='<tr><td rowspan="2"></td><th colspan="2">Resident</th><th colspan="2">Visitor</th></tr><tr><th>Weekday</th><th>Weekend</th><th>Weekday</th><th>Weekend</th></tr>'
    body+='<tr><th scope="row">P8</th><td>23</td><td>30</td><td>35</td><td>41</td></tr><tr><th scope="row">P1</th><td>38</td><td>46</td><td>55</td><td>62</td></tr></table><p>Repairs are listed on the <a href="/status">separate maintenance record</a>.</p></body></html>'
    return body
def create():
    import json
    from unittest.mock import patch
    sys.path.insert(0,str(H.parent.parent/'outputs/Qwen4-local/tools'))
    import public_sources as current
    text=fixture()
    focus='Pine shelter booking fee'
    with patch.object(current,'download',lambda *a:(URL,text,'text/html')):
        previous=current.read(URL,focus)['passages']
    r=Reader(fetch=lambda url:Response(URL,text.encode(),'text/html',retrieved='fixture'))
    result=r.open([URL],focus)['documents'][0];key=result['source_id']
    hits=r.inspect(key,action='find',query='Pine')
    assert any('Pine is P1'in k['text']for k in hits['blocks_returned'])
    table=r.inspect(key,action='table',table=1)
    assert any('P1'in w['text']and 'Visitor / Weekend: 62'in w['text']for w in table['blocks_returned'])
    rows=[];n=1
    while n:
        v=r.inspect(key,start=n,limit=12);rows.extend(v['blocks_returned']);n=v['next']
    return dict(question='What does a visitor pay to book Pine for a weekend day?',label='Fictional demonstration. No model ran.',focus=focus,
        previous=previous,preview=[b['n']for b in result['blocks_returned']],blocks=rows,lookups=[b['n']for b in hits['blocks_returned']],
        table=table['table_info'],reached='62'in ' '.join(previous),expected=62)
if __name__=='__main__':
    from live31 import save
    x=create();save('fixture.json',x)
    print(len(x['blocks']),x['lookups'],x['table'],x['reached'])
