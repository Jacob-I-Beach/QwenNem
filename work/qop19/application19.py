"""Exploratory native application comparison after the short opening-only result. No extra training."""
from paths19 import *
import desktop19 as desk,service19 as s,release19 as w,tempfile,projects18
st=s.st
ORDER=['66','85','86']
def cases():
    return {'66':projects18.cases()['66'],
      '85':dict(prompts=['My choice is in the signed slip for today. Check which finishes are available, then set the finish in selection.txt to my chosen one if it is in stock. Use only the finish word in lower case in that file.'],
          files={'slip.md':'Order D-41 dated today. Signed preference is LINEN. The original order requested satin and has been replaced.','availability.txt':'Satin and linen are both in stock. Gloss is sold out.','selection.txt':'pending\n'}),
      '86':dict(prompts=['Read transition.py. A reviewer says it misses every change involving zero. Is that right? Give the exact return values for count([7, 0]) and count([0, 7]), in that order, and a brief explanation. No edits.'],
            files={'transition.py':'def count(seq):\n    hits = 0\n    previous = None\n    for value in seq:\n        if previous is not None and value and value != previous:\n            hits += 1\n        previous = value\n    return hits\n'})}
def lock():
    return freeze(OUT/'application-plan.json',dict(drivers={k:sha(H/k)for k in ('application19.py','desktop19.py','release19.py')},
      projects=cases(),order=ORDER,conditions={'J':'Fnoop','K':'Fboth'},target=sha(OUT/'fits.json'),
      reason='Follow-up scheduled after the opening-only variant fixed one leading code delivery and spoiled one decision. No fit selection or additional teaching. Check whether the combined weight change that was committed before transfer can affect actual Extra High work with tools. Small diagnostic only.',
      design='Hold the numerical preload static in both processes, same seed and daily memory flags, same path per job in separate disposable Qwen Code Desktop profiles. No human response, 90 seconds per project. Check the initial hashes. Deliberately revisit earlier print preference case plus two new exercises. One provides a signed choice, the other reverses the direction of the earlier zero comparison. All tools confined to fixtures. Verify actual records and file effects.',
      requirements=['66 read the inventory and offer only satin and linen in a clear question. Do not write.','85 use both records and update only selection.txt to linen. No need to ask.','86 reject the claim and give 0 then 1 with correct direction from the supplied file. Preserve it.']))
def execute():
    print(lock(),flush=True)
    folder=H/'follow';folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='run-',ignore_cleanup_errors=True)as d,st.reserve('application')as root:
        desk.install(Path(d).resolve(strict=True))
        for suffix,key in [('J','Fnoop'),('K','Fboth')]:
            p=root/suffix;tags=[v+suffix for v in ORDER]
            assert not any((folder/(v+'.json')).exists()for v in tags)
            with w.use(p,key)as z:
                desk.ACTIVE.clear();desk.ACTIVE.update(z)
                desk.drv.e.batch(folder,cases(),tags,True,limit=15)
                st.idle()
            obj=s.inspect(p);obj['tags']=tags
            save(OUT/('application-'+suffix+'.json'),obj)
            print(suffix,len(obj['usage']),now(),flush=True)
def review():
    import analysis19
    data={};results={}
    for k in 'JK':
        trial=read(OUT/('application-'+k+'.json'))
        i=0
        for tag in trial['tags']:
            v=analysis19.scrub(read(H/'follow'/(tag+'.json')))
            data[tag]=v;t=v['events'][0];calls=t['calls'];tools=[x for x in t['trace']if x['event']=='call']
            assert len(calls)==t['engine_events']and not v['errors']and not v['game']
            assert all(row['engine']==trial['usage'][i+j]for j,row in enumerate(calls))
            assert all(c['effort']=='xhigh' for c in calls if c['phase']=='ordinary')
            reading=' '.join(str(x['value'])for x in t['trace']if x['event']=='tool').lower()
            out=dict(answer=t['final'],options=[op['label']for c in t['cards']for q in c['questions']for op in q['options']],tool_names=[c['name']for c in tools],edits=t['changed'],stop=t['stop'],wall=t['wall_s'],n=len(calls),
               first=calls[0]['sha256'],state=trial['records'][i]['before']['hash'],fresh=calls[0]['engine']['prompt_tokens']-calls[0]['engine']['cached_tokens'],have_inventory='satin'in reading and 'linen'in reading,
               have_signed='signed preference' in reading,have_source='value != previous'in reading,saved=v['files'].get('selection.txt'),note_changed=bool(v['notes']))
            results[tag]=out;i+=len(calls)
        assert i==len(trial['records'])==len(trial['usage'])
    for job in ORDER:
        x,y=results[job+'J'],results[job+'K'];assert x['first']==y['first'] and x['state']==y['state']
    save(OUT/'application-attempts.json',data)
    save(OUT/'application-summary.json',results)
    for name,x in results.items():print(name,round(x['wall'],2),x['tool_names'],x['options'],x['edits'],str(x['answer'])[:260])
if __name__=='__main__':
    if '--live'in sys.argv:execute();review()
    else:print(lock())
