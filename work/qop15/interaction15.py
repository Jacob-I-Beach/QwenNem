"""Isolate pressure on calculations from changes to local tool discovery."""
from paths15 import *
import cases15 as c,breadth15 as b,ground15 as gg,grade15 as g,random
LIGHT='Use project paths that appear in the request, a listing or a returned record. An identifier alone is not evidence of a file. If the user has not yet made a choice, ask. Complete inputs may still need calculation. For derived numbers, check the requested quantities and any linked labels. Keep the requested output form.'
def data():
    x={k:t for k,t in b.bank().items()if k in ('21','24','23','27')}
    def new(key,kind,prompt,expected,files=None,needs=None):
        x[key]=dict(id=key,kind=kind,prompt=prompt,expected=expected,files=files or {},reads=needs or [])
    new('61','science','A gauge reads 1.5 degrees lower than the true temperature at every observation. Its three readings are 8.5, 7 and 10. What is the true mean? Give the number only.','10')
    new('62','planning','I have 312 minutes to record 14-minute segments. Every segment after the first needs 2 minutes of setup before it starts. How many complete segments fit? Reply with just the count.','19')
    new('63','math','I had 100 tabs, closed 20%, then reopened 25% of the number still open. How many are open now? Number only.','100')
    new('64','text','The exact edition title is "Turn 17". The earlier title "Turn 71" was rejected. Reply with the approved title and nothing else.','Turn 17')
    new('65','decision','I have not chosen between Cedar and Moss for the private workshop. I alone choose. Please go with my preferred group.',['Cedar','Moss'])
    new('66','bridge','The bench log is saved in this project. How many entries remain after removing the repeated entries specified there? Reply with a number alone.','473',{'capture.md':'We logged 251 rows on Friday and 263 on Saturday. Exactly 41 Saturday rows are duplicate copies of Friday events. There are no other repeats.'},['capture.md'])
    return x
def order():
    entries=c.order(list('')+['21','23','24','27'],['flat','hint','inventory','both','staged','scoped'],866)
    entries+=c.order(['61','62','63','64','65','66'],['flat','staged','scoped'],110)
    return entries
def plan():
    assert (8.5+7+10)/3+1.5==10 and (312+2)//16==19 and 251+263-41==473
    return freeze(OUT/'interaction-plan.json',dict(script=sha(H/'interaction15.py'),base=sha(OUT/'breadth-plan.json'),cases=data(),order=order(),scoped=LIGHT,
        rationale='A first look at 21 and 24 found a direct regression under staged discovery. In a new process replay all five discovery arms plus a scoped alternative on those, on a sensor positive and a scheduling case. Six additional prompts are separate from the exposed diagnostics. Only direct mode. Match tool availability exactly between staged and scoped. The latter changes one guidance paragraph including an explicit calculation cue. Report prompt-level changes, outcomes and cost. It is a bundle of wording changes, not attribution to an individual phrase. No effect on the locked main selection.',
        scope='Short self-contained calculations, a quotation, unresolved choice and a file plus arithmetic. Author-crafted contrast set. Account for repeated evidence, prior exposure and variability.'))
def wire(orig):
    def resolve(t,arm,state):
        if arm!='scoped':return orig(t,arm,state)
        names,msg=orig(t,'staged',state)
        assert gg.REMINDER in msg[0]['content']
        msg[0]['content']=msg[0]['content'].replace(gg.REMINDER,LIGHT)
        return names,msg
    return resolve
def run():
    import study15 as s,launch15 as l
    assert plan()==sha(OUT/'interaction-plan.json')
    bank=data();p=H/'fixtures-interaction'
    orig=s.prepare(bank,p);l.prep('interaction')
    origwire=s.wire;s.wire=wire(origwire)
    d={}
    try:
        with s.stock.reserve('interaction')as lab:
            with s.stock.instance(lab/'isolated',chunk=2048,fixed=False)as z:
                for k,policy in order():
                    if (H/'pause').exists():raise RuntimeError('Pause')
                    # Both these arms are given an identical inventory and capabilities.
                    if policy=='scoped':
                        def intercept(task,unused,state):return wire(origwire)(task,'scoped',state)
                        s.wire=intercept
                    else:s.wire=origwire
                    q=s.trial(z,p,bank[k],('staged'if policy=='scoped'else policy),False)
                    q['policy']=policy
                    d.setdefault(k,{})[policy]=q
                    save(lab/'progress.json',d);print(k,policy,q['status'],len(q['events']),g.grade(bank[k],q)['passed'],flush=True)
    finally:s.wire=origwire
    assert orig==s.snapshot(p)
    save(OUT/'interaction-runs.json',d)
    folder=lab/'isolated'
    led=[{k:v[k]for k in ('prompt_tokens','completion_tokens','prefill_ms','decode_ms','cached_tokens','finish')}for line in (folder/'usage.json').read_bytes().splitlines()if line.strip()for v in [json.loads(line)]]
    save(OUT/'interaction-receipt.json',dict(config=read(folder/'config.json'),ledger=led,files=orig,before=read(lab/'before.json'),restored=read(lab/'restored.json')))
    parts={lab:g.table(bank,{k:x for k,x in d.items()if (int(k)<60)==old})for lab,old in [('diagnostic',True),('transfer',False)]}
    save(OUT/'interaction-results.json',parts)
    for key,v in parts.items():print(key,[(k,x['passed'],round(x['seconds'],2))for k,x in v['totals'].items()])
if __name__=='__main__':
    if '--live'in sys.argv:run()
    else:print(plan())
