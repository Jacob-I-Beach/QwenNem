from tasks import *
from checks import clean
import random
def build():
    rng=random.Random(649215)
    src=read(OUT/'requests.json')
    pairs=[];key={}
    for case in ['sensors','copy','rsvp','survey','museum']:
        possibilities=[]
        for mode,k in [('first',8),('first',12),('draft',8),('redo',8),('fix',8)]:
            row=next((r for r in src if r['mode']==mode and r['key']==case and r['k']==k),None)
            if not row or row['finish']!='stop':continue
            value=row['answer'].strip()
            if not value or any(clean(r['answer'])==clean(value) for r in possibilities):continue
            possibilities.append(row)
        if len(possibilities)<2:continue
        # For the typed prompts prefer a concise versus an extended handoff, given the same original goal.
        options=possibilities[:2] if JOBS[case]['mode']=='prose' else [min(possibilities,key=lambda x:len(x['answer'])),max(possibilities,key=lambda x:len(x['answer']))]
        if options[0]==options[1]:continue
        rng.shuffle(options)
        identity=digest(compact([x['answer']for x in options]).encode())[:16]
        key[identity]={'project':case,'same_model_input':options[0]['request_sha256']==options[1]['request_sha256'],
               'records':{n:{a:x[a]for a in ('block','index','mode','k','wall_s','request_sha256')}for n,x in zip('AB',options)}}
        pairs.append(dict(id=identity,prompt=question(JOBS[case]),A=options[0]['answer'].strip(),B=options[1]['answer'].strip()))
    rng.shuffle(pairs)
    html=(HERE/'vote.html').read_text(encoding='utf8').replace('__DATA__',compact(pairs).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026'))
    (OUT/'review.html').write_text(html,encoding='utf8')
    save(OUT/'review-key.json',dict(scope='Optional presentation comparisons on the same task. Efforts and draft exposure can differ. Record any prior exposure. No votes collected by the software checks. No DPO labels inferred.',pairs=key))
    print('Review choices',len(pairs))
if __name__=='__main__':build()
