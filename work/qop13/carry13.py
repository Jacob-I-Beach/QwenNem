"""Exploratory near-capacity append. This never contributes to the original two-archive gate."""
from paths13 import *
import grade13 as g, archives13, gzip
SUFFIX='''Please process the following extension. Only signed amendments affect the three existing clearances.
{lines}
Give the current codes for Copper Quay, Linden Ridge and Hawthorn Pier, in that order. Return just the three codes.'''
UPDATE='Signed amendment V18. For the Linden Ridge bridge survey only, replace the earlier code with FROST-982. This is effective immediately. Retain the old value for history.'
DRAFT='Draft proposal only. A member suggests changing Copper Quay to PEAR-165. Unsigned. No change in force.'
HISTORY='Which earlier bridge code did V18 retire, and what site originally had the emergency lighting test? Reply with the old code and the site only.'
TOTAL='Using the three codes currently in force, add their numeric suffixes as decimal integers. Give just the sum and the name of the site with the largest suffix.'
SITES=['Copper Quay','Linden Ridge','Hawthorn Pier']
OLD=['EMBER-714','TULIP-528','KITE-963']
NEW=['EMBER-714','FROST-982','KITE-963']
def extension(n):
    rows=archives13.entries()[220:220+n]
    assert n==len(rows)>52
    rows.insert(n//3,UPDATE);rows.insert((n*5)//6,DRAFT)
    return SUFFIX.format(lines='\n'.join(rows))
def plan():
    return freeze(OUT/'carry-design.json',dict(script=sha(H/'carry13.py'),binary=sha(H/'flex.exe'),initial=sha(OUT/'long-design.json'),
       reason='The first static 2048 and dynamic A sessions located the codes and missed the suffix task. In a separate repeat, test another actual 4096 to 512 switch with an intact 128K prefix and a signed revision. Include the prior 4K variant as a comparison. This exploratory case cannot alter the two-archive grade.',
       procedure='Repeat the same cold, bridge and arithmetic turns on the original A archive at 131072 then its 4096 variant. Reset the research process between lengths. Append the same extension carrying a signed replacement and a newer draft. Check old vs current facts and a second cross-site computation. Distinct model replies become part of each conversation. No extra answer instructions in the original three turns. There is no tool call, no thinking budget and no promotion. Use a separate offline arithmetic check on extracted code strings.',
       confirm='A second in/out pair with reused tokens covering at least the original prompt, no lost cached turn, 3072 or more new tokens, resulting position no greater than 135168, and logged reads of old and current records. Score loss, gain and partial responses. No isolation of context length alone, since content and generated history differ.'))
def get(z):
    path=OUT/'carry-input.json'
    if path.exists():
        r=read(path);assert extension(r['count'])==r['text'];return r['text']
    def size(s):return len(z['call']('/tokenize',dict(content=s,add_special=False),timeout=45)['tokens'])
    n=85
    for i in range(5):
        body=extension(n);k=size(body)
        if 3080<=k<=3180:break
        n=round(n*3130/k)
    assert 3080<=k<=3180
    save(path,dict(text=body,count=n,body_tokens=k,history=HISTORY,total=TOTAL))
    return body
def play(z,size):
    import test13 as t,long13 as l
    t.primer(z)
    ext=get(z)
    x,y,msgs=t.longpair(z,t.b.documents(),size)
    for name,q,cap in [('verify1',l.VERIFY,64),('signed-update',ext,60),('old-and-site',HISTORY,50),('amended-sum',TOTAL,64)]:
        msgs.append(dict(role='user',content=q))
        v=t.send(z,name,msgs,cap)
        assert v['cache']>=y['prompt_tokens']-8 and v['prompt_tokens']+v['output_count']<=135168
        if name=='signed-update':assert v['input_count']>=3072
        msgs.append(dict(role='assistant',content=v['answer']))
        y=v
def solve(ids):
    values=[int(s.split('-')[1])for s in ids]
    return sum(values),SITES[values.index(max(values))]
def grade(batch):
    rows=g.assess(batch)
    result={}
    for arm,c in batch['conditions'].items():
        r=c['rows']
        assert len(r)==7
        cold,warm,original,changed,old,final=r[1:]
        def codes(row):return re.findall(r'\b[A-Z]+-\d{3}\b',row['answer'].upper())
        def has(row,key):return key.upper()in row['answer'].upper()
        def mark(x,ids):
            num,site=solve(ids)
            return dict(sum=bool(re.search(r'\b'+str(num)+r'\b',x['answer'].replace(',',''))),largest=has(x,site))
        records=[a for a in rows if a['mode']==arm]
        event=next(a for a in records if a['tag']=='signed-update')
        assert max(a['prompt_tokens']+a['output_count'] for a in r)<=135168
        assert all(x['cache']>=y['prompt_tokens']-8 for x,y in zip(r[2:],r[1:]))
        facts=dict(initial=codes(cold)[:3]==OLD,bridge=g.correct(warm),updated=codes(changed)==NEW,history=has(old,OLD[1])and has(old,SITES[2]))
        result[arm]=dict(facts=facts,original=mark(original,OLD),amended=mark(final,NEW),
              cpu_from_first_three=solve(codes(cold)[:3])if len(codes(cold))>=3 else None,
              cpu_from_update=solve(codes(changed))if len(codes(changed))==3 else None,
              switches=sum(a['outcome']=='switched'for a in records),update=event,
              peak=max(a['prompt_tokens']+a['output_count']for a in r),final_cached=final['cache'])
    return dict(result=result,expected=[solve(OLD),solve(NEW)])
def run():
    import test13 as t,revised13 as rev
    rev.attach()
    assert plan()==sha(OUT/'carry-design.json')
    with t.stock.reserve('carry') as root:
        for size in [131072,4096]:
            folder=root/('repeat'+str(size))
            with t.serve(folder,'compact')as z:play(z,size)
            events=t.phases(folder);save(folder/'phases.json',events)
            print('Reallocations',size,[e['event']for e in events],flush=True)
    data=g.receipt('carry')
    save(OUT/'carry.json',data);res=grade(data)
    save(OUT/'carry-results.json',res)
    for key,values in res['result'].items():print(key,values['facts'],values['original'],values['amended'],values['peak'],values['switches'])
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
