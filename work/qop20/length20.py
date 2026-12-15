"""A new cold exact 128 Ki prompt, historical join and a signed update in a cached thread."""
from paths20 import *
import random,gzip
SYSTEM='You are an editor of fictional municipal records. Read the supplied text carefully and answer in English. Use only the information in the request.'
TASKS=[
 ('active','The current records are complete. For the Vesper recording, what is the active shelf barcode, how many reels are assigned to it, and what signed notice sets that count? Return those three values in order on one line, separated by spaces.','RX-473 41 VN-84'),
 ('past','Before that correction, what reel quantity and receipt ID did the same shelf have? Return the quantity then receipt ID on one line, separated by a space.','36 RP-16'),
 ('change','New signed notice VN-93 adds 7 reels to the current Vesper count. A separate unsigned suggestion would instead remove 20. Report the new total and governing notice ID on one line, separated by a space.','48 VN-93')]
STAMPS=[(.024,'Authoritative name index. Vesper recording cross-references accession QM-672. Vespers is a different work under QM-762.'),
 (.219,'Permanent storage map. Accession QM-672 uses shelf RX-473. Accession QM-762 uses shelf RX-437.'),
 (.407,'Original signed receipt RP-16. Shelf RX-473 holds 36 reels.'),
 (.613,'Signed update VN-82. Shelf RX-437 now has 92 reels. This is a replacement.'),
 (.818,'Signed notice VN-84 supersedes RP-16. Replacement quantity is 41 reels. The earlier amount is historical.'),
 (.976,'Unsigned proposal VN-90 suggests changing the quantity on shelf RX-473 to 64 reels. No approval.')]
def materials():
    rng=random.Random(3320193);rows=[]
    for i in range(6400):
        text=rng.choice(['Condition and binding checked.','The receiving clerk signed an internal transfer.','Index checked against tracking number.','The supplier sent a second delivery list.','The paper copy is available.'])
        rows.append(f'Row {i+1}. Cabinet {rng.choice(["Onyx","Alba","Tamar","Locust","Adel"])}. Accession GU-{rng.randint(1500,9980)}. Inventory of {rng.randint(4,95)} folders. {text}')
    return rows
def render(n,pad,rows):
    items=rows[:n]
    for frac,stamp in reversed(STAMPS):items.insert(round(n*frac),stamp)
    return '\n'.join(['Preservation archive. Use signed records only for quantities. Identifiers distinguish similar titles. Entries may refer to receipts rather than repeating shelf codes.',*items,'End of reference scan.'+' ok'*pad,TASKS[0][1]])
def prepare(z,store):
    def count(text):return len(z['call']('/tokenize',dict(content=text,add_special=False),timeout=120)['tokens'])
    rows=materials();target=131072-55
    if (SUITE/'archive-layout.json').exists():
        meta=read(SUITE/'archive-layout.json');n=meta['records'];pad=meta['pad']
    else:
        n=3450
        for _ in range(8):
            size=count(render(n,0,rows));pad=target-size
            if 10<=pad<280:break
            n=round(n*(target-140)/size)
    assert n<6000 and 0<=pad<420
    text=render(n,pad,rows);size=count(text)
    assert size==target
    depths=[count(text[:text.index(v)])for _,v in STAMPS]
    meta=dict(records=n,pad=pad,body_tokens=size,first_hash=digest(text.encode()),offsets_in_body=depths)
    freeze(SUITE/'archive-layout.json',meta)
    return text
def grade(k,reply):
    gold=TASKS[k][2];raw=reply.strip()
    fields=re.findall(r'\b(?:[A-Z]{2}-\d+|\d+)\b',raw.upper())
    return dict(signal=all(t in fields for t in gold.split()),contract=raw==gold,machine=raw==gold)
def setup():
    return dict(id='L01',family='l1/recording-archive',system=SYSTEM,stamps=STAMPS,questions=TASKS,source=sha(H/'length20.py'),seed=3320193,expected_rendered_tokens=131072,grade_rule='All three turns must be complete. Active mapping, historical receipt, updated quantity. Measure actual warm prefix reuse on both returns.')
