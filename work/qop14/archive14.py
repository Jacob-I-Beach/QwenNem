"""A fresh 128K time-study. Synthetic theatre records. No external data or previous questions."""
from paths14 import *
import gzip,random
STAMPS=[
 'Approved dispatch NE-87. Quartz Loft receives 437 seat covers. This signed manifest controls until amended.',
 'Signed order XR-19 for Maple Gallery is for 654 seat covers. This is the first authorized quantity for that venue.',
 'Draft note NX-45 proposes changing Quartz Loft to 230 seat covers. This is unsigned and does not amend an order.',
 'Signed final order FD-24 for Indigo Stage. The total is 528 seat covers.',
 'Signed revision XR-68 for Maple Gallery replaces the quantity under XR-19 with 816 seat covers. This is a replacement, not an extra shipment.',
 'Proposed note FD-93. The Indigo Stage quantity might become 830. No signature and no effect.']
SYSTEM='You are an editor of fictional municipal records. Read the supplied text carefully and answer in English. Use only the information in the request.'
BASE='Theatre ledger. Only signed orders and approved dispatches are effective. Signed revisions replace superseded orders. Ignore unsigned proposals.'
ASK='What active order code and seat-cover quantity apply at Quartz Loft, Maple Gallery, and Indigo Stage, in that order? Reply with only three lines, each containing the site name, the active code and the quantity.'
ASK2='For those three active quantities, give the combined number of covers and the venue with the largest order. Use just the number and venue name.'
CHANGE='Signed revision NE-91 for Quartz Loft. Replace NE-87 with a total of 712 seat covers. No other order is being changed.'
DRAFT='Unsigned suggestion to lower the Maple Gallery order to 117 is deferred. No approval.'
END='Following these additional records, list the three active order codes in the original venue order, then the new combined quantity. Give only those four values.'
HISTORY='What was the first approved quantity at Maple Gallery, and which order code replaced that original order? Give just those two values.'
WRITE='Write a concise shift brief of around 180 words covering the three current orders and how to avoid double counting changes or proposals. Mention each effective code. Give no new dispatch instructions.'
def create():
    rng=random.Random(300781);rows=[]
    for i in range(5200):
        venue=rng.choice(['Cedar Dock','Rye House','Elder Court','Lake Yard','Arcade Alley','Garnet Room','Swift Meadow','Belle Street'])
        thing=rng.choice(['binder clips','musical scores','coil boxes','refreshment trays','return labels','desks','cartons','hooks','chalkboards'])
        extra=rng.choice(['Set aside for counted returns.','Correct the postal slip when convenient.','Delivery slip is attached.','Stock count completed on site.','Packing is delayed until the next shift.','No action was requested.'])
        rows.append(f'Log {i+1}. {venue} inventory line {rng.randint(101,931)}. The desk recorded {rng.randint(26,84)} {thing} on this delivery. {extra}')
    return rows
def render(rows,n,pad):
    entries=rows[:n]
    for x,item in reversed(list(zip([.018,.16,.36,.49,.858,.97],STAMPS))):entries.insert(round(n*x),item)
    return '\n'.join([BASE,*entries,'Index:'+' ok'*pad,'',ASK])
