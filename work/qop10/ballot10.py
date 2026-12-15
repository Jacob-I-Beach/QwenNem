"""An optional local preference ballot. The labeled join is separate from the review page."""
from base10 import *
import random,collections
BATCH='initiative-2026-12-13-v1'
SET=['11','12','04','06','10','07']
def render(grades,seed):
    rng=random.Random(seed)
    jobs=read(OUT/'protocol.json')['tasks']
    labels=list(SET);rng.shuffle(labels)
    sides=['CT','TC']*3;rng.shuffle(sides)
    show=[];pairs={}
    for k,ab in zip(labels,sides):
        req=jobs[k];id=digest(enc([seed,k]))[:14]
        obj=dict(id=id,title=req['title'],prompt=req['prompts'][0],files='\n\n'.join(n+'\n'+v for n,v in req['files'].items()))
        pairs[id]=dict(case=k)
        for side,a in zip('AB',ab):
            r=grades[k+a];assert r['passed']
            obj[side]=dict(text=r['reply'],seconds=r['seconds'],calls=r['calls'],tools=len(r['tools']),effect='No files changed'if not r['changed']else'Changed '+','.join(r['changed']))
            pairs[id][side]=dict(arm=a,answer_hash=digest(enc(r['reply'])),tag=k+a)
        show.append(obj)
    page=(H/'review.html').read_text(encoding='utf8').replace('__CASES__',enc(show).decode().replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026'))
    return page,dict(batch=BATCH,seed=seed,pairs=pairs,ballot_hash=digest(page.encode()),selection='Six comparable completions with balanced anonymous order. Timing appears only after first preference. No actual user votes in the release.')
def validate(record,mapping):
    if record.get('batch')!=BATCH or not isinstance(record.get('votes'),list):raise ValueError('Unknown ballot')
    ids=set();out=[];allowed=['A','B','Tie','Neither','Unsure',None]
    for v in record['votes']:
        ident=v['id']
        if ident not in mapping['pairs'] or ident in ids:raise ValueError('Foreign or duplicate question')
        ids.add(ident);q=mapping['pairs'][ident]
        if v.get('first')not in allowed or v.get('overall')not in allowed or (v.get('overall')and not v.get('first')):raise ValueError('Incorrect label')
        if v.get('exposure')not in ('seen','fresh','unknown')or not isinstance(v.get('note'),str)or len(v['note'])>2000:raise ValueError('Incorrect feedback fields')
        row=dict(item=ident,exposure=v['exposure'],note=v['note'],case=q['case'])
        for f in ('first','overall'):
            x=v.get(f);row[f]=q[x]['tag']if x in ['A','B']else x
        out.append(row)
    return out
if __name__=='__main__':
    import analysis10,secrets
    grades,_=analysis10.scores()
    seedfile=H/'review-seed.txt'
    if not seedfile.exists():seedfile.write_text(secrets.token_hex(12),encoding='ascii')
    page,manifest=render(grades,seedfile.read_text(encoding='ascii'))
    (OUT/'human-review.html').write_bytes(page.encode());save(OUT/'ballot-key.json',manifest)
    print(len(manifest['pairs']),'pairs. No user feedback collected.')
