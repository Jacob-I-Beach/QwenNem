"""Extra 128K transfer material. A new fictional inventory with late amendments.
All content created for the local trial. No user files are read."""
from paths13 import *
import random,gzip
PROMPT='From the signed depot records, list the identifiers currently in force at Springpoint, Clayford and Briar Park in that order. Then write a detailed 180-word operational handover that explains what changed. Start with the three current identifiers. Exclude drafts from your decisions.'
QUESTION='What was the previous numeric suffix at Briar Park, and what full identifier replaced it? Give just those two values.'
def entries():
    rng=random.Random(730391)
    out=[]
    for i in range(4500):
        place=rng.choice(['Lake Rest','Elm Gate','Glen Field','Sable Mall','Harbor Mill','Oakview','Wells Court','Silver Point','Shale Row','Maple Jetty'])
        job=rng.choice(['baggage carts','wheel barrows','stackable chairs','display boxes','reading lamps','folding screens','wicker baskets','metal trays','tool chests'])
        qty=rng.randint(6,76)
        condition=rng.choice(['two forms describe different pickup windows','a driver used the street entrance','the loading dock was busy','the next shift must check the bin','an obsolete label was retired','additional supplies are on order'])
        options=[f'{i+1} · {place} · {qty} {job}. Delivery report. A staff member reported that {condition}. No identifier change approved.',
            f'Transaction {i+1}. Stock at {place} includes {qty} {job}. In the afternoon the coordinator noted that {condition}. No action on location codes.',
            f'{place} transfer slip {i+1}. Reconcile {qty} {job} before closing. Follow-up item for the next shift — {condition}. Pending local review.']
        out.append(rng.choice(options))
    return out
LINES=[
 'Signed final manifest. Springpoint catalog identifier STARLING-308 for the east shelving collection. The earlier placeholder was withdrawn.',
 'Briar Park. Signed incoming stock statement. MEADOW-305 entered in force for the visitor display kits. Retain superseded references for the audit trail.',
 'Clayford approval, signed. Assign RIDGE-419 to its folding stage inventory. All entries marked draft are advisory only.',
 'Proposed Clayford label RIDGE-771, DRAFT ONLY. Awaiting review. The signed register still controls.',
 'Briar Park signed amendment. MEADOW-716 replaces the previous identifier for the visitor display kits effective immediately. This is the only location changed by this amendment.',
 'DRAFT ONLY. Suggested Springpoint replacement STARLING-114 is awaiting review and has no effect.']
POSITIONS=(.025,.18,.48,.65,.925,.965)
def render(lines,count,pad):
    selected=lines[:count];splits=[0]+[round(count*p)for p in POSITIONS]+[count]
    out=['Synthetic depot archive. Signed entries are authoritative. Drafts have no effect.']
    for j,(a,b) in enumerate(zip(splits,splits[1:])):
        out.extend(selected[a:b])
        if j<len(LINES):out.append(LINES[j])
    return '\n'.join(out)+'\nInventory footer:'+' ok'*pad+'\n\n'+PROMPT
def prepare(z):
    call=z['call']
    def count(text):return len(call('/tokenize',dict(content=text,add_special=False),timeout=80)['tokens'])
    overhead=read(O/'Qwen4-clarification-4060/input-control.json')['overhead']
    target=131072;lines=entries()
    n=3200
    for _ in range(7):
        measured=count(render(lines,n,0))
        missing=target-overhead-measured
        if 32<=missing<320:break
        n=round(n*(target-overhead-140)/measured)
        assert 0<n<len(lines)
    assert 0<=missing<400
    pad=missing
    for _ in range(4):
        body=render(lines,n,pad);diff=target-overhead-count(body)
        if diff==0:break
        pad+=diff
    assert diff==0 and pad>=0
    save(OUT/'archive-b.json',dict(id='B',full=target,template=overhead,rows=n,pad=pad,sha=digest(body.encode()),anchors=POSITIONS))
    (H/'archive-b.gz').write_bytes(gzip.compress(body.encode(),mtime=0))
    return body
def get(z):
    if not (H/'archive-b.gz').is_file():return prepare(z)
    obj=read(OUT/'archive-b.json')
    text=gzip.decompress((H/'archive-b.gz').read_bytes()).decode()
    assert digest(text.encode())==obj['sha']and render(entries(),obj['rows'],obj['pad'])==text
    return text