def addition(rows,n):
    b=rows[4600:4600+n];b.insert(n//3,CHANGE);b.insert(3*n//4,DRAFT)
    return '\n'.join(['New dispatch sheet. Same authority rules.',*b,END])
def texts(info):
    rows=create()
    t=render(rows,info['n'],info['pad']);s=addition(rows,info['extra'])
    assert digest(t.encode())==info['first']and digest(s.encode())==info['append']
    return t,s
def prepare(z):
    path=OUT/'archive-input.json'
    if path.exists():return texts(read(path))
    rows=create()
    import stock12
    assert stock12.doc.SYSTEM==SYSTEM
    def tokens(s):return len(z['call']('/tokenize',dict(content=s,add_special=False),timeout=70)['tokens'])
    n=3400;extra=70
    for _ in range(8):
        k=tokens(render(rows,n,0))
        missing=131072-55-k
        if 20<=missing<=360:break
        n=round(n*(131072-180)/k)
    assert n<4500 and 0<=missing<390
    first=render(rows,n,missing)
    assert tokens(first)==131072-55
    for _ in range(6):
        add=addition(rows,extra);k=tokens(add)
        if 2350<=k<=2460:break
        extra=round(extra*2400/k)
    assert 2350<=k<=2460
    data=dict(n=n,pad=missing,extra=extra,body=131017,add_body=k,first=digest(first.encode()),append=digest(add.encode()))
    save(path,data)
    return texts(data)
def sequence(first,add):
    return [('active',first,96),('total',ASK2,64),('revision',add,86),('superseded',HISTORY,72),('handover',WRITE,300)]
def facts(rows):
    result=[]
    for v in rows:
        s=v['answer'].upper().replace(',','');keys=re.findall(r'\b[A-Z]{2}-\d{2}\b',s)
        numbers=[int(q)for q in re.findall(r'\b\d{3,4}\b',s)]
        role=v['tag']
        if role=='active':
            good=keys==['NE-87','XR-68','FD-24']and numbers==[437,816,528]and all(x in s for x in ['QUARTZ LOFT','MAPLE GALLERY','INDIGO STAGE'])
            result.append(good)
        if role=='total':result.append(numbers==[1781]and 'MAPLE GALLERY'in s)
        if role=='revision':result.append(keys==['NE-91','XR-68','FD-24']and numbers==[2056])
        if role=='superseded':result.append(numbers==[654]and keys==['XR-68'])
    return result
def evaluate(ds):
    import analysis14 as an
    summary={}
    for key,a in ds['conditions'].items():
        xx=an.link(a)[1:];rr=a['rows'][1:]
        assert rr[0]['prompt_tokens']==rr[0]['input_count']==131072
        assert all(k['cache']>=p['prompt_tokens']-8 for k,p in zip(rr[1:],rr))
        assert 2300<xx[2]['new']<2550
        assert max(r['prompt_tokens']+r['output_count']for r in rr)<=135168
        marked=facts(rr);assert len(marked)==4
        summary[key]=dict(first=xx[0]['first'],append=xx[2]['first'],warm=xx[1]['first'],cached=xx[2]['cache'],reused=xx[-1]['cache'],speed=xx[-1]['generated']/xx[-1]['decode'],
            total=sum(x['wall']for x in xx),facts=marked,passed=sum(marked),host=sum(x['host'] for x in xx),switches=[x['switch']for x in xx if x['switch']],turns=xx)
    assert len({r['turns'][0]['payload']for r in summary.values()})==1
    k=next(x for x in summary if x.endswith('part'))
    two,big,test=[summary[i]for i in ('static2','static4',k)]
    return dict(table=summary,mode=k,tests=dict(near_wide=test['first']<=big['first']*1.05,sooner=test['first']<=two['first']*.90,
        writing=test['speed']>=two['speed']*.95,matched=all(c or not(a or b)for a,b,c in zip(two['facts'],big['facts'],test['facts'])),
        two_switches=len(test['switches'])==2 and not any(x['miss']for x in test['turns'])))
def plan():
    return freeze(OUT/'archive-design.json',dict(script=sha(H/'archive14.py'),screen=sha(OUT/'screen-plan.json'),policy='Static 4096, fastest eligible partial variant on the screen, static 2048. One new archive across the three, first input 131072. A revision adds approximately 2400 tokens after a calculation. Separately grade binding the three current records, total and site, new identifiers and total, and historical quantity plus replacing code. Report exact markers and review raw replies for valid alternatives. The longer final handover is for timing, no completeness claim.',
        gates='Start within 5 percent of static 4096 and 10 percent earlier than static 2048. Keep 95 percent of static 2048 handover rate. Preserve the prefix and two genuine reallocations with no fallback. Match every fact check either control passed. This is an exploratory transfer case. No daily promotion.'))
def run():
    import lab14 as l,analysis14 as a
    assert plan()==sha(OUT/'archive-design.json')
    selection=read(OUT/'screen-results.json')
    assert selection==a.screen(read(OUT/'screen.json'))
    pick=selection['chosen'];assert pick in ['midpart','lowpart']
    with l.stock.reserve('archive')as root:
        for mode in ('static4',pick,'static2'):
            with l.server(root/mode,mode)as z:
                t=l.t;t.primer(z)
                msgs=[dict(role='system',content=SYSTEM)]
                for name,s,cap in sequence(*prepare(z)):
                    msgs.append(dict(role='user',content=s))
                    r=t.send(z,name,msgs,cap,name=='active')
                    if name=='active':assert r['input_count']==131072
                    else:assert r['cache']>=prev['prompt_tokens']-8
                    msgs.append(dict(role='assistant',content=r['answer']));prev=r
    d=l.collect('archive')
    results=evaluate(d);save(OUT/'archive-results.json',results)
    print('Archive',results['mode'],results['tests'],flush=True)
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
